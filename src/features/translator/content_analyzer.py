import re
from src.entities.slide import SlideMetadata, ContentType
from src.entities.chunk import TranslationChunk
from src.shared.config import get_settings

_LATEX_INLINE = re.compile(r'\$[^$\n]+\$')
_LATEX_BLOCK = re.compile(r'\$\$[\s\S]+?\$\$')
_TABLE_ROW = re.compile(r'^\|.+\|', re.MULTILINE)
_CODE_BLOCK = re.compile(r'```[\s\S]+?```')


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
