## 1. Resource Safety

- [x] 1.1 Wrap `pdfium.PdfDocument` in `try/finally` in `DoclingExtractor._get_page_count` (`docling_extractor.py:51-55`)
- [x] 1.2 Add `encoding="utf-8"` to `output_path.write_text("")` in `main.py:18`

## 2. Error Handling & Type Safety

- [x] 2.1 Add `# pylint: disable=broad-except` and explanatory comment to `except Exception` block in `main.py:38`
- [x] 2.2 Add `isinstance(response.content, str)` validation in `translate_chunk` (`translation_chain.py:58`); raise `ValueError` with type info if not `str`

## 3. Logging Migration

- [x] 3.1 Add `import logging` and `logger = logging.getLogger(__name__)` at module level in `main.py`
- [x] 3.2 Replace all `print()` calls in `main.py` with `logger.info(...)` or `logger.error(...)` using `%-style` formatting
- [x] 3.3 Add `logging.basicConfig(level=logging.INFO, format="%(message)s")` in the `if __name__ == "__main__":` guard in `main.py`, before `main()`

## 4. translation_chain.py Code Quality

- [x] 4.1 Add `from src.features.translator.content_analyzer import _CODE_BLOCK` import in `translation_chain.py`
- [x] 4.2 Remove the inline `pattern = re.compile(r'```[\s\S]+?```')` from `_extract_code_blocks` and replace its usage with the imported `_CODE_BLOCK`
- [x] 4.3 Replace `len(placeholders)` key pattern with `counter = 0` + `nonlocal counter` in `_extract_code_blocks`
- [x] 4.4 Add type annotations to the inner `replace()` function: `match: re.Match` parameter and `-> str` return type

## 5. Style & Minor Fixes

- [x] 5.1 Translate `get_llm()` docstring from Portuguese to English in `llm_factory.py:40`
- [x] 5.2 Add comments to each deferred import block in `llm_factory.py` explaining the optional provider dependency pattern
- [x] 5.3 Remove vertical alignment (extra spaces) from `GLOSSARY` dict in `glossary.py`
- [x] 5.4 Remove vertical alignment from regex assignments in `content_analyzer.py` (`_LATEX_BLOCK`, `_TABLE_ROW`, `_CODE_BLOCK`)
- [x] 5.5 Remove vertical alignment from inline comments in `config.py`
- [x] 5.6 Fix `i+1` → `i + 1` in `main.py:31`
- [x] 5.7 Add default value `content_type: ContentType = ContentType.TEXT` to `SlideMetadata` in `slide.py:17`
