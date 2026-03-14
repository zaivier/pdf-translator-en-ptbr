# llm-response-validation Specification

## Purpose
TBD - created by archiving change python-code-quality-fixes. Update Purpose after archive.
## Requirements
### Requirement: LLM response content type is validated before use
The system SHALL validate that `response.content` is of type `str` after invoking the LLM. If the content is not a `str`, the system SHALL raise a `ValueError` with a descriptive message that includes the actual type and a truncated representation of the value.

#### Scenario: LLM returns a string response
- **WHEN** the LLM returns a response whose `.content` attribute is a `str`
- **THEN** `translate_chunk` proceeds normally and returns the translated string

#### Scenario: LLM returns a non-string response
- **WHEN** the LLM returns a response whose `.content` attribute is not a `str` (e.g., `list`)
- **THEN** a `ValueError` is raised with a message that includes the actual type name and a truncated repr of the content

#### Scenario: ValueError from LLM validation is captured per-slide
- **WHEN** `translate_chunk` raises `ValueError` due to unexpected response type
- **THEN** `main()` catches the exception and writes an HTML error comment for that slide, then continues with remaining slides

