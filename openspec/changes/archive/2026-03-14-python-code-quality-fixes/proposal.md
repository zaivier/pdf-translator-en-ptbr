## Why

The Python code review identified 13 issues spanning resource safety, type correctness, error handling, observability, and PEP 8 compliance. These issues range from resource leaks and silent type errors that could corrupt output, to style inconsistencies that hinder maintainability. Addressing them now establishes a solid quality baseline before the codebase grows.

## What Changes

**Resource Safety**
- `_get_page_count` in `docling_extractor.py`: wrap `pdfium.PdfDocument` in `try/finally` to guarantee `doc.close()` always runs
- `output_path.write_text("")` in `main.py`: add `encoding="utf-8"` for consistency with subsequent `open(..., encoding="utf-8")`

**Error Handling & Type Safety**
- `except Exception` in `main.py`: keep broad catch (intent is to tolerate any LLM/network failure) but document explicitly with comment and pylint suppression annotation
- `response.content` in `translation_chain.py`: validate type with `isinstance(..., str)`; raise `ValueError` with descriptive message if not `str`

**Observability**
- `main.py`: replace all `print()` calls with `logging` module; configure via `basicConfig` in `__main__` guard; use `%-style` formatting

**DRY / Code Quality**
- Duplicated `re.compile(r'```[\s\S]+?```')`: remove inline compilation in `translation_chain.py`; import `_CODE_BLOCK` from `content_analyzer`
- `_extract_code_blocks` closure: introduce `counter = 0` + `nonlocal counter` to make mutable state explicit
- Inner `replace()` function: add type annotations `match: re.Match` and `-> str`

**Style & Minor Fixes (PEP 8)**
- `llm_factory.py`: translate `get_llm()` docstring from Portuguese to English
- `glossary.py`, `content_analyzer.py`, `config.py`: remove vertical alignment of operators/values
- `main.py`: fix `i+1` → `i + 1`
- `llm_factory.py`: document deferred imports with comment explaining optional provider dependency pattern
- `slide.py`: add `content_type: ContentType = ContentType.TEXT` default (all callers already pass it explicitly)

## Capabilities

### New Capabilities

- `resource-safety`: Guarantee file/document handles are always released via `try/finally`, preventing resource leaks on exceptions
- `llm-response-validation`: Validate LLM response content type before use in the translation pipeline
- `pipeline-logging`: Structured logging for the translation pipeline using Python's `logging` module instead of `print()`

### Modified Capabilities

_(none — no spec-level behavioral changes; all modifications are implementation quality improvements)_

## Impact

- **Files modified**: `src/app/main.py`, `src/features/extractor/docling_extractor.py`, `src/features/translator/translation_chain.py`, `src/features/translator/content_analyzer.py` (import only), `src/shared/llm_factory.py`, `src/shared/glossary.py`, `src/shared/config.py`, `src/entities/slide.py`
- **No API changes**: All public interfaces remain identical
- **No dependency changes**: Uses only stdlib `logging` (already available); no new packages
- **Behavioral impact**: LLM type validation may cause per-slide errors (written as HTML comments) when an unsupported model returns non-string content — this is the desired behavior
