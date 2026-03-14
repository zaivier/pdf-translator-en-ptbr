# Change: content-analyzer

## Summary

Implementar o analisador de conteúdo que inspeciona cada slide extraído, classifica seu tipo de conteúdo (texto, matemática, tabela, código ou misto) e determina quantos slides de contexto anterior devem ser enviados junto ao LLM para uma tradução de qualidade.

## Problem

Slides com fórmulas LaTeX ou tabelas complexas precisam de mais contexto para serem traduzidos corretamente. Um slide de texto puro não precisa carregar slides anteriores desnecessariamente. Sem essa classificação inteligente, ou mandamos contexto de menos (tradução ruim) ou de mais (custo desnecessário de tokens).

## Goals

- Classificar cada `SlideMetadata` com o `ContentType` correto
- Determinar dinamicamente quantos slides anteriores compõem o contexto de tradução
- Sinalizar blocos de código para preservação (não traduzir)
- Configurável via variáveis de ambiente sem mudar código

## Non-goals

- Não fazer a tradução (pertence à `translation-pipeline`)
- Não modificar o conteúdo do slide, apenas analisar e anotar

## Solution

### Lógica de detecção

```
┌──────────────────────────────────────────────────────────┐
│  Padrões detectados no raw_markdown do slide:            │
│                                                          │
│  LaTeX inline:    \$[^$]+\$                              │
│  LaTeX block:     \$\$[\s\S]+?\$\$                       │
│  Tabela markdown: ^\|.+\|$ (linha com pipes)             │
│  Bloco de código: ```[\s\S]+?```                         │
│                                                          │
│  ContentType resultante:                                 │
│  • só LaTeX          → MATH                              │
│  • só tabela         → TABLE                             │
│  • só código         → CODE                              │
│  • combinações       → MIXED                             │
│  • nenhum dos acima  → TEXT                              │
└──────────────────────────────────────────────────────────┘
```

### Estratégia de contexto

```
ContentType   │  context_window usado
──────────────┼──────────────────────────────────────────
TEXT          │  CONTEXT_WINDOW_DEFAULT (default: 1)
MATH          │  CONTEXT_WINDOW_MATH    (default: 3)
TABLE         │  slide inteiro sempre; nunca quebrar
CODE          │  CONTEXT_WINDOW_DEFAULT; conteúdo preservado
MIXED         │  CONTEXT_WINDOW_MATH    (conservador)
```

### Entidade: TranslationChunk (src/entities/chunk.py)

```python
from pydantic import BaseModel
from src.entities.slide import SlideMetadata

class TranslationChunk(BaseModel):
    target: SlideMetadata               # slide a traduzir
    context_slides: list[SlideMetadata] # slides anteriores para contexto
    should_translate_code: bool = False  # se False, preserva blocos de código intactos
```

### Analyzer (src/features/translator/content_analyzer.py)

```python
import re
from src.entities.slide import SlideMetadata, ContentType
from src.entities.chunk import TranslationChunk
from src.shared.config import get_settings

_LATEX_INLINE = re.compile(r'\$[^$\n]+\$')
_LATEX_BLOCK  = re.compile(r'\$\$[\s\S]+?\$\$')
_TABLE_ROW    = re.compile(r'^\|.+\|', re.MULTILINE)
_CODE_BLOCK   = re.compile(r'```[\s\S]+?```')

def analyze_slide(slide: SlideMetadata) -> SlideMetadata:
    """Detecta tipos de conteúdo e anota o slide."""
    text = slide.raw_markdown
    has_latex = bool(_LATEX_INLINE.search(text) or _LATEX_BLOCK.search(text))
    has_table = bool(_TABLE_ROW.search(text))
    has_code  = bool(_CODE_BLOCK.search(text))

    flags = (has_latex, has_table, has_code)
    if sum(flags) > 1:
        content_type = ContentType.MIXED
    elif has_latex:
        content_type = ContentType.MATH
    elif has_table:
        content_type = ContentType.TABLE
    elif has_code:
        content_type = ContentType.CODE
    else:
        content_type = ContentType.TEXT

    return slide.model_copy(update={
        "content_type": content_type,
        "has_latex": has_latex,
        "has_table": has_table,
        "has_code": has_code,
    })

def build_chunk(
    slides: list[SlideMetadata],
    index: int,
) -> TranslationChunk:
    """Monta o TranslationChunk para o slide no índice dado."""
    settings = get_settings()
    slide = slides[index]

    if slide.content_type in (ContentType.MATH, ContentType.MIXED):
        window = settings.context_window_math
    else:
        window = settings.context_window_default

    start = max(0, index - window)
    context = slides[start:index]

    return TranslationChunk(
        target=slide,
        context_slides=context,
        should_translate_code=not settings.preserve_code_blocks,
    )
```

### Interface pública (src/features/translator/__init__.py)

```python
from .content_analyzer import analyze_slide, build_chunk

__all__ = ["analyze_slide", "build_chunk"]
```

## Tasks

- [x] Criar `src/entities/chunk.py` com modelo `TranslationChunk`
- [x] Criar `src/features/translator/content_analyzer.py`
  - [x] Compilar regex para LaTeX inline, LaTeX block, tabela e código
  - [x] Função `analyze_slide(slide) -> SlideMetadata` com detecção e anotação
  - [x] Função `build_chunk(slides, index) -> TranslationChunk` com lógica de context window
- [x] Atualizar `src/features/translator/__init__.py` exportando as funções
- [x] Validar com slides de exemplo contendo LaTeX, tabela e código isoladamente

## Dependencies

- `project-foundation` (config.py com `context_window_math`, `context_window_default`, `preserve_code_blocks`)
- `pdf-extractor` (entidade `SlideMetadata` e enum `ContentType`)
