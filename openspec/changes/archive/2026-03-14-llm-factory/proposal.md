# Change: llm-factory

## Summary

Implementar uma factory de LLM no `shared/` que retorna a instância correta do modelo (OpenAI, Claude ou Gemini) com base na variável de ambiente `LLM_PROVIDER`, expondo uma interface LangChain unificada para o restante do projeto.

## Problem

O projeto suporta três providers de LLM. O código de tradução não deve saber qual provider está ativo — ele deve receber sempre um `BaseChatModel` do LangChain e funcionar identicamente para todos os providers.

## Goals

- Suportar `openai`, `claude` e `gemini` via `LLM_PROVIDER`
- Aplicar modelo default sensato por provider quando `LLM_MODEL` não for definido
- Validar que a API key do provider selecionado está presente
- Retornar `BaseChatModel` do LangChain — interface única para todo o projeto

## Non-goals

- Não gerenciar retry, rate limiting ou fallback entre providers (escopo futuro)
- Não configurar streaming (não necessário para tradução em batch)

## Solution

### Defaults por provider

| LLM_PROVIDER | Modelo default        | Context window aprox. |
|-------------|----------------------|-----------------------|
| `openai`    | `gpt-4o`             | 128k tokens           |
| `claude`    | `claude-sonnet-4-6`  | 200k tokens           |
| `gemini`    | `gemini-2.0-flash`   | 1M tokens             |

### Factory (src/shared/llm_factory.py)

```python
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
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, api_key=settings.openai_api_key)

    if provider == "claude":
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY não definida no .env")
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, api_key=settings.anthropic_api_key)

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY não definida no .env")
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model, google_api_key=settings.gemini_api_key)

    raise ValueError(f"LLM_PROVIDER inválido: '{provider}'. Use: openai | claude | gemini")
```

### Singleton via cache (src/shared/llm_factory.py — adicionar)

```python
from functools import lru_cache

@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """Retorna instância cached do LLM — evita múltiplas inicializações."""
    return create_llm()
```

### Interface pública (src/shared/__init__.py)

```python
from .llm_factory import get_llm
from .config import get_settings

__all__ = ["get_llm", "get_settings"]
```

### Uso no restante do projeto

```python
# Em qualquer lugar do projeto:
from src.shared import get_llm

llm = get_llm()  # BaseChatModel — não importa qual provider
response = llm.invoke([HumanMessage(content="Translate...")])
```

## Tasks

- [x] Criar `src/shared/llm_factory.py`
  - [x] Dicionário `_PROVIDER_DEFAULTS` com modelos default por provider
  - [x] Função `create_llm() -> BaseChatModel` com validação de API key
  - [x] Decorator `@lru_cache` na função `get_llm()` para singleton
- [x] Criar/atualizar `src/shared/__init__.py` exportando `get_llm` e `get_settings`
- [x] Confirmar imports condicionais (langchain-openai, langchain-anthropic, langchain-google-genai) para evitar erros se apenas um provider for instalado

## Dependencies

- `project-foundation` (especialmente `src/shared/config.py` com `Settings`)
