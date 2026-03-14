## Context

The codebase is a single-process CLI pipeline (PDF → Markdown → LLM → output.md). It runs as a script, never as an importable library. All changes in this diff are isolated quality improvements — no new features, no architectural shifts. The pipeline executes sequentially: extract → analyze → chunk → translate → write.

Current pain points driving this change:
- `pdfium.PdfDocument` is manually closed without `try/finally` — a leaked file handle if an exception occurs between open and close
- `print()` gives no log levels, can't be silenced, and uses f-strings (prevents lazy evaluation)
- `response.content` from LangChain is consumed without type check — newer model configs may return `list[ContentBlock]` instead of `str`
- The `_CODE_BLOCK` regex is compiled twice in two separate modules
- Several PEP 8 violations (vertical alignment, missing spaces, Portuguese docstring) reduce readability and IDE tooling effectiveness

## Goals / Non-Goals

**Goals:**
- Guarantee `pdfium.PdfDocument` handle is always released via `try/finally`
- Replace `print()` with `logging` while preserving identical console output for the user
- Fail fast with a descriptive error when LLM returns unexpected content type
- Remove regex duplication by importing `_CODE_BLOCK` from the single source of truth
- Make closure side-effect in `_extract_code_blocks` explicit via `nonlocal`
- Fix all identified PEP 8 style issues (vertical alignment, spacing, annotations)
- Translate Portuguese docstring to English
- Add `ContentType.TEXT` default to `SlideMetadata.content_type`

**Non-Goals:**
- Module-level docstrings (separate change)
- Class-level docstrings (separate change)
- Changing pipeline behavior, output format, or configuration
- Adding structured logging (JSON format, log files, log rotation)
- Replacing broad `except Exception` with narrower exceptions (user decision: keep broad, document intent)

## Decisions

### Decision 1: `logging.basicConfig` in `__main__` guard, not inside `main()`

**Chosen**: Configure logging in the `if __name__ == "__main__":` block, outside `main()`.

```python
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
```

**Alternatives considered**:
- *Inside `main()`*: Would configure logging every call, making `main()` harder to test in isolation (logger state is global).
- *Module-level `basicConfig`*: Would configure the root logger at import time, potentially affecting other libraries that import this module.

**Rationale**: The project is always a script. `__main__` guard is the canonical place for script initialization. `format="%(message)s"` keeps output identical to current `print()` behavior.

### Decision 2: Import `_CODE_BLOCK` from `content_analyzer` (not move to shared)

**Chosen**: `translation_chain.py` imports `_CODE_BLOCK` directly from `src.features.translator.content_analyzer`.

**Alternatives considered**:
- *Move to `src/shared/`*: Would be the cleanest long-term home, but introduces a dependency from `content_analyzer` on `shared` that currently doesn't exist, and changes more files.
- *Rename to `CODE_BLOCK_PATTERN` (without underscore)*: More semantically correct if exported, but adds churn without functional benefit.

**Rationale**: Both modules are in the same `translator` feature package. The change is minimal (one import line added, one `re.compile` removed). The `_` prefix convention is a guideline, not a hard rule — cross-file use within the same feature package is acceptable.

### Decision 3: `nonlocal counter` over index-based `len(placeholders)`

**Chosen**: Explicit `counter = 0` + `nonlocal counter` in `_extract_code_blocks`.

**Alternatives considered**:
- *Keep `len(placeholders)`*: Works correctly but the mutation of `placeholders` by the inner function is non-obvious — a reader must trace the closure to understand the key generation.

**Rationale**: `nonlocal` makes the intent clear: the inner function deliberately modifies outer scope state. This is the Python idiom for explicit closure mutation.

### Decision 4: `ValueError` for unexpected LLM response type

**Chosen**: Raise `ValueError` with a descriptive message including the actual type and a truncated repr.

**Rationale**: `ValueError` is the correct exception for "value of the right type but wrong content" situations. It will be caught by the broad `except Exception` in `main.py` and written as an HTML comment for that slide — consistent with how other per-slide errors are handled.

## Risks / Trade-offs

**[Risk] Logging configuration affects root logger** → `basicConfig` configures the root logger, which could suppress or alter output from `docling`, `langchain`, or `pypdfium2` if they also use logging. Mitigation: `format="%(message)s"` only affects format; third-party libraries set their own handlers. If noise appears, add `logging.getLogger("docling").setLevel(logging.WARNING)` etc.

**[Risk] `_CODE_BLOCK` import creates intra-feature coupling** → `translation_chain.py` now depends on `content_analyzer.py` within the same feature package. Mitigation: Both files are cohesive parts of the `translator` feature; this coupling is acceptable and well-scoped.

**[Risk] `SlideMetadata.content_type` default changes Pydantic validation** → Field goes from required to optional. Any code that relied on Pydantic raising `ValidationError` when `content_type` is omitted will no longer get that error. Mitigation: All existing callsites pass `content_type` explicitly — no behavioral change in practice.

## Migration Plan

All changes are in-place file edits. No database migrations, no API changes, no deployment steps. The change can be applied and reverted via git.

## Open Questions

_(none — all decisions resolved during exploration)_
