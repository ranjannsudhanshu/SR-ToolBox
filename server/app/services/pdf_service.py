import io
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import pymupdf
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pypdf import PdfReader, PdfWriter
from pptx import Presentation
from pptx.util import Inches as PptxInches


MAX_FILE_SIZE = 50 * 1024 * 1024
SOFFICE = os.getenv("SOFFICE_PATH") or shutil.which("soffice") or shutil.which("libreoffice") or r"C:\Program Files\LibreOffice\program\soffice.com"


def validate_file(path: Path, extensions: set[str]):
    if path.suffix.lower() not in extensions:
        raise ValueError(
            f"Unsupported file format: {path.suffix}. "
            f"Allowed: {', '.join(sorted(extensions))}"
        )

    if not path.exists() or path.stat().st_size == 0:
        raise ValueError("Uploaded file is empty.")

    if path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Maximum file size is 50 MB per file.")


def parse_pages(value: str, total: int) -> list[int]:
    if not value.strip():
        raise ValueError("Enter page numbers, for example 1,3-5.")

    selected = set()

    try:
        for part in value.split(","):
            part = part.strip()

            if not part:
                continue

            if "-" in part:
                start, end = part.split("-", 1)
                start, end = int(start.strip()), int(end.strip())

                if start > end:
                    raise ValueError("Invalid page range.")

                selected.update(range(start, end + 1))
            else:
                selected.add(int(part))
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Invalid page numbers. Use a format such as 1,3-5."
        ) from error

    if not selected or min(selected) < 1 or max(selected) > total:
        raise ValueError(f"Page numbers must be between 1 and {total}.")

    return sorted(selected)


def merge_pdfs(files: list[Path], output: Path):
    writer = PdfWriter()

    for path in files:
        validate_file(path, {".pdf"})
        reader = PdfReader(str(path))

        if reader.is_encrypted:
            raise ValueError("Unlock encrypted PDFs before merging.")

        writer.append(reader)

    with output.open("wb") as stream:
        writer.write(stream)


def split_pdf(source: Path, output: Path, workdir: Path):
    validate_file(source, {".pdf"})
    reader = PdfReader(str(source))

    if reader.is_encrypted:
        raise ValueError("Unlock this PDF first.")

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, page in enumerate(reader.pages, start=1):
            writer = PdfWriter()
            writer.add_page(page)

            page_path = workdir / f"page_{index}.pdf"

            with page_path.open("wb") as stream:
                writer.write(stream)

            archive.write(page_path, f"page_{index}.pdf")

    return output


def compress_pdf(source: Path, output: Path):
    validate_file(source, {".pdf"})
    document = pymupdf.open(source)

    try:
        document.save(
            output,
            garbage=4,
            deflate=True,
            clean=True,
            deflate_images=True,
            deflate_fonts=True,
        )
    finally:
        document.close()


def rotate_pdf(source: Path, output: Path, rotation: int):
    if rotation not in {90, 180, 270}:
        raise ValueError("Rotation must be 90, 180 or 270.")

    validate_file(source, {".pdf"})
    document = pymupdf.open(source)

    try:
        for page in document:
            page.set_rotation((page.rotation + rotation) % 360)

        document.save(output, garbage=4, deflate=True)
    finally:
        document.close()


def protect_pdf(source: Path, output: Path, password: str):
    if len(password) < 6:
        raise ValueError("Password must contain at least 6 characters.")

    validate_file(source, {".pdf"})
    reader = PdfReader(str(source))

    if reader.is_encrypted:
        raise ValueError("This PDF is already encrypted.")

    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    writer.encrypt(user_password=password)

    with output.open("wb") as stream:
        writer.write(stream)


def unlock_pdf(source: Path, output: Path, password: str):
    validate_file(source, {".pdf"})
    reader = PdfReader(str(source))

    if reader.is_encrypted and not reader.decrypt(password):
        raise ValueError("Incorrect PDF password.")

    writer = PdfWriter()
    writer.clone_document_from_reader(reader)

    with output.open("wb") as stream:
        writer.write(stream)


def watermark_pdf(source: Path, output: Path, watermark: str):
    if not watermark.strip():
        raise ValueError("Watermark text cannot be empty.")

    validate_file(source, {".pdf"})
    document = pymupdf.open(source)

    try:
        for page in document:
            rect = page.rect
            page.insert_text(
                (rect.width * 0.18, rect.height * 0.55),
                watermark[:100],
                fontsize=30,
                color=(0.65, 0.65, 0.65),
                rotate=45,
                overlay=True,
            )

        document.save(output, garbage=4, deflate=True)
    finally:
        document.close()


