import logging
from pathlib import Path
from src.shared.config import get_settings
from src.features.extractor import DoclingExtractor
from src.features.translator.content_analyzer import analyze_slide, build_chunk
from src.features.translator.translation_chain import translate_chunk

logger = logging.getLogger(__name__)


def main():
    settings = get_settings()

    pdf_path = settings.pdf_path
    output_path = settings.output_path

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF não encontrado: {pdf_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("", encoding="utf-8")  # limpa arquivo de saída

    logger.info("Extraindo PDF: %s", pdf_path)
    extractor = DoclingExtractor()
    slides = extractor.extract(pdf_path)

    logger.info("Analisando %d slides...", len(slides))
    slides = [analyze_slide(s) for s in slides]

    logger.info("Iniciando tradução incremental...")
    with output_path.open("a", encoding="utf-8") as f:
        for i, slide in enumerate(slides):
            chunk = build_chunk(slides, i)
            logger.info(
                "  [%d/%d] Traduzindo: %s",
                i + 1,
                len(slides),
                slide.title or f"Slide {slide.page_number}",
            )

            try:
                translated = translate_chunk(chunk)
                f.write(translated)
                f.write("\n\n---\n\n")
                f.flush()  # append imediato — garante persistência
            except Exception as e:  # pylint: disable=broad-except  # intentional: tolerates any LLM/network failure to allow pipeline to continue
                logger.error("  ERRO no slide %d: %s", slide.page_number, e)
                f.write(f"<!-- ERRO DE TRADUÇÃO NO SLIDE {slide.page_number}: {e} -->\n\n")
                f.flush()

    logger.info("Tradução concluída! Saída: %s", output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
