# resource-safety Specification

## Purpose
TBD - created by archiving change python-code-quality-fixes. Update Purpose after archive.
## Requirements
### Requirement: PDF document handle is always released
The system SHALL release the `pdfium.PdfDocument` handle via `try/finally` in `_get_page_count`, ensuring `doc.close()` is called even when an exception occurs during page count retrieval.

#### Scenario: Normal page count retrieval
- **WHEN** `_get_page_count` is called with a valid PDF path
- **THEN** the document is opened, the page count is returned, and `doc.close()` is called before the method returns

#### Scenario: Exception during page count retrieval
- **WHEN** `_get_page_count` raises an exception after opening the document
- **THEN** `doc.close()` is still called before the exception propagates

### Requirement: Output file is cleared with explicit UTF-8 encoding
The system SHALL use `encoding="utf-8"` when calling `output_path.write_text("")` to clear the output file, consistent with the `encoding="utf-8"` used in the subsequent `open()` call.

#### Scenario: Output file cleared before translation
- **WHEN** `main()` clears the output file at startup
- **THEN** the file is opened and written with UTF-8 encoding