def extract_or_remove_pages(
    source: Path,
    output: Path,
    page_numbers: str,
    remove: bool,
):
    validate_file(source, {".pdf"})
    reader = PdfReader(str(source))

    if reader.is_encrypted:
        raise ValueError("Unlock this PDF first.")

    selected = parse_pages(page_numbers, len(reader.pages))
    writer = PdfWriter()

    for index, page in enumerate(reader.pages, start=1):
        if (index in selected) != remove:
            writer.add_page(page)

    if len(writer.pages) == 0:
        raise ValueError("The operation would produce an empty PDF.")

    with output.open("wb") as stream:
        writer.write(stream)


def render_pdf(source: Path, output: Path, workdir: Path, image_format: str):
    validate_file(source, {".pdf"})
    document = pymupdf.open(source)

    try:
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
            for index, page in enumerate(document, start=1):
                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(1.5, 1.5),
                    alpha=False,
                )

                image_path = workdir / f"page_{index}.{image_format}"
                pixmap.save(image_path)
                archive.write(image_path, image_path.name)
                image_path.unlink(missing_ok=True)

        return output
    finally:
        document.close()


def jpg_to_pdf(files: list[Path], output: Path):
    images = []

    try:
        for path in files:
            validate_file(path, {".jpg", ".jpeg", ".png", ".webp"})
            image = Image.open(path).convert("RGB")
            images.append(image)

        if not images:
            raise ValueError("Upload at least one image.")

        images[0].save(
            output,
            "PDF",
            save_all=True,
            append_images=images[1:],
        )
    finally:
        for image in images:
            image.close()


def pdf_to_pptx(source: Path, output: Path):
    validate_file(source, {".pdf"})
    document = pymupdf.open(source)

    try:
        presentation = Presentation()
        presentation.slide_width = PptxInches(13.333)
        presentation.slide_height = PptxInches(7.5)

        blank_layout = presentation.slide_layouts[6]
        slide_width = presentation.slide_width
        slide_height = presentation.slide_height

        for page in document:
            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(1.5, 1.5),
                alpha=False,
            )

            image_stream = io.BytesIO(pixmap.tobytes("png"))
            slide = presentation.slides.add_slide(blank_layout)

            scale = min(
                slide_width / pixmap.width,
                slide_height / pixmap.height,
            )

            width = int(pixmap.width * scale)
            height = int(pixmap.height * scale)
            left = int((slide_width - width) / 2)
            top = int((slide_height - height) / 2)

            slide.shapes.add_picture(
                image_stream,
                left,
                top,
                width=width,
                height=height,
            )

        presentation.save(output)
    finally:
        document.close()


def pptx_to_pdf(source: Path, output: Path):
    validate_file(source, {".pptx", ".ppt"})

    if not (Path(SOFFICE).is_file() or shutil.which(SOFFICE)):
        raise RuntimeError(
            "LibreOffice not found. Install it or set SOFFICE_PATH in the server environment."
        )

    result = subprocess.run(
        [
            SOFFICE,
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(output.parent),
            str(source),
        ],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )

    generated = output.parent / f"{source.stem}.pdf"

    if result.returncode != 0 or not generated.exists():
        raise RuntimeError(
            "PowerPoint conversion failed. "
            + (result.stderr[-1000:] if result.stderr else result.stdout[-1000:])
        )

    if generated != output:
        shutil.move(str(generated), str(output))


def _try_ocr(page):
    """Use OCR only when the optional OCR dependencies are installed."""
    try:
        import pytesseract

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False,
        )

        image = Image.open(io.BytesIO(pixmap.tobytes("png")))
        text = pytesseract.image_to_string(image)
        image.close()

        return text.strip()
    except ImportError:
        return ""
    except Exception:
        return ""


def _font_size(block):
    sizes = [
        span.get("size", 11)
        for line in block.get("lines", [])
        for span in line.get("spans", [])
        if span.get("text", "").strip()
    ]
    return max(sizes, default=11)


def _add_text_block(word, block, page_width):
    paragraph = word.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(4)

    bbox = block.get("bbox", (0, 0, 0, 0))
    left = max(0, bbox[0] - 28)

    paragraph.paragraph_format.left_indent = Inches(
        min(left / 72, max(0, page_width / 72 - 1))
    )

    size = _font_size(block)

    if size >= 20:
        paragraph.style = word.styles["Heading 1"]
    elif size >= 15:
        paragraph.style = word.styles["Heading 2"]

    for line_index, line in enumerate(block.get("lines", [])):
        for span in line.get("spans", []):
            text = span.get("text", "")

            if not text:
                continue

            run = paragraph.add_run(text)
            run.font.size = Pt(max(6, min(span.get("size", 11), 36)))

            font_name = span.get("font", "").lower()
            flags = span.get("flags", 0)

            run.bold = "bold" in font_name or bool(flags & 16)
            run.italic = "italic" in font_name or bool(flags & 2)

        if line_index < len(block.get("lines", [])) - 1:
            paragraph.add_run().add_break()

    return paragraph


