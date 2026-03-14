# Docling

Docling is a powerful document processing library that parses diverse document formats including PDF, DOCX, PPTX, XLSX, HTML, images, Markdown, LaTeX, and audio files into a unified, structured representation called `DoclingDocument`. It provides advanced PDF understanding with page layout analysis, reading order detection, table structure extraction, OCR for scanned documents, code and formula recognition, and image classification. The library supports both local execution for sensitive data processing and integration with various AI frameworks.

The core functionality centers around the `DocumentConverter` class, which handles the conversion pipeline with configurable options for different input formats. Docling offers multiple output formats including Markdown, HTML, JSON, YAML, plain text, and DocTags. It integrates seamlessly with popular gen AI frameworks like LangChain, LlamaIndex, Haystack, and Crew AI, and provides native chunking capabilities for RAG (Retrieval-Augmented Generation) applications through the `HybridChunker` and `HierarchicalChunker` classes.

## DocumentConverter.convert()

The primary method for converting a single document from a file path, URL, or document stream. Returns a `ConversionResult` containing a `DoclingDocument` with the parsed content and metadata about the conversion process.

```python
from docling.document_converter import DocumentConverter

# Convert from URL
converter = DocumentConverter()
result = converter.convert("https://arxiv.org/pdf/2408.09869")
print(result.document.export_to_markdown())

# Convert from local file
from pathlib import Path
result = converter.convert(Path("./document.pdf"))
print(result.document.export_to_markdown())

# Convert with headers for authenticated URLs
result = converter.convert(
    source="https://example.com/protected.pdf",
    headers={"Authorization": "Bearer token123"}
)

# Convert with page range limit
result = converter.convert(
    source="./large_document.pdf",
    max_num_pages=10,
    page_range=(1, 5)  # Process only pages 1-5
)
```

## DocumentConverter.convert_all()

Batch conversion method that processes multiple documents and yields `ConversionResult` objects as an iterator. Supports parallel processing and error handling options.

```python
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import ConversionStatus

converter = DocumentConverter()

# Convert multiple files
input_files = [
    Path("./doc1.pdf"),
    Path("./doc2.docx"),
    "https://arxiv.org/pdf/2408.09869",
]

# Batch conversion with error handling
for result in converter.convert_all(
    source=input_files,
    raises_on_error=False,  # Continue on errors
    max_num_pages=100,
):
    if result.status == ConversionStatus.SUCCESS:
        print(f"Converted: {result.input.file.name}")
        result.document.save_as_markdown(f"./output/{result.input.file.stem}.md")
    elif result.status == ConversionStatus.PARTIAL_SUCCESS:
        print(f"Partial: {result.input.file.name}")
        for error in result.errors:
            print(f"  Error: {error.error_message}")
    else:
        print(f"Failed: {result.input.file.name}")
```

## DocumentConverter with PDF Pipeline Options

Configure PDF processing with OCR, table structure extraction, and various enrichment models. The `PdfPipelineOptions` class provides extensive customization.

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    TableStructureOptions,
    TableFormerMode,
    EasyOcrOptions,
    TesseractOcrOptions,
)
from docling.datamodel.accelerator_options import AcceleratorOptions, AcceleratorDevice

# Configure pipeline with OCR and table extraction
pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True
pipeline_options.do_table_structure = True
pipeline_options.table_structure_options = TableStructureOptions(
    do_cell_matching=True,
    mode=TableFormerMode.ACCURATE,  # or TableFormerMode.FAST
)

# Configure OCR language
pipeline_options.ocr_options.lang = ["en", "de", "fr"]

# Configure accelerator (GPU/CPU)
pipeline_options.accelerator_options = AcceleratorOptions(
    num_threads=4,
    device=AcceleratorDevice.AUTO,  # AUTO, CPU, CUDA, MPS
)

# Enable enrichment models
pipeline_options.do_code_enrichment = True
pipeline_options.do_formula_enrichment = True
pipeline_options.do_picture_classification = True
pipeline_options.do_picture_description = True

# Generate page images for HTML export
pipeline_options.generate_page_images = True
pipeline_options.images_scale = 2.0

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)

