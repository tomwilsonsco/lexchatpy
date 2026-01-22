import ollama
import json
from typing import Optional, Callable, List, Dict, Any
import mlflow

from src.config.settings import WORKER_SYSTEM_PROMPT
from src.tools.definitions import WORKER_TOOLS
from src.tools.executor import execute_lex_tool
from src.agents.client import get_ollama_client


@mlflow.trace(name="Worker_Think", span_type="llm")
def call_llm(client: ollama.Client, model: str, messages: List[Dict[str, Any]]) -> Any:
    """Make a single LLM call with the given messages."""
    return client.chat(model=model, messages=messages, tools=WORKER_TOOLS)


def process_tool_calls(
    tool_calls: List[Any],
    messages: List[Dict[str, Any]],
    status_callback: Optional[Callable[[str, str], None]],
) -> None:
    """Execute all tool calls and append results to messages."""
    for tool in tool_calls:
        function_name = tool.function.name
        try:
            args = tool.function.arguments
            # arguments might come as a dict or json string depending on library version
            if isinstance(args, str):
                args = json.loads(args)
        except Exception:
            args = {}

        # execute the tool
        tool_result = execute_lex_tool(function_name, args)

        # call status callback if provided (for UI updates)
        if status_callback:
            truncated_result = (
                tool_result[:500] + "..." if len(tool_result) > 500 else tool_result
            )
            status_callback(function_name, truncated_result)

        # append tool result to history
        messages.append(
            {
                "role": "tool",
                "content": tool_result,
            }
        )


@mlflow.trace(name="run_worker_agent", span_type="agent")
def run_worker_agent(
    query: str, model: str, status_callback: Optional[Callable[[str, str], None]] = None
) -> tuple[str, int]:
    """Execute the worker agent for a legal research query.

    Args:
        query: The legal research question
        model: The model to use for LLM calls
        status_callback: Optional callback for status updates

    Returns:
        Tuple of (response_content, llm_call_count)
    """
    client = get_ollama_client()

    messages = [
        {"role": "system", "content": WORKER_SYSTEM_PROMPT},
        {"role": "user", "content": query},
    ]

    max_turns = 5
    llm_call_count = 0

    parent_span = mlflow.get_current_active_span()

    for i, _ in enumerate(range(max_turns)):

        with mlflow.start_span(name=f"Turn_{i+1}"):

            response = call_llm(client, model, messages)
            llm_call_count += 1

            messages.append(response.message)

            if not response.message.tool_calls:
                if parent_span:
                    parent_span.set_attribute("total_turns", llm_call_count)
                return response.message.content, llm_call_count

            process_tool_calls(response.message.tool_calls, messages, status_callback)

    if parent_span:
        parent_span.set_attribute("status", "timeout")

    return "Worker Agent timed out or failed to reach a conclusion.", llm_call_count
