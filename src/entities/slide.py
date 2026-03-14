from enum import Enum
from pydantic import BaseModel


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
    content_type: ContentType = ContentType.TEXT  # preenchido pelo content-analyzer
    has_latex: bool = False
    has_table: bool = False
    has_code: bool = False
