from app.llm.gemini_client import GeminiClient
from app.config import settings


# All officially-supported Gemini model prefixes
VALID_GEMINI_PREFIXES = [
    "gemini-2.5",
    "gemini-3",
    "gemini-2.0",
    "gemini-1.5",  # old but still valid
]


class LLMFactory:
    """
    Factory to create LLM clients by provider + model.
    Provider controls the backend.
    Model name can override the default within that provider.
    """

    @staticmethod
    def get_llm(provider: str, model: str = None):
        provider = (provider or "").lower()

        # --- GEMINI PROVIDER ---
        if provider in ["gemini", "google", "google-genai"]:
            selected_model = model or settings.FAST_MODEL_DEFAULT  # fallback for fast mode
            return GeminiClient(model=selected_model)

        # --- UNKNOWN PROVIDER ---
        raise ValueError(f"Unknown LLM provider: {provider}")
