from pathlib import Path
from typing import Literal
from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # PDF
    pdf_path: Path = PROJECT_ROOT / "input/document.pdf"

    # LLM
    llm_provider: Literal["openai", "claude", "gemini"] = "openai"
    llm_model: str | None = None  # override opcional

    # API Keys
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    gemini_api_key: str | None = None

    # Output
    output_path: Path = PROJECT_ROOT / "output/translated.md"

    # Context tuning
    context_window_math: int = 3  # slides anteriores p/ LaTeX
    context_window_default: int = 1
    preserve_code_blocks: bool = True

    model_config = SettingsConfigDict(env_file=str(PROJECT_ROOT / ".env"))

    @model_validator(mode="after")
    def resolve_relative_paths(self) -> "Settings":
        if not self.pdf_path.is_absolute():
            self.pdf_path = PROJECT_ROOT / self.pdf_path
        if not self.output_path.is_absolute():
            self.output_path = PROJECT_ROOT / self.output_path
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
