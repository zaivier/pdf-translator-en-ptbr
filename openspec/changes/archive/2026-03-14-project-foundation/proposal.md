# Change: project-foundation

## Summary

Estabelecer a estrutura base do projeto seguindo Feature-Sliced Design (FSD) adaptado para Python, com toda a infraestrutura de configuração, automação e containerização.

## Problem

O projeto não possui nenhuma estrutura. Antes de qualquer feature de extração ou tradução, é necessário um esqueleto sólido com convenções definidas, gerenciamento de configuração centralizado e ambiente reproduzível.

## Goals

- Criar a estrutura de pastas FSD completa
- Centralizar toda configuração via `.env` com Pydantic Settings
- Fornecer Makefile com comandos `install`, `translate` e `clean`
- Fornecer Dockerfile multi-stage e `docker-compose.yml` prontos para uso
- Definir todas as dependências no `requirements.txt`

## Non-goals

- Nenhuma lógica de extração, tradução ou LLM nesta change
- Não configurar o glossário técnico (pertence à change `translation-pipeline`)

## Solution

### Estrutura de pastas

```
pdf-translator-en-ptbr/
├── .env.example
├── .gitignore
├── Makefile
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── input/                    ← PDF de entrada (gitignored)
├── output/                   ← Markdown gerado (gitignored)
└── src/
    ├── shared/
    │   └── __init__.py
    ├── entities/
    │   └── __init__.py
    ├── features/
    │   ├── extractor/
    │   │   └── __init__.py
    │   └── translator/
    │       └── __init__.py
    └── app/
        └── __init__.py
```

### Configuração (src/shared/config.py)

Usar `pydantic-settings` para ler o `.env` com validação de tipos:

```python
class Settings(BaseSettings):
    # PDF
    pdf_path: Path = Path("./input/document.pdf")

    # LLM
    llm_provider: Literal["openai", "claude", "gemini"] = "openai"
    llm_model: str | None = None          # override opcional

    # API Keys
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    gemini_api_key: str | None = None

    # Output
    output_path: Path = Path("./output/translated.md")

    # Context tuning
    context_window_math: int = 3          # slides anteriores p/ LaTeX
    context_window_default: int = 1
    preserve_code_blocks: bool = True

    model_config = SettingsConfigDict(env_file=".env")
```

### .env.example

```dotenv
# Caminho para o PDF de entrada
PDF_PATH=./input/document.pdf

# Provider do LLM: openai | claude | gemini
LLM_PROVIDER=openai

# Override do modelo (opcional — usa default do provider se omitido)
# LLM_MODEL=gpt-4o

# Chaves de API (preencha apenas a do provider escolhido)
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GEMINI_API_KEY=

# Arquivo de saída
OUTPUT_PATH=./output/translated.md

# Ajuste de contexto para conteúdo matemático
CONTEXT_WINDOW_MATH=3
CONTEXT_WINDOW_DEFAULT=1
PRESERVE_CODE_BLOCKS=true
```

### Makefile

```makefile
VENV=.venv
PYTHON=$(VENV)/bin/python
PIP=$(VENV)/bin/pip

install:
	python -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

translate:
	$(PYTHON) -m src.app.main

clean:
	rm -rf $(VENV) output/*.md __pycache__ ./**/__pycache__
```

### Dockerfile Multi-Stage

```dockerfile
# Stage 1: builder — instala dependências pesadas
FROM python:3.12-slim AS builder

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN python -m venv /venv && \
    /venv/bin/pip install --upgrade pip && \
    /venv/bin/pip install -r requirements.txt

# Stage 2: runtime — imagem final limpa
FROM python:3.12-slim AS runtime

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /venv /venv
COPY src/ ./src/

ENV PATH="/venv/bin:$PATH"
ENV PYTHONPATH="/app"

ENTRYPOINT ["python", "-m", "src.app.main"]
```

### docker-compose.yml

```yaml
services:
  translator:
    build: .
    env_file: .env
    volumes:
      - ./input:/app/input
      - ./output:/app/output
      - docling-models:/root/.cache/docling   # cache dos modelos ML
    restart: "no"

volumes:
  docling-models:
```

### requirements.txt

```
# Core
pydantic>=2.7
pydantic-settings>=2.3

# PDF extraction
docling>=2.0

# LLM orchestration
langchain>=0.3
langchain-openai>=0.2
langchain-anthropic>=0.2
langchain-google-genai>=2.0

# Environment
python-dotenv>=1.0
```

## Tasks

- [x] Criar estrutura de pastas FSD com `__init__.py` em cada módulo
- [x] Criar `src/shared/config.py` com Pydantic Settings
- [x] Criar `.env.example` com todas as variáveis documentadas
- [x] Criar `.gitignore` (excluir `.env`, `input/`, `output/`, `.venv/`, caches)
- [x] Criar `Makefile` com targets `install`, `translate`, `clean`
- [x] Criar `Dockerfile` multi-stage (builder + runtime)
- [x] Criar `docker-compose.yml` com volumes para input, output e cache Docling
- [x] Criar `requirements.txt` com todas as dependências e versões mínimas
- [x] Criar `src/app/main.py` como stub (apenas import + placeholder)

## Dependencies

Nenhuma. Esta é a change base do projeto.