def _add_pdf_table(word, extracted_rows):
    if not extracted_rows:
        return

    rows = len(extracted_rows)
    columns = max((len(row) for row in extracted_rows), default=0)

    if columns == 0:
        return

    table = word.add_table(rows=rows, cols=columns)
    table.style = "Table Grid"

    for row_index, row in enumerate(extracted_rows):
        for column_index in range(columns):
            value = row[column_index] if column_index < len(row) else ""
            table.cell(row_index, column_index).text = str(value or "")


def pdf_to_word(source: Path, output: Path):
    """
    Convert PDF pages into an editable DOCX.
    Preserves text blocks, basic font styling, images and detectable tables.
    There is no artificial page-count restriction.
    """
    validate_file(source, {".pdf"})
    pdf = pymupdf.open(source)

    try:
        if pdf.is_encrypted:
            raise ValueError("Unlock this PDF before converting it.")

        if pdf.page_count == 0:
            raise ValueError("The PDF has no pages.")

        word = Document()
        first_page = pdf[0]
        first_rect = first_page.rect

        section = word.sections[0]
        section.page_width = Inches(first_rect.width / 72)
        section.page_height = Inches(first_rect.height / 72)
        section.top_margin = Inches(0.45)
        section.bottom_margin = Inches(0.45)
        section.left_margin = Inches(0.45)
        section.right_margin = Inches(0.45)

        word.styles["Normal"].font.name = "Arial"
        word.styles["Normal"].font.size = Pt(10)

        for page_index, page in enumerate(pdf):
            if page_index:
                word.add_page_break()

            page_dict = page.get_text("dict", sort=True)
            elements = []
            table_boxes = []

            # Detect tables where supported by the installed PyMuPDF version.
            try:
                table_finder = page.find_tables()
                for table in table_finder.tables:
                    extracted = table.extract()
                    if extracted:
                        bbox = tuple(table.bbox)
                        table_boxes.append(bbox)
                        elements.append(
                            (bbox[1], "table", extracted, bbox)
                        )
            except Exception:
                pass

            for block in page_dict.get("blocks", []):
                bbox = tuple(block.get("bbox", (0, 0, 0, 0)))

                if any(
                    bbox[0] >= table_box[0] - 2
                    and bbox[1] >= table_box[1] - 2
                    and bbox[2] <= table_box[2] + 2
                    and bbox[3] <= table_box[3] + 2
                    for table_box in table_boxes
                ):
                    continue

                if block.get("type") == 0:
                    text = "".join(
                        span.get("text", "")
                        for line in block.get("lines", [])
                        for span in line.get("spans", [])
                    ).strip()

                    if text:
                        elements.append((bbox[1], "text", block, bbox))

                elif block.get("type") == 1 and block.get("image"):
                    elements.append(
                        (bbox[1], "image", block.get("image"), bbox)
                    )

            elements.sort(key=lambda item: (item[0], item[3][0]))

            has_extractable_text = any(item[1] == "text" for item in elements)
            if not has_extractable_text:
                ocr_text = _try_ocr(page)
                if ocr_text:
                    elements.append((0, "ocr", ocr_text, (0, 0, 0, 0)))
                elif not elements:
                    word.add_paragraph(
                        "[No extractable text found. This page may be scanned. "
                        "Install Tesseract OCR to recognize scanned pages.]"
                    )

            elements.sort(key=lambda item: (item[0], item[3][0]))

            for _, element_type, content, bbox in elements:
                if element_type == "text":
                    _add_text_block(word, content, page.rect.width)

                elif element_type == "ocr":
                    for paragraph_text in content.splitlines():
                        if paragraph_text.strip():
                            word.add_paragraph(paragraph_text.strip())

                elif element_type == "table":
                    _add_pdf_table(word, content)

                elif element_type == "image":
                    try:
                        image_stream = io.BytesIO(content)
                        paragraph = word.add_paragraph()
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

                        available_width = max(
                            1,
                            page.rect.width / 72 - 0.9,
                        )

                        paragraph.add_run().add_picture(
                            image_stream,
                            width=Inches(available_width),
                        )
                    except Exception:
                        continue

        word.save(output)
    finally:
        pdf.close()


