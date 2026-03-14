# pipeline-logging Specification

## Purpose
TBD - created by archiving change python-code-quality-fixes. Update Purpose after archive.
## Requirements
### Requirement: Pipeline progress uses logging instead of print
The system SHALL use Python's `logging` module for all pipeline progress and error messages in `main.py`. The module-level logger SHALL be created with `logging.getLogger(__name__)`. All messages SHALL use `%-style` formatting (not f-strings).

#### Scenario: Progress messages appear on the console
- **WHEN** the pipeline runs as a script (`python -m src.app.main`)
- **THEN** all progress messages (extraction, analysis, translation progress, completion) appear on the console at INFO level, with the same content as before

#### Scenario: Error messages use ERROR level
- **WHEN** a per-slide translation error is caught
- **THEN** the error is logged at ERROR level (not INFO)

### Requirement: Logging is configured in the __main__ guard
The system SHALL configure logging via `logging.basicConfig(level=logging.INFO, format="%(message)s")` inside the `if __name__ == "__main__":` block, before calling `main()`. This ensures logging is only configured when the module is run as a script.

#### Scenario: Script is run directly
- **WHEN** `python -m src.app.main` is executed
- **THEN** `basicConfig` is called before `main()`, and all INFO-level messages are printed to stderr with no timestamp or level prefix (format: `%(message)s`)

#### Scenario: Module is imported (future use)
- **WHEN** `main.py` is imported by another module
- **THEN** `basicConfig` is NOT called at import time, leaving logging configuration to the caller