result = converter.convert("./document.pdf")
print(result.document.export_to_markdown())
```

## DocumentConverter with VLM Pipeline

Use Vision Language Models (VLM) like GraniteDocling for document conversion with visual understanding capabilities.

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import VlmPipelineOptions, VlmConvertOptions
from docling.datamodel.vlm_engine_options import MlxVlmEngineOptions
from docling.pipeline.vlm_pipeline import VlmPipeline

# Basic VLM pipeline with default settings (GraniteDocling)
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_cls=VlmPipeline),
    }
)
result = converter.convert("https://arxiv.org/pdf/2501.17887")
print(result.document.export_to_markdown())

# Using VLM presets explicitly
vlm_options = VlmConvertOptions.from_preset("granite_docling")
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
    }
)

# Using MLX acceleration on Apple Silicon
vlm_options = VlmConvertOptions.from_preset(
    "granite_docling",
    engine_options=MlxVlmEngineOptions(),
)
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(
            pipeline_cls=VlmPipeline,
            pipeline_options=VlmPipelineOptions(vlm_options=vlm_options),
        ),
    }
)
result = converter.convert("./document.pdf")
```

## DocumentConverter.convert_string()

Convert document content provided as a string (Markdown or HTML format) without needing a file.

```python
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat

converter = DocumentConverter()

# Convert Markdown content
markdown_content = """
# My Document

This is a paragraph with **bold** and *italic* text.

## Section 1

- Item 1
- Item 2

| Column A | Column B |
|----------|----------|
| Value 1  | Value 2  |
"""

result = converter.convert_string(
    content=markdown_content,
    format=InputFormat.MD,
    name="my_document",  # Optional filename
)
print(result.document.export_to_markdown())

# Convert HTML content
html_content = """
<html>
<body>
<h1>Document Title</h1>
<p>Introduction paragraph.</p>
<table>
    <tr><th>Name</th><th>Value</th></tr>
    <tr><td>Item 1</td><td>100</td></tr>
</table>
</body>
</html>
"""

result = converter.convert_string(
    content=html_content,
    format=InputFormat.HTML,
)
print(result.document.export_to_markdown())
```

## DoclingDocument Export Methods

The `DoclingDocument` class provides multiple export methods to output the converted document in various formats.

```python
from docling.document_converter import DocumentConverter
from docling_core.types.doc import ImageRefMode
from pathlib import Path

converter = DocumentConverter()
result = converter.convert("./document.pdf")
doc = result.document

# Export to Markdown
markdown_text = doc.export_to_markdown()
print(markdown_text)

# Export to plain text (no formatting)
plain_text = doc.export_to_markdown(strict_text=True)

# Export to HTML
html_content = doc.export_to_html()

# Export to JSON dictionary
json_dict = doc.export_to_dict()

# Export to DocTags format
doctags = doc.export_to_doctags()

# Save to files with image handling options
output_dir = Path("./output")
output_dir.mkdir(exist_ok=True)

# Save with embedded images (base64)
doc.save_as_json(output_dir / "doc.json", image_mode=ImageRefMode.EMBEDDED)
doc.save_as_html(output_dir / "doc.html", image_mode=ImageRefMode.EMBEDDED)
doc.save_as_markdown(output_dir / "doc.md", image_mode=ImageRefMode.EMBEDDED)

# Save with placeholder images
doc.save_as_json(output_dir / "doc.json", image_mode=ImageRefMode.PLACEHOLDER)

# Save with referenced images (creates separate image files)
doc.save_as_markdown(output_dir / "doc.md", image_mode=ImageRefMode.REFERENCED)

# Save as YAML
doc.save_as_yaml(output_dir / "doc.yaml")

# Save DocTags
doc.save_as_doctags(output_dir / "doc.doctags")
```

## Table Extraction and Export

Extract tables from documents and export them as pandas DataFrames, CSV, or HTML.

