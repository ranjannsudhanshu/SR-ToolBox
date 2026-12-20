import csv
import html
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask
from docx import Document
from openpyxl import Workbook, load_workbook
from pptx import Presentation
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import mm

router = APIRouter(tags=["Document and Office Tools"])
MAX_SIZE = 50 * 1024 * 1024
CHUNK = 1024 * 1024


class PlainTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        if data.strip():
            self.parts.append(data.strip())


async def save_doc(upload: UploadFile, folder: Path, allowed: set[str]) -> Path:
    name = (upload.filename or "upload").replace("\\", "/").split("/")[-1]
    ext = Path(name).suffix.lower()
    if ext not in allowed:
        raise ValueError(f"Unsupported file format. Allowed: {', '.join(sorted(allowed))}")
    path = folder / f"{uuid4().hex}{ext}"
    size = 0
    with path.open("wb") as stream:
        while chunk := await upload.read(CHUNK):
            size += len(chunk)
            if size > MAX_SIZE:
                raise ValueError("Each document must be 50 MB or smaller.")
            stream.write(chunk)
    if size == 0:
        raise ValueError("Uploaded file is empty.")
    return path


def docx_text(path: Path) -> str:
    doc = Document(path)
    chunks = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            chunks.append(" | ".join(cell.text.strip() for cell in row.cells))
    return "\n".join(chunks)


def office_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".docx":
        return docx_text(path)
    if ext == ".pdf":
        import pymupdf
        pdf = pymupdf.open(path)
        try:
            return "\n".join(page.get_text("text", sort=True) for page in pdf)
        finally:
            pdf.close()
    if ext == ".pptx":
        presentation = Presentation(path)
        return "\n".join("\n".join(shape.text for shape in slide.shapes if getattr(shape, "has_text_frame", False)) for slide in presentation.slides)
    if ext in {".txt", ".md", ".markdown"}:
        return path.read_text(encoding="utf-8", errors="replace")
    if ext == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            return "\n".join(" | ".join(row) for row in csv.reader(stream))
    raise ValueError("This document type is not supported for text extraction.")


def make_pdf(text: str, output: Path, title: str):
    styles = getSampleStyleSheet()
    story = [Paragraph(html.escape(title), styles["Title"]), Spacer(1, 5 * mm)]
    for line in text.splitlines():
        story.append(Paragraph(html.escape(line) if line.strip() else " ", styles["BodyText"]))
        story.append(Spacer(1, 2 * mm))
    SimpleDocTemplate(str(output), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm).build(story)


@router.post("/api/v1/document/{operation}")
async def process_document(operation: str, files: list[UploadFile] = File(...)):
    allowed = {
        "word-viewer": {".docx"}, "excel-viewer": {".xlsx"}, "powerpoint-viewer": {".pptx"},
        "word-to-html": {".docx"}, "html-to-word": {".html", ".htm"},
        "csv-to-excel": {".csv"}, "excel-to-csv": {".xlsx"},
        "csv-viewer": {".csv"}, "markdown-to-pdf": {".md", ".markdown"},
        "text-to-pdf": {".txt"}, "document-word-counter": {".docx", ".pdf", ".txt"},
        "compare-documents": {".docx", ".pdf", ".txt"},
    }
    if operation not in allowed:
        raise HTTPException(404, "Unknown document operation.")
    if not files or len(files) > 2:
        raise HTTPException(400, "Upload one or two files as required.")
    if operation == "compare-documents" and len(files) != 2:
        raise HTTPException(400, "Select exactly two documents to compare.")
    if operation != "compare-documents" and len(files) != 1:
        raise HTTPException(400, "Select exactly one document.")
    work = Path(tempfile.mkdtemp(prefix="sr_document_"))
    try:
        paths = [await save_doc(f, work, allowed[operation]) for f in files]
        source = paths[0]
        if operation in {"word-viewer", "excel-viewer", "powerpoint-viewer", "csv-viewer"}:
            if operation == "excel-viewer":
                wb = load_workbook(source, read_only=True, data_only=True)
                content = {ws.title: [[cell for cell in row] for row in ws.iter_rows(values_only=True)] for ws in wb.worksheets}
                wb.close()
            elif operation == "powerpoint-viewer":
                presentation = Presentation(source)
                content = {"slides": [{"slide": i + 1, "text": "\n".join(shape.text for shape in slide.shapes if getattr(shape, "has_text_frame", False))} for i, slide in enumerate(presentation.slides)]}
            elif operation == "csv-viewer":
                with source.open("r", encoding="utf-8-sig", newline="") as stream:
                    content = list(csv.reader(stream))
            else:
                content = {"text": docx_text(source)}
            return JSONResponse({"operation": operation, "content": content}, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "word-to-html":
            body = "".join(f"<p>{html.escape(line)}</p>" for line in docx_text(source).splitlines() if line.strip())
            output = work / "document.html"
            output.write_text("<!doctype html><html><head><meta charset='utf-8'><title>Converted document</title></head><body>" + body + "</body></html>", encoding="utf-8")
            return FileResponse(output, filename="sr-toolbox-document.html", media_type="text/html", background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "html-to-word":
            parser = PlainTextParser()
            parser.feed(source.read_text(encoding="utf-8", errors="replace"))
            document = Document()
            for line in parser.parts:
                document.add_paragraph(line)
            output = work / "document.docx"
            document.save(output)
            return FileResponse(output, filename="sr-toolbox-document.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "csv-to-excel":
            workbook = Workbook()
            sheet = workbook.active
            with source.open("r", encoding="utf-8-sig", newline="") as stream:
                for row in csv.reader(stream):
                    sheet.append(row)
            output = work / "converted.xlsx"
            workbook.save(output)
            return FileResponse(output, filename="sr-toolbox-converted.xlsx", media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "excel-to-csv":
            workbook = load_workbook(source, read_only=True, data_only=True)
            sheet = workbook.active
            output = work / "converted.csv"
            with output.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                for row in sheet.iter_rows(values_only=True):
                    writer.writerow(list(row))
            workbook.close()
            return FileResponse(output, filename="sr-toolbox-converted.csv", media_type="text/csv", background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation in {"markdown-to-pdf", "text-to-pdf"}:
            output = work / "document.pdf"
            make_pdf(source.read_text(encoding="utf-8", errors="replace"), output, source.stem)
            return FileResponse(output, filename="sr-toolbox-document.pdf", media_type="application/pdf", background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "document-word-counter":
            text = office_text(source)
            return JSONResponse({"words": len(text.split()), "characters": len(text), "lines": len(text.splitlines())}, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
        if operation == "compare-documents":
            left, right = office_text(paths[0]), office_text(paths[1])
            a, b = left.splitlines(), right.splitlines()
            differences = []
            for index in range(max(len(a), len(b))):
                first = a[index] if index < len(a) else "[missing]"
                second = b[index] if index < len(b) else "[missing]"
                if first != second:
                    differences.append({"line": index + 1, "first": first, "second": second})
            return JSONResponse({"different": bool(differences), "difference_count": len(differences), "differences": differences[:500]}, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
    except ValueError as exc:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, str(exc))
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, "Could not process this document. Check the file format and try again.")
    finally:
        for upload in files:
            await upload.close()
