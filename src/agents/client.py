import ollama

from src.config.settings import OLLAMA_HOST, OLLAMA_API_KEY


def get_ollama_client() -> ollama.Client:
    """Create and return an Ollama client instance."""
    client_kwargs = {}
    if OLLAMA_API_KEY:
        client_kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}
    return ollama.Client(host=OLLAMA_HOST, **client_kwargs)
