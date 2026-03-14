# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup
cp .env.example .env          # Configure API keys and PDF path
make install                  # Create .venv (Python 3.12) and install dependencies

# Run
make translate                # python -m src.app.main
make clean                    # Remove .venv, output/*.md, __pycache__

# Docker (alternative)
docker compose up --build     # First run
docker compose up             # Subsequent runs
```

No test suite exists for this project (by design per spec).

## Architecture

Pipeline: `PDF → SlideMetadata[] → TranslationChunk[] → LLM → output.md`

**Feature-Sliced Design layout:**
- `src/shared/` — config (Pydantic settings), LLM factory, glossary
- `src/entities/` — `SlideMetadata` and `TranslationChunk` dataclasses; `ContentType` enum
- `src/features/extractor/` — Docling-based PDF → Markdown extraction, split by `\n---\n`
- `src/features/translator/` — content analysis, chunking, LLM translation chain
- `src/app/main.py` — orchestrator: runs the pipeline, appends results incrementally to output file

**Translation pipeline details:**

1. `DoclingExtractor` converts the PDF to Markdown and splits on page separators into `SlideMetadata` objects.
2. `ContentAnalyzer.analyze_slide()` detects content types via regex (LaTeX `$...$`/`$$...$$`, Markdown tables, code fences) and annotates flags (`has_latex`, `has_table`, `has_code`).
3. `ContentAnalyzer.build_chunk()` creates `TranslationChunk` with a context window of previous slides (3 slides for math/mixed, 1 for plain text).
4. `TranslationChain` extracts code blocks as placeholders, builds a prompt with system rules + glossary + context + target, calls the LLM, then restores code blocks.
5. `main.py` appends each translated slide to the output file with immediate flush; errors are written as HTML comments.

## Configuration

All configuration is via `.env` (see `.env.example`). Key variables:

| Variable | Default | Notes |
|---|---|---|
| `PDF_PATH` | `./input/document.pdf` | Input PDF |
| `LLM_PROVIDER` | `openai` | `openai`, `claude`, or `gemini` |
| `LLM_MODEL` | provider default | Override model (defaults: `gpt-4o`, `claude-sonnet-4-6`, `gemini-2.0-flash`) |
| `OUTPUT_PATH` | `./output/translated.md` | Appended to incrementally |
| `PRESERVE_CODE_BLOCKS` | `true` | Keep code blocks in English |
| `CONTEXT_WINDOW_MATH` | `3` | Previous slides passed as context for math/mixed content |
| `CONTEXT_WINDOW_DEFAULT` | `1` | Previous slides for plain text |

Settings are loaded via `get_settings()` (LRU-cached) and the LLM instance via `get_llm()` (also cached).

## Domain Context

This tool translates technical PDFs on **Concurrent and Distributed Systems** from English to Brazilian Portuguese. The `glossary.py` defines canonical PT-BR translations for 17 key terms (e.g., Deadlock → Impasse, Race Conditions → Condições de Corrida). LaTeX formulas must always be preserved verbatim; code blocks are preserved by default.
