from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from src.shared.config import get_settings

_PROVIDER_DEFAULTS = {
    "openai": "gpt-4o",
    "claude": "claude-sonnet-4-6",
    "gemini": "gemini-2.0-flash",
}


def create_llm() -> BaseChatModel:
    settings = get_settings()
    provider = settings.llm_provider
    model = settings.llm_model or _PROVIDER_DEFAULTS[provider]

    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY não definida no .env")
        # Deferred import: langchain_openai is an optional dependency, installed per provider.
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, api_key=settings.openai_api_key)

    if provider == "claude":
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY não definida no .env")
        # Deferred import: langchain_anthropic is an optional dependency, installed per provider.
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, api_key=settings.anthropic_api_key)

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY não definida no .env")
        # Deferred import: langchain_google_genai is an optional dependency, installed per provider.
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model, google_api_key=settings.gemini_api_key)

    raise ValueError(f"LLM_PROVIDER inválido: '{provider}'. Use: openai | claude | gemini")


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """Returns the cached LLM instance, creating it on first call."""
    return create_llm()
