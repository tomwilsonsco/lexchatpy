import streamlit as st
import json
import ollama
from typing import List
import mlflow

from src.config.settings import (
    MANAGER_SYSTEM_PROMPT,
    ALLOWED_MODELS,
    MLFLOW_TRACKING_URI,
)
from src.tools.definitions import MANAGER_TOOLS
from src.agents.worker import run_worker_agent
from src.agents.client import get_ollama_client


# Set MLflow tracking URI
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment("Legal_Bot_Streamlit")


def initialize_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "model" not in st.session_state:
        st.session_state.model = "gpt-oss:120b-cloud"
    if "use_tools" not in st.session_state:
        st.session_state.use_tools = True


def get_available_models() -> List[str]:
    try:
        client = get_ollama_client()
        models = client.list()
        # handle different response structures from ollama client versions
        available = set()
        if hasattr(models, "models"):
            for m in models.models:
                available.add(m.model)

        filtered = [name for name in ALLOWED_MODELS if name in available]
        return filtered or ALLOWED_MODELS
    except Exception:
        return ALLOWED_MODELS


def main():
    st.set_page_config(page_title="LexChatPy", page_icon="LexChatPy", layout="wide")

    st.title("LexChatPy")
    if st.session_state.get("legal_research_mode", False):
        st.caption(
            "Python agentic chat tool with UK legal research | Legal Research Mode active"
        )
    else:
        st.caption("Python Agentic Chat Tool using Ollama and Streamlit")

    initialize_session_state()

    # sidebar
    with st.sidebar:
        available_models = get_available_models()
        if available_models:
            idx = 0
            if "gpt-oss:120b-cloud" in available_models:
                idx = available_models.index("gpt-oss:120b-cloud")
            st.session_state.model = st.selectbox(
                "Select Model", available_models, index=idx
            )

        st.divider()

        if st.button("Clear Chat", type="primary", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # display history
    for message in st.session_state.messages:
        if message["role"] == "system":
            continue

        with st.chat_message(message["role"]):
            content = message.get("content", "")
            if content:
                st.markdown(content)

            # display tool calls in history
            if "tool_calls" in message and message["tool_calls"]:
                with st.expander("Tool usage log"):
                    for tc in message["tool_calls"]:
                        st.code(f"{tc.function.name}({tc.function.arguments})")

    # chat input logic
    if prompt := st.chat_input("Ask a legal question..."):
        # add latest user turn
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # prepare manager context and ensure the system prompt is first
        messages_payload = [
            {"role": "system", "content": MANAGER_SYSTEM_PROMPT}
        ] + st.session_state.messages

        with st.chat_message("assistant"):
            container = st.empty()
            client = get_ollama_client()

            # manager agent step
            try:
                # call model
                response = client.chat(
                    model=st.session_state.model,
                    messages=messages_payload,
                    tools=MANAGER_TOOLS,
                )

                # check for manager tool calls (delegation)
                if response.message.tool_calls:
                    for tool in response.message.tool_calls:
                        if tool.function.name == "delegate_research":

                            # parse query
                            args = tool.function.arguments
                            if isinstance(args, str):
                                args = json.loads(args)
                            query = args.get("query")

                            # show status to user
                            with st.status(
                                f"Delegating to research agent: '{query}'",
                                expanded=True,
                            ) as status:
                                # worker agent step
                                worker_result, _ = run_worker_agent(
                                    query, st.session_state.model
                                )
                                status.update(
                                    label="Research complete",
                                    state="complete",
                                    expanded=False,
                                )

                            # add manager's tool call to history
                            st.session_state.messages.append(response.message)

                            # add worker output so the manager can read it
                            tool_msg = {
                                "role": "tool",
                                "content": f"Research Agent Results:\n{worker_result}",
                            }
                            st.session_state.messages.append(tool_msg)

                            # update payload with the new context (manager call + tool result)
                            messages_payload.append(response.message)
                            messages_payload.append(tool_msg)

                            # final manager summary step
                            final_response = client.chat(
                                model=st.session_state.model, messages=messages_payload
                            )

                            # display final answer
                            answer = final_response.message.content
                            container.markdown(answer)
                            st.session_state.messages.append(
                                {"role": "assistant", "content": answer}
                            )

                else:
                    # no tools used, standard response
                    answer = response.message.content
                    container.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )

            except Exception as e:
                st.error(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
