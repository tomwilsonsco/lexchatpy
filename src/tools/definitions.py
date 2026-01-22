# tool definitions
MANAGER_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "delegate_research",
            "description": "Delegate complex UK legal research queries (legislation, case law, or legal concepts) to a specialized research agent",
            # "description": "Delegates a legal query to the research agent. Pass the user's query or the key legal topic exactly as requested, without adding specific years or citations unless the user provided them.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The legal research question to investigate",
                    }
                },
                "required": ["query"],
            },
        },
    }
]

WORKER_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_legislation",
            "description": "Search for UK legislation (Acts and Statutory Instruments) by title or content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query (e.g., 'Computer Misuse Act', 'speeding fines').",
                    },
                    "year_from": {
                        "type": "integer",
                        "description": "Optional start year filter.",
                    },
                    "year_to": {
                        "type": "integer",
                        "description": "Optional end year filter.",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_legislation_text",
            "description": "Get the full text of a specific piece of legislation using its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "legislation_id": {
                        "type": "string",
                        "description": "The legislation ID (e.g., 'ukpga/1990/18').",
                    }
                },
                "required": ["legislation_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_caselaw",
            "description": "Search for UK court cases and judgments.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query (e.g., 'Donoghue v Stevenson', 'negligence duty of care').",
                    },
                    "year_from": {
                        "type": "integer",
                        "description": "Optional start year filter.",
                    },
                    "year_to": {
                        "type": "integer",
                        "description": "Optional end year filter.",
                    },
                },
                "required": ["query"],
            },
        },
    },
]
