from pathlib import Path
import pypdfium2 as pdfium
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
from src.entities.slide import SlideMetadata, ContentType

_BATCH_SIZE = 50


class DoclingExtractor:
    def __init__(self):
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False
        pipeline_options.do_table_structure = False
        pipeline_options.do_chart_extraction = False
        pipeline_options.do_picture_classification = False
        pipeline_options.do_picture_description = False
        pipeline_options.do_code_enrichment = False
        pipeline_options.generate_page_images = False
        pipeline_options.generate_parsed_pages = False
        pipeline_options.generate_picture_images = False
        pipeline_options.generate_table_images = False
        self._converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )

    def extract(self, pdf_path: Path) -> list[SlideMetadata]:
        """
        Converte PDF para lista de SlideMetadata, um por página.
        Processa em batches para evitar OOM em PDFs grandes.
        """
        total_pages = self._get_page_count(pdf_path)
        markdown_parts: list[str] = []

        for start in range(1, total_pages + 1, _BATCH_SIZE):
            end = min(start + _BATCH_SIZE - 1, total_pages)
            result = self._converter.convert(
                str(pdf_path),
                page_range=(start, end),
            )
            part = result.document.export_to_markdown().strip()
            if part:
                markdown_parts.append(part)

        markdown = "\n---\n".join(markdown_parts)
        return self._split_into_slides(markdown)

    def _get_page_count(self, pdf_path: Path) -> int:
        doc = pdfium.PdfDocument(str(pdf_path))
        try:
            return len(doc)
        finally:
            doc.close()

    def _split_into_slides(self, markdown: str) -> list[SlideMetadata]:
        """
        Divide o Markdown em slides usando separadores de página do Docling.
        Docling emite '---' como separador entre páginas em PDFs de slides.
        """
        pages = markdown.split("\n---\n")
        slides = []
        for i, page_content in enumerate(pages, start=1):
            title = self._extract_title(page_content)
            slides.append(SlideMetadata(
                page_number=i,
                title=title,
                raw_markdown=page_content.strip(),
                content_type=ContentType.TEXT,
            ))
        return slides

    def _extract_title(self, markdown: str) -> str | None:
        """Extrai o primeiro header H1 ou H2 como título do slide."""
        for line in markdown.splitlines():
            if line.startswith("# ") or line.startswith("## "):
                return line.lstrip("#").strip()
        return None
