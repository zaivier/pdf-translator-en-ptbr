# Change: pdf-extractor

## Summary

Implementar o módulo de extração de PDF usando Docling, convertendo o documento para Markdown estruturado e representando cada slide/página como uma entidade tipada.

## Problem

Antes de traduzir, é necessário extrair o conteúdo do PDF preservando a estrutura de slides, tabelas, fórmulas LaTeX e hierarquia de headers. O Docling é a engine escolhida por sua capacidade de preservar esses elementos com precisão.

## Goals

- Converter PDF para Markdown estruturado via Docling
- Representar cada página/slide como entidade Pydantic tipada
- Preservar elementos LaTeX, tabelas e estrutura de headers
- Expor interface simples para a camada de tradução consumir

## Non-goals

- Nenhuma lógica de tradução ou LLM nesta change
- Não fazer splitting/chunking (pertence à `translation-pipeline`)

## Solution

### Entidade: SlideMetadata (src/entities/slide.py)

```python
from pydantic import BaseModel
from enum import Enum

class ContentType(str, Enum):
    TEXT = "text"
    MATH = "math"       # contém LaTeX
    TABLE = "table"     # contém tabela markdown
    CODE = "code"       # contém bloco de código
    MIXED = "mixed"     # combinação de tipos

class SlideMetadata(BaseModel):
    page_number: int
    title: str | None
    raw_markdown: str           # conteúdo original extraído pelo Docling
    content_type: ContentType   # preenchido pelo content-analyzer
    has_latex: bool = False
    has_table: bool = False
    has_code: bool = False
```

### Extractor (src/features/extractor/docling_extractor.py)

```python
from docling.document_converter import DocumentConverter
from src.entities.slide import SlideMetadata
from src.shared.config import get_settings
from pathlib import Path

class DoclingExtractor:
    def __init__(self):
        self._converter = DocumentConverter()

    def extract(self, pdf_path: Path) -> list[SlideMetadata]:
        """
        Converte PDF para lista de SlideMetadata, um por página.
        """
        result = self._converter.convert(str(pdf_path))
        markdown = result.document.export_to_markdown()
        return self._split_into_slides(markdown)

    def _split_into_slides(self, markdown: str) -> list[SlideMetadata]:
        """
        Divide o Markdown em slides usando separadores de página do Docling.
        Docling emite '---' como separador entre páginas em PDFs de slides.
        """
        pages = markdown.split("\n---\n")
        slides = []
        for i, page_content in enumerate(pages, start=1):
            title = self._extract_title(page_content)
            slides.append(SlideMetadata(
                page_number=i,
                title=title,
                raw_markdown=page_content.strip(),
                content_type="text",   # será refinado pelo content-analyzer
            ))
        return slides

    def _extract_title(self, markdown: str) -> str | None:
        """Extrai o primeiro header H1 ou H2 como título do slide."""
        for line in markdown.splitlines():
            if line.startswith("# ") or line.startswith("## "):
                return line.lstrip("#").strip()
        return None
```

### Interface pública (src/features/extractor/__init__.py)

```python
from .docling_extractor import DoclingExtractor

__all__ = ["DoclingExtractor"]
```

### Considerações sobre o Docling

- O Docling usa modelos de ML para layout analysis — o primeiro uso faz download (~500MB) para `~/.cache/docling`
- No Docker, o volume `docling-models` definido na change `project-foundation` evita re-download a cada container
- Fórmulas matemáticas são exportadas automaticamente em LaTeX pelo Docling (`$formula$` ou `$$formula$$`)
- Tabelas são exportadas em formato Markdown padrão (`| col | col |`)

## Tasks

- [x] Criar `src/entities/__init__.py`
- [x] Criar `src/entities/slide.py` com `ContentType` (enum) e `SlideMetadata` (Pydantic)
- [x] Criar `src/features/extractor/docling_extractor.py` com classe `DoclingExtractor`
  - [x] Método `extract(pdf_path) -> list[SlideMetadata]`
  - [x] Método privado `_split_into_slides(markdown) -> list[SlideMetadata]`
  - [x] Método privado `_extract_title(markdown) -> str | None`
- [x] Criar `src/features/extractor/__init__.py` exportando `DoclingExtractor`
- [x] Validar manualmente com um PDF de exemplo que a extração preserva LaTeX e tabelas

## Dependencies

- `project-foundation` (estrutura de pastas e `src/shared/config.py`)
