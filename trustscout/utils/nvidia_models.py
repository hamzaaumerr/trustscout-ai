import os
from openai import OpenAI

def get_nvidia_client(api_key: str) -> OpenAI:
    """Initialize OpenAI client configured for NVIDIA NIM endpoint."""
    return OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=api_key
    )

def list_nvidia_models(api_key: str) -> list[str]:
    """Dynamically fetch active chat models from NVIDIA NIM API."""
    if not api_key:
        return []
    try:
        client = get_nvidia_client(api_key)
        models = client.models.list()
        chat_models = [
            m.id for m in models.data 
            if "embed" not in m.id.lower() 
            and "whisper" not in m.id.lower() 
            and "guard" not in m.id.lower()
        ]
        chat_models.sort(key=lambda x: ("llama-3.3" in x, "llama-3.1" in x), reverse=True)
        return chat_models if chat_models else ["meta/llama-3.3-70b-instruct"]
    except Exception:
        return [
            "meta/llama-3.3-70b-instruct",
            "meta/llama-3.1-70b-instruct",
            "meta/llama-3.1-8b-instruct",
            "mistralai/mixtral-8x22b-instruct-v0.1"
        ]

def pick_default_nvidia(models: list[str]) -> str:
    if not models:
        return ""
    for pref in ["meta/llama-3.3-70b-instruct", "meta/llama-3.1-70b-instruct"]:
        if pref in models:
            return pref
    return models[0]
