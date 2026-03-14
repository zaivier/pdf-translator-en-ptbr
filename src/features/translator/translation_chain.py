import re
from langchain_core.messages import HumanMessage
from src.shared import get_llm
from src.shared.glossary import format_glossary
from src.entities.chunk import TranslationChunk
from src.features.translator.content_analyzer import _CODE_BLOCK

TRANSLATION_PROMPT = """\
Você é um tradutor técnico especializado em Sistemas Distribuídos e Concorrência.
Traduza o conteúdo abaixo do inglês para o português brasileiro (PT-BR).

REGRAS OBRIGATÓRIAS:
1. Preserve EXATAMENTE todos os elementos LaTeX ($...$ e $$...$$) sem traduzir ou modificar
2. Preserve EXATAMENTE todos os blocos de código (```...```) sem modificar
3. Preserve a formatação Markdown (headers, listas, tabelas, negrito, itálico)
4. Use o glossário abaixo para os termos técnicos — mantenha consistência
5. Não adicione explicações, comentários ou texto extra — apenas a tradução

GLOSSÁRIO TÉCNICO:
{glossary}

{context_section}

CONTEÚDO A TRADUZIR:
{content}

TRADUÇÃO:"""


def translate_chunk(chunk: TranslationChunk) -> str:
    """
    Traduz um TranslationChunk e retorna o Markdown traduzido.
    Preserva LaTeX e código conforme configuração.
    """
    llm = get_llm()

    context_section = ""
    if chunk.context_slides:
        context_parts = [s.raw_markdown for s in chunk.context_slides]
        context_section = (
            "CONTEXTO (slides anteriores — NÃO traduzir, apenas usar como referência):\n"
            + "\n\n---\n\n".join(context_parts)
        )

    content = chunk.target.raw_markdown

    # Se preserve_code_blocks, extrai e substitui código antes de mandar ao LLM
    placeholders: dict[str, str] = {}
    if not chunk.should_translate_code:
        content, placeholders = _extract_code_blocks(content)

    prompt = TRANSLATION_PROMPT.format(
        glossary=format_glossary(),
        context_section=context_section,
        content=content,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    if not isinstance(response.content, str):
        raise ValueError(
            f"Unexpected LLM response type: {type(response.content).__name__}. "
            f"Expected str, got: {response.content!r:.100}"
        )
    translated = response.content

    # Restaura blocos de código originais
    for placeholder, original in placeholders.items():
        translated = translated.replace(placeholder, original)

    return translated


def _extract_code_blocks(text: str) -> tuple[str, dict[str, str]]:
    """Substitui blocos de código por placeholders para preservação."""
    placeholders: dict[str, str] = {}
    counter = 0

    def replace(match: re.Match) -> str:
        nonlocal counter
        key = f"__CODE_BLOCK_{counter}__"
        placeholders[key] = match.group(0)
        counter += 1
        return key

    result = _CODE_BLOCK.sub(replace, text)
    return result, placeholders
