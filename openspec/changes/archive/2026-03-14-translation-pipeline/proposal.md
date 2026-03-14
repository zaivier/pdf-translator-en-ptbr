# Change: translation-pipeline

## Summary

Implementar o pipeline completo de tradução: glossário técnico, LangChain chain com prompt de tradução, loop incremental de processamento slide a slide com append imediato no arquivo de saída, e o `main.py` orquestrador.

## Problem

Com extração e análise funcionando, é necessário o coração do sistema: a chain de tradução que aplica o glossário, respeita o contexto dos slides anteriores, preserva elementos que não devem ser traduzidos (LaTeX, código) e salva o resultado incrementalmente para não perder progresso em caso de falha.

## Goals

- Glossário técnico EN→PT-BR aplicado via prompt
- Chain LangChain com prompt estruturado para tradução técnica
- Preservar LaTeX intacto (não traduzir fórmulas)
- Preservar blocos de código quando `PRESERVE_CODE_BLOCKS=true`
- Salvar cada slide traduzido via append imediato no `.md` de saída
- Loop principal em `src/app/main.py` orquestrando todo o fluxo

## Non-goals

- Nenhum processamento paralelo (sequencial é suficiente e mais seguro para append)
- Nenhuma interface web ou API REST

## Solution

### Glossário (src/shared/glossary.py)

```python
GLOSSARY: dict[str, str] = {
    "Mutual Exclusion":  "Exclusão Mútua",
    "Deadlock":          "Impasse (Deadlock)",
    "Liveness":          "Vivacidade (Liveness)",
    "Race Conditions":   "Condições de Corrida",
    "Atomic Operations": "Operações Atômicas",
    "Thread":            "Thread",
    "Process":           "Processo",
    "Semaphore":         "Semáforo",
    "Monitor":           "Monitor",
    "Critical Section":  "Seção Crítica",
    "Concurrency":       "Concorrência",
    "Parallelism":       "Paralelismo",
    "Distributed System":"Sistema Distribuído",
    "Consensus":         "Consenso",
    "Fault Tolerance":   "Tolerância a Falhas",
}

def format_glossary() -> str:
    """Formata o glossário para inclusão no prompt."""
    lines = [f"- {en} → {pt}" for en, pt in GLOSSARY.items()]
    return "\n".join(lines)
```

### Prompt de tradução

O prompt deve comunicar ao LLM:
1. Papel: tradutor técnico PT-BR
2. Regras de preservação (LaTeX, código, termos do glossário)
3. Contexto (slides anteriores)
4. Conteúdo alvo

```python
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
```

### Translation Chain (src/features/translator/translation_chain.py)

```python
from langchain_core.messages import HumanMessage
from src.shared import get_llm
from src.shared.glossary import format_glossary
from src.entities.chunk import TranslationChunk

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
    placeholders = {}
    if not chunk.should_translate_code:
        content, placeholders = _extract_code_blocks(content)

    prompt = TRANSLATION_PROMPT.format(
        glossary=format_glossary(),
        context_section=context_section,
        content=content,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    translated = response.content

    # Restaura blocos de código originais
    for placeholder, original in placeholders.items():
        translated = translated.replace(placeholder, original)

    return translated


def _extract_code_blocks(text: str) -> tuple[str, dict[str, str]]:
    """Substitui blocos de código por placeholders para preservação."""
    import re
    placeholders = {}
    pattern = re.compile(r'```[\s\S]+?```')

    def replace(match):
        key = f"__CODE_BLOCK_{len(placeholders)}__"
        placeholders[key] = match.group(0)
        return key

    result = pattern.sub(replace, text)
    return result, placeholders
```

### Main (src/app/main.py)

```python
from pathlib import Path
from src.shared.config import get_settings
from src.features.extractor import DoclingExtractor
from src.features.translator.content_analyzer import analyze_slide, build_chunk
from src.features.translator.translation_chain import translate_chunk

def main():
    settings = get_settings()

    pdf_path = settings.pdf_path
    output_path = settings.output_path

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF não encontrado: {pdf_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("")  # limpa arquivo de saída

    print(f"Extraindo PDF: {pdf_path}")
    extractor = DoclingExtractor()
    slides = extractor.extract(pdf_path)

    print(f"Analisando {len(slides)} slides...")
    slides = [analyze_slide(s) for s in slides]

    print("Iniciando tradução incremental...")
    with output_path.open("a", encoding="utf-8") as f:
        for i, slide in enumerate(slides):
            chunk = build_chunk(slides, i)
            print(f"  [{i+1}/{len(slides)}] Traduzindo: {slide.title or f'Slide {slide.page_number}'}")

            try:
                translated = translate_chunk(chunk)
                f.write(translated)
                f.write("\n\n---\n\n")
                f.flush()  # append imediato — garante persistência
            except Exception as e:
                print(f"  ERRO no slide {slide.page_number}: {e}")
                f.write(f"<!-- ERRO DE TRADUÇÃO NO SLIDE {slide.page_number}: {e} -->\n\n")
                f.flush()

    print(f"Tradução concluída! Saída: {output_path}")

if __name__ == "__main__":
    main()
```

### Fluxo completo

```
main()
  │
  ├─ DoclingExtractor.extract(pdf_path)
  │       └─ retorna list[SlideMetadata]
  │
  ├─ [analyze_slide(s) for s in slides]
  │       └─ anota ContentType, has_latex, has_table, has_code
  │
  └─ for i, slide in enumerate(slides):
          │
          ├─ build_chunk(slides, i)
          │       └─ monta TranslationChunk com contexto correto
          │
          ├─ translate_chunk(chunk)
          │       ├─ monta prompt com glossário + contexto + conteúdo
          │       ├─ chama get_llm().invoke(...)
          │       └─ restaura blocos de código preservados
          │
          └─ f.write(translated) + f.flush()   ← append imediato
```

## Tasks

- [x] Criar `src/shared/glossary.py` com dicionário `GLOSSARY` e função `format_glossary()`
- [x] Criar `src/features/translator/translation_chain.py`
  - [x] Constante `TRANSLATION_PROMPT` com template completo
  - [x] Função `_extract_code_blocks(text) -> tuple[str, dict]` para preservação de código
  - [x] Função `translate_chunk(chunk) -> str` com montagem de prompt, chamada LLM e restauração
- [x] Criar `src/app/main.py` com função `main()`
  - [x] Validação de existência do PDF
  - [x] Loop incremental com append imediato (`f.flush()` a cada slide)
  - [x] Tratamento de erros por slide (não interrompe a tradução inteira)
  - [x] Log de progresso no terminal
- [x] Atualizar `src/features/translator/__init__.py` exportando `translate_chunk`
- [x] Atualizar `src/shared/__init__.py` exportando `get_llm`, `get_settings`

## Dependencies

- `project-foundation` (config, estrutura de pastas)
- `pdf-extractor` (SlideMetadata, DoclingExtractor)
- `llm-factory` (get_llm)
- `content-analyzer` (analyze_slide, build_chunk, TranslationChunk)