```python
from docling.document_converter import DocumentConverter
import pandas as pd

converter = DocumentConverter()
result = converter.convert("./document.pdf")

# Iterate through all tables in the document
for table_idx, table in enumerate(result.document.tables):
    # Export to pandas DataFrame
    df: pd.DataFrame = table.export_to_dataframe(doc=result.document)

    # Print as markdown table
    print(f"Table {table_idx + 1}:")
    print(df.to_markdown())
    print()

    # Save as CSV
    df.to_csv(f"./output/table_{table_idx + 1}.csv", index=False)

    # Export to HTML
    html_table = table.export_to_html(doc=result.document)
    with open(f"./output/table_{table_idx + 1}.html", "w") as f:
        f.write(html_table)

# Access table metadata
for table in result.document.tables:
    print(f"Table rows: {table.data.num_rows}")
    print(f"Table columns: {table.data.num_cols}")
```

## HybridChunker for RAG Applications

Use the `HybridChunker` to split documents into semantically meaningful chunks for embedding and retrieval.

```python
from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker

converter = DocumentConverter()
result = converter.convert("./document.pdf")

# Initialize chunker with tokenizer
chunker = HybridChunker(
    tokenizer="sentence-transformers/all-MiniLM-L6-v2",  # Or any HF tokenizer
    max_tokens=512,      # Maximum tokens per chunk
    merge_peers=True,    # Merge small adjacent chunks
)

# Generate chunks
chunks = list(chunker.chunk(result.document))

for i, chunk in enumerate(chunks):
    # Get the contextualized text (includes metadata)
    text = chunker.contextualize(chunk)
    print(f"Chunk {i + 1} ({len(text)} chars):")
    print(text[:200] + "..." if len(text) > 200 else text)
    print()

    # Access chunk metadata
    print(f"  Headings: {chunk.meta.headings}")
    print(f"  Page: {chunk.meta.page}")
    print()

# Use with embedding model
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
texts = [chunker.contextualize(chunk) for chunk in chunks]
embeddings = model.encode(texts)
print(f"Generated {len(embeddings)} embeddings with shape {embeddings[0].shape}")
```

## OCR Configuration Options

Configure different OCR engines including RapidOCR, EasyOCR, Tesseract, and automatic selection.

```python
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    OcrAutoOptions,
    RapidOcrOptions,
    EasyOcrOptions,
    TesseractOcrOptions,
    TesseractCliOcrOptions,
)

pipeline_options = PdfPipelineOptions()
pipeline_options.do_ocr = True

# Auto-select best available OCR engine
pipeline_options.ocr_options = OcrAutoOptions()

# Use RapidOCR (fast, multi-backend)
pipeline_options.ocr_options = RapidOcrOptions(
    lang=["english", "chinese"],
    backend="onnxruntime",  # or "openvino", "paddle", "torch"
    text_score=0.5,
)

# Use EasyOCR (80+ languages)
pipeline_options.ocr_options = EasyOcrOptions(
    lang=["en", "fr", "de"],
    use_gpu=True,
    confidence_threshold=0.5,
)

# Use Tesseract OCR
pipeline_options.ocr_options = TesseractOcrOptions(
    lang=["eng", "deu"],  # Tesseract language codes
)

# Use Tesseract CLI (system installation)
pipeline_options.ocr_options = TesseractCliOcrOptions(
    lang=["eng"],
    psm=3,  # Page segmentation mode
)

# Force full-page OCR (for scanned documents)
pipeline_options.ocr_options.force_full_page_ocr = True

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)
result = converter.convert("./scanned_document.pdf")
```

## ConversionResult Save and Load

Save and load conversion results including all metadata, pages, and timing information.

```python
from docling.document_converter import DocumentConverter
from docling.datamodel.document import ConversionAssets
from pathlib import Path

converter = DocumentConverter()
result = converter.convert("./document.pdf")

# Save complete conversion result (ZIP archive)
result.save(filename=Path("./output/conversion_result.zip"))

# Load saved conversion result
loaded = ConversionAssets.load(Path("./output/conversion_result.zip"))

# Access loaded data
print(f"Status: {loaded.status}")
print(f"Pages: {len(loaded.pages)}")
print(f"Errors: {loaded.errors}")
print(f"Timings: {list(loaded.timings.keys())}")

# Export loaded document
print(loaded.document.export_to_markdown())
```

## CLI Usage

