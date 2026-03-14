from pydantic import BaseModel
from src.entities.slide import SlideMetadata


class TranslationChunk(BaseModel):
    target: SlideMetadata               # slide a traduzir
    context_slides: list[SlideMetadata] # slides anteriores para contexto
    should_translate_code: bool = False  # se False, preserva blocos de código intactos
