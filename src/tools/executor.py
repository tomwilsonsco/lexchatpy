import httpx
import json
from typing import Dict
import mlflow

from src.config.settings import LEX_API_URL


@mlflow.trace(name="Lex_API_Call", span_type="tool")
def execute_lex_tool(name: str, args: Dict) -> str:
    """Route worker tool calls to the Lex API."""
    try:
        current_span = mlflow.get_current_active_span()
        if current_span and "query" in args:
            current_span.set_attribute("search_query", args["query"])

        if name == "search_legislation":
            payload = {
                "query": args.get("query"),
                "year_from": args.get("year_from"),
                "year_to": args.get("year_to"),
                "limit": 5,
                "include_text": False,
            }
            # filter none values to avoid api errors
            payload = {k: v for k, v in payload.items() if v is not None}

            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{LEX_API_URL}/legislation/search", json=payload
                )
                response.raise_for_status()
                return json.dumps(response.json())

        elif name == "get_legislation_text":
            leg_id = args.get("legislation_id")
            if leg_id and "legislation.gov.uk/" in leg_id:
                leg_id = leg_id.split("legislation.gov.uk/id")[-1]
            payload = {"legislation_id": leg_id}
            with httpx.Client(timeout=30.0) as client:
                response = client.post(f"{LEX_API_URL}/legislation/text", json=payload)
                response.raise_for_status()
                return json.dumps(response.json())

        elif name == "search_caselaw":
            payload = {
                "query": args.get("query"),
                "year_from": args.get("year_from"),
                "year_to": args.get("year_to"),
                "size": 5,
            }
            payload = {k: v for k, v in payload.items() if v is not None}

            with httpx.Client(timeout=30.0) as client:
                response = client.post(f"{LEX_API_URL}/caselaw/search", json=payload)
                response.raise_for_status()
                return json.dumps(response.json())

        else:
            return f"Error: Tool {name} not found in worker toolset."

    except httpx.HTTPStatusError as e:
        return f"API Error ({e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"Error executing tool: {str(e)}"