Docling provides a command-line interface for document conversion with extensive options.

```bash
# Basic conversion to Markdown
docling document.pdf

# Convert from URL
docling https://arxiv.org/pdf/2408.09869

# Specify output format
docling document.pdf --to json --to md --to html

# Use VLM pipeline with GraniteDocling
docling --pipeline vlm --vlm-model granite_docling document.pdf

# Configure OCR
docling document.pdf --ocr-engine rapidocr --ocr-lang en,de

# Force full-page OCR for scanned documents
docling scanned.pdf --force-ocr

# Specify output directory
docling document.pdf --output ./results/

# Enable table structure extraction
docling document.pdf --tables --table-mode accurate

# Enable enrichment models
docling document.pdf --enrich-code --enrich-formula --enrich-picture-classes

# Set verbosity level
docling document.pdf -v    # Info logging
docling document.pdf -vv   # Debug logging

# Process multiple files or directories
docling ./documents/*.pdf
docling ./documents/

# Convert specific formats only
docling ./mixed_docs/ --from pdf --from docx

# Show version
docling --version
```

## Multi-Format Conversion

Configure the converter to handle multiple document formats with specific options for each.

```python
from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption,
    WordFormatOption,
    PowerpointFormatOption,
    ExcelFormatOption,
    HTMLFormatOption,
    MarkdownFormatOption,
)
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

# Configure PDF with advanced options
pdf_options = PdfPipelineOptions()
pdf_options.do_ocr = True
pdf_options.do_table_structure = True

# Create converter with multiple format options
converter = DocumentConverter(
    allowed_formats=[
        InputFormat.PDF,
        InputFormat.DOCX,
        InputFormat.PPTX,
        InputFormat.XLSX,
        InputFormat.HTML,
        InputFormat.MD,
        InputFormat.IMAGE,
    ],
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_options),
        InputFormat.DOCX: WordFormatOption(),
        InputFormat.PPTX: PowerpointFormatOption(),
        InputFormat.XLSX: ExcelFormatOption(),
        InputFormat.HTML: HTMLFormatOption(),
        InputFormat.MD: MarkdownFormatOption(),
    }
)

# Convert various formats
pdf_result = converter.convert("./report.pdf")
docx_result = converter.convert("./document.docx")
pptx_result = converter.convert("./slides.pptx")
xlsx_result = converter.convert("./spreadsheet.xlsx")
html_result = converter.convert("./page.html")

# All results have the same DoclingDocument interface
for result in [pdf_result, docx_result, pptx_result]:
    print(f"Document: {result.input.file.name}")
    print(f"Tables: {len(result.document.tables)}")
    print(f"Pictures: {len(result.document.pictures)}")
    print()
```

## Document Stream Input

Process documents from in-memory byte streams instead of files.

```python
from io import BytesIO
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import DocumentStream

converter = DocumentConverter()

# Read file into memory
with open("./document.pdf", "rb") as f:
    pdf_bytes = f.read()

# Create document stream
stream = DocumentStream(
    name="my_document.pdf",
    stream=BytesIO(pdf_bytes),
)

# Convert from stream
result = converter.convert(stream)
print(result.document.export_to_markdown())

# Useful for processing downloaded content
import requests

response = requests.get("https://example.com/document.pdf")
stream = DocumentStream(
    name="downloaded.pdf",
    stream=BytesIO(response.content),
)
result = converter.convert(stream)
```

## Summary

Docling is designed for production document processing workflows that require reliable extraction of text, tables, images, and structural elements from diverse document formats. The library excels at PDF understanding with its advanced layout analysis, OCR capabilities, and support for scanned documents. Its unified `DoclingDocument` representation enables consistent downstream processing regardless of the input format.

Key integration patterns include using `DocumentConverter` for single or batch document processing, configuring `PdfPipelineOptions` for OCR and table extraction, employing VLM pipelines for visual understanding tasks, and leveraging `HybridChunker` for RAG applications. The library integrates with popular AI frameworks through its chunking API and supports various export formats for different use cases. For high-volume processing, the batch conversion API with configurable error handling allows robust pipeline construction, while the CLI provides quick access to all features without writing code.
