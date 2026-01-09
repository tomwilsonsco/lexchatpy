import ollama
import json
import streamlit as st
from config import OLLAMA_HOST, OLLAMA_API_KEY, WORKER_SYSTEM_PROMPT
from tools import WORKER_TOOLS, execute_lex_tool


def get_ollama_client() -> ollama.Client:
    client_kwargs = {}
    if OLLAMA_API_KEY:
        client_kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}
    return ollama.Client(host=OLLAMA_HOST, **client_kwargs)


def run_worker_agent(query: str, model: str) -> str:
    """
    Runs the Worker Agent loop.
    """
    client = get_ollama_client()

    # seed the worker conversation with its system prompt
    messages = [
        {"role": "system", "content": WORKER_SYSTEM_PROMPT},
        {"role": "user", "content": query},
    ]

    # limit iterations to prevent infinite loops
    max_turns = 5

    for _ in range(max_turns):
        # call model with worker tools
        response = client.chat(model=model, messages=messages, tools=WORKER_TOOLS)

        # track the assistant turn so the loop has context
        messages.append(response.message)

        # check if the worker wants to use tools
        if not response.message.tool_calls:
            # no tool calls? we have the final answer.
            return response.message.content

        # execute all tool calls
        for tool in response.message.tool_calls:
            function_name = tool.function.name
            try:
                args = tool.function.arguments
                # arguments might come as a dict or json string depending on library version
                if isinstance(args, str):
                    args = json.loads(args)
            except Exception:
                args = {}

            # execute the tool and show limited status output
            with st.status(
                f"Worker: executing {function_name}...", expanded=False
            ) as status:
                tool_result = execute_lex_tool(function_name, args)
                status.write(
                    tool_result[:500] + "..." if len(tool_result) > 500 else tool_result
                )

            # append tool result to history
            messages.append(
                {
                    "role": "tool",
                    "content": tool_result,
                }
            )

    return "Worker Agent timed out or failed to reach a conclusion."