def word_to_pdf(source: Path, output: Path):
    validate_file(source, {".docx"})

    if not (Path(SOFFICE).is_file() or shutil.which(SOFFICE)):
        raise RuntimeError(
            "LibreOffice not found. Install it or set SOFFICE_PATH in the server environment."
        )

    result = subprocess.run(
        [
            SOFFICE,
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(output.parent),
            str(source),
        ],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )

    generated = output.parent / f"{source.stem}.pdf"

    if result.returncode != 0 or not generated.exists():
        raise RuntimeError(
            "Word to PDF conversion failed. "
            + (result.stderr[-1000:] if result.stderr else result.stdout[-1000:])
        )

    if generated != output:
        shutil.move(str(generated), str(output))


def organize_pdf(source: Path, output: Path, page_order: str):
    validate_file(source, {".pdf"})
    reader = PdfReader(str(source))
    if reader.is_encrypted:
        raise ValueError("Unlock this PDF before organizing pages.")
    order = parse_pages(page_order, len(reader.pages))
    if len(order) != len(reader.pages) or set(order) != set(range(1, len(reader.pages) + 1)):
        raise ValueError(f"Enter every page exactly once, for example 3,1,2. This PDF has {len(reader.pages)} pages.")
    writer = PdfWriter()
    for page_number in order:
        writer.add_page(reader.pages[page_number - 1])
    with output.open("wb") as stream:
        writer.write(stream)


def sign_pdf(source: Path, output: Path, signature: str):
    if not signature.strip():
        raise ValueError("Enter the signature text.")
    # This adds a visible text signature; it is not a certificate-backed digital signature.
    watermark_pdf(source, output, signature.strip()[:100])


def compare_pdfs(first: Path, second: Path, output: Path):
    validate_file(first, {".pdf"})
    validate_file(second, {".pdf"})
    a = pymupdf.open(first)
    b = pymupdf.open(second)
    try:
        lines = ["SR ToolBox PDF comparison report", "=" * 36,
                 f"First PDF pages: {a.page_count}", f"Second PDF pages: {b.page_count}", ""]
        max_pages = max(a.page_count, b.page_count)
        for index in range(max_pages):
            left = a[index].get_text("text").strip() if index < a.page_count else "[Page missing]"
            right = b[index].get_text("text").strip() if index < b.page_count else "[Page missing]"
            if left != right:
                lines.extend([f"PAGE {index + 1}: DIFFERENT", "-" * 20,
                              "FIRST:", left[:5000], "", "SECOND:", right[:5000], ""])
        if len(lines) == 5:
            lines.append("No text differences detected. Visual-only differences may not be represented.")
        output.write_text("\n".join(lines), encoding="utf-8")
    finally:
        a.close()
        b.close()


def repair_pdf(source: Path, output: Path):
    validate_file(source, {".pdf"})
    document = pymupdf.open(source)
    try:
        if document.is_encrypted:
            raise ValueError("Unlock this PDF before attempting repair.")
        document.save(output, garbage=4, clean=True, deflate=True)
    finally:
        document.close()


def pdf_to_excel(source: Path, output: Path):
    validate_file(source, {".pdf"})
    from openpyxl import Workbook
    document = pymupdf.open(source)
    workbook = Workbook()
    workbook.remove(workbook.active)
    try:
        for page_index, page in enumerate(document, start=1):
            sheet = workbook.create_sheet(title=f"Page {page_index}"[:31])
            try:
                tables = page.find_tables().tables
            except Exception:
                tables = []
            if tables:
                for table in tables:
                    for row in table.extract():
                        sheet.append([str(value or "") for value in row])
                    sheet.append([])
            else:
                for line in page.get_text("text", sort=True).splitlines():
                    if line.strip():
                        sheet.append([line.strip()])
            if sheet.max_row == 1 and sheet.max_column == 1 and sheet["A1"].value is None:
                sheet["A1"] = "No extractable text or tables found on this page."
        workbook.save(output)
    finally:
        document.close()


def excel_to_pdf(source: Path, output: Path):
    validate_file(source, {".xlsx", ".xls"})
    if not (Path(SOFFICE).is_file() or shutil.which(SOFFICE)):
        raise RuntimeError("LibreOffice not found. Install it or set SOFFICE_PATH in the server environment.")
    result = subprocess.run(
        [SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", str(output.parent), str(source)],
        capture_output=True, text=True, timeout=300, check=False,
    )
    generated = output.parent / f"{source.stem}.pdf"
    if result.returncode != 0 or not generated.exists():
        raise RuntimeError("Excel to PDF conversion failed. " + (result.stderr[-500:] if result.stderr else result.stdout[-500:]))
    if generated != output:
        shutil.move(str(generated), str(output))
