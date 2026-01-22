import json
from typing import List
import mlflow
import time
import sys
import argparse
import logging

# suppress INFO logs from mlflow
logging.getLogger("alembic").setLevel(logging.WARNING)
logging.getLogger("mlflow").setLevel(logging.WARNING)

from src.config.settings import (
    MANAGER_SYSTEM_PROMPT,
    ALLOWED_MODELS,
    MLFLOW_TRACKING_URI,
)
from src.tools.definitions import MANAGER_TOOLS
from src.agents.worker import run_worker_agent
from src.agents.client import get_ollama_client


# MLflow setup
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment("Legal_Chatbot_Dev")

TEST_QUERIES = [
    # "What does section 6 of the Data Protection Act say?",
    # "What powers of direction do the Scottish Ministers have in relation to Health Boards in Scotland?",
    "How is the chair of Food Standards Scotland appointed?",
]


def get_available_models() -> List[str]:
    try:
        client = get_ollama_client()
        models = client.list()
        available = set()
        if hasattr(models, "models"):
            for m in models.models:
                available.add(m.model)
        filtered = [name for name in ALLOWED_MODELS if name in available]
        return filtered or ALLOWED_MODELS
    except Exception:
        return ALLOWED_MODELS


@mlflow.trace(name="Ollama_Chat", span_type="llm")
def traced_llm_call(client, **kwargs):
    return client.chat(**kwargs)


@mlflow.trace(name="Chat_Turn")
def process_turn(user_input: str, messages: list, model: str, client):
    """
    Takes the current history (messages) and the new user input.
    Returns the assistant's response content and updates the messages list in-place.
    """

    current_span = mlflow.get_current_active_span()
    if current_span:
        current_span.set_attribute("model", model)
        current_span.set_inputs(f"{model}: {user_input}")

    messages.append({"role": "user", "content": user_input})

    messages.append({"role": "user", "content": user_input})

    try:
        with mlflow.start_span(name="Manager_Triage") as span:
            response = traced_llm_call(
                client=client, model=model, messages=messages, tools=MANAGER_TOOLS
            )

            has_tool = bool(response.message.tool_calls)
            span.set_attribute("delegation_required", has_tool)

        if response.message.tool_calls:
            for tool in response.message.tool_calls:
                if tool.function.name == "delegate_research":

                    args = tool.function.arguments
                    if isinstance(args, str):
                        args = json.loads(args)
                    query = args.get("query")
                    print(f"\n[System] Delegating to research agent: '{query}'")

                    with mlflow.start_span(name="Worker_Execution") as worker_span:
                        worker_span.set_attribute("research_query", query)

                        worker_result, _ = run_worker_agent(
                            query, model, status_callback=None
                        )

                        worker_span.set_attribute(
                            "worker_output_length", len(str(worker_result))
                        )

                    assistant_tool_msg = {
                        "role": "assistant",
                        "content": response.message.content or "",
                        "tool_calls": response.message.tool_calls,
                    }

                    tool_msg = {
                        "role": "tool",
                        "content": f"Research Agent Results:\n{worker_result}",
                    }

                    messages.append(assistant_tool_msg)
                    messages.append(tool_msg)

                    with mlflow.start_span(name="Manager_Synthesis"):
                        final_response = traced_llm_call(
                            client=client, model=model, messages=messages
                        )
                        answer = final_response.message.content

                        messages.append({"role": "assistant", "content": answer})
                        return answer

        else:
            answer = response.message.content

            messages.append({"role": "assistant", "content": answer})
            return answer

    except Exception as e:
        error_msg = f"Error: {str(e)}"
        print(error_msg)
        return error_msg


def run_interactive_session(model: str = "gpt-oss:120b-cloud"):
    print("-- Session started (enter 'exit' to quit) --")

    client = get_ollama_client()
    messages = [{"role": "system", "content": MANAGER_SYSTEM_PROMPT}]

    while True:
        user_input = input("\nYour legal question (enter 'exit' to quit): ")
        if user_input.lower() in ["exit", "quit"]:
            break

        response = process_turn(user_input, messages, model, client)

        print(f"Bot: {response}")


def run_systematic_tests(queries: List[str] = None, models: List[str] = None):
    """
    Systematically test queries across all models.
    Each query+model combination is a separate MLflow run.
    If the bot asks clarifying questions, prompts interactively.
    """
    if queries is None:
        queries = TEST_QUERIES

    if models is None:
        models = get_available_models()
        print(models)

    print(f"\n{'='*70}")
    print(f"Starting systematic testing")
    print(f"Models to test: {len(models)}")
    print(f"Queries to test: {len(queries)}")
    print(f"Total combinations: {len(models) * len(queries)}")
    print(f"{'='*70}\n")

    results = []

    # for testing
    models = [models[-1]]

    for model_idx, model in enumerate(models, 1):
        print(f"\n{'='*70}")
        print(f"MODEL {model_idx}/{len(models)}: {model}")
        print(f"{'='*70}")

        client = get_ollama_client()

        for query_idx, query in enumerate(queries, 1):
            print(f"\n{'-'*70}")
            print(f"Query {query_idx}/{len(queries)} with {model}")
            print(f"Question: {query}")
            print(f"{'-'*70}")

            # Start a new MLflow run for this query+model combination
            with mlflow.start_run(run_name=f"{model}_{query[:40]}"):
                # Log parameters
                mlflow.log_param("model", model)
                mlflow.log_param("query", query)

                messages = [{"role": "system", "content": MANAGER_SYSTEM_PROMPT}]

                import time

                start = time.time()

                # first turn with the initial query
                response = process_turn(query, messages, model, client)
                print(f"\nBot: {response}")

                # Check if the bot is asking a clarifying question
                # if response ends with '?' it's likely a question
                conversation_turns = 1

                while response.strip().endswith("?"):
                    # interactive follow-up for clarification
                    follow_up = input(
                        "\nYour response (or 'skip' to move to next query): "
                    )

                    if follow_up.lower() == "skip":
                        print("Skipping to next query...")
                        break

                    conversation_turns += 1
                    response = process_turn(follow_up, messages, model, client)
                    print(f"\nBot: {response}")

                latency = time.time() - start

                # log metrics
                mlflow.log_metric("response_latency_seconds", latency)
                mlflow.log_metric("response_length", len(response))
                mlflow.log_metric("conversation_turns", conversation_turns)
                mlflow.log_metric("total_messages", len(messages))

                results.append(
                    {
                        "model": model,
                        "query": query,
                        "response": response,
                        "latency": latency,
                        "turns": conversation_turns,
                    }
                )

                print(
                    f"\n✓ Completed in {latency:.2f}s with {conversation_turns} turn(s)"
                )

    print(f"\n{'='*70}")
    print(f"Testing Complete!")
    print(f"Total runs: {len(results)}")
    print(f"{'='*70}\n")

    return results


if __name__ == "__main__":
    # Format model choices for better display
    model_choices_str = ", ".join(ALLOWED_MODELS)
    
    parser = argparse.ArgumentParser(
        description="Legal Bot - Manager and Worker Agent System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive session mode",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-oss:120b-cloud",
        choices=ALLOWED_MODELS + ["all"],
        metavar="MODEL",
        help=f"""LLM model to use (default: gpt-oss:120b-cloud)
Available models:
    {model_choices_str}
    all (to test all models)""",
    )

    args = parser.parse_args()

    if args.interactive:
        run_interactive_session(model=args.model)
    else:
        # run systematic tests
        if args.model == "all":
            run_systematic_tests()
        else:
            run_systematic_tests(models=[args.model])
