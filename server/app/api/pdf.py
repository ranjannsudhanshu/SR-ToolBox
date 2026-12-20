import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app.services import pdf_service


router = APIRouter(prefix="/api/v1/pdf", tags=["PDF Tools"])

MAX_UPLOAD_SIZE = 50 * 1024 * 1024
MAX_FILES = 20
CHUNK_SIZE = 1024 * 1024


@router.post("/{operation}")
async def process_pdf(
    operation: str,
    files: Annotated[list[UploadFile], File(...)],
    pages: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
    watermark_text: Annotated[str, Form()] = "",
    rotation: Annotated[int, Form()] = 90,
):
    supported = {
        "merge", "split", "compress", "rotate",
        "protect", "unlock", "watermark",
        "extract-pages", "remove-pages",
        "to-jpg", "to-png", "jpg-to-pdf",
        "pdf-to-pptx", "pptx-to-pdf",
        "pdf-to-word", "word-to-pdf", "pdf-to-excel", "excel-to-pdf",
        "organize", "sign", "compare", "repair",
    }

    if operation not in supported:
        raise HTTPException(status_code=404, detail="Unknown PDF operation.")

    allowed_extensions = {
        "merge": {".pdf"}, "split": {".pdf"}, "compress": {".pdf"},
        "rotate": {".pdf"}, "protect": {".pdf"}, "unlock": {".pdf"},
        "watermark": {".pdf"}, "extract-pages": {".pdf"},
        "remove-pages": {".pdf"}, "to-jpg": {".pdf"}, "to-png": {".pdf"},
        "jpg-to-pdf": {".jpg", ".jpeg", ".png", ".webp"},
        "pdf-to-pptx": {".pdf"}, "pptx-to-pdf": {".pptx", ".ppt"},
        "pdf-to-word": {".pdf"}, "word-to-pdf": {".docx"},
    }

    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one file.")

    if len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_FILES} files allowed per request.",
        )

    workdir = Path(tempfile.mkdtemp(prefix="sr_toolbox_"))
    saved_files = []

    try:
        # Save uploads in chunks instead of loading the entire file into RAM.
        for upload in files:
            # Normalize both Windows and POSIX separators before using the name.
            original_name = (upload.filename or "upload").replace("\\\\", "/").split("/")[-1]
            extension = Path(original_name).suffix.lower()

            if extension not in allowed_extensions[operation]:
                allowed = ", ".join(sorted(allowed_extensions[operation]))
                raise ValueError(f"Unsupported file type for this operation. Allowed: {allowed}.")

            file_path = workdir / f"{uuid.uuid4().hex}{extension}"
            total_size = 0

            with file_path.open("wb") as destination:
                while True:
                    chunk = await upload.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    total_size += len(chunk)

                    if total_size > MAX_UPLOAD_SIZE:
                        raise ValueError(
                            "Each uploaded file must be 50 MB or smaller."
                        )

                    destination.write(chunk)

            if total_size == 0:
                raise ValueError("Uploaded file is empty.")

            saved_files.append(file_path)
            await upload.close()

        source = saved_files[0]
        output = workdir / "result"

        if operation == "merge":
            if len(saved_files) < 2:
                raise ValueError("Upload at least two PDF files.")

            output = output.with_suffix(".pdf")
            pdf_service.merge_pdfs(saved_files, output)

        elif operation == "split":
            output = output.with_suffix(".zip")
            pdf_service.split_pdf(source, output, workdir)

        elif operation == "compress":
            output = output.with_suffix(".pdf")
            pdf_service.compress_pdf(source, output)

        elif operation == "rotate":
            output = output.with_suffix(".pdf")
            pdf_service.rotate_pdf(source, output, rotation)

        elif operation == "protect":
            output = output.with_suffix(".pdf")
            pdf_service.protect_pdf(source, output, password)

        elif operation == "unlock":
            output = output.with_suffix(".pdf")
            pdf_service.unlock_pdf(source, output, password)

        elif operation == "watermark":
            output = output.with_suffix(".pdf")
            pdf_service.watermark_pdf(source, output, watermark_text)

        elif operation == "extract-pages":
            output = output.with_suffix(".pdf")
            pdf_service.extract_or_remove_pages(
                source, output, pages, remove=False
            )

        elif operation == "remove-pages":
            output = output.with_suffix(".pdf")
            pdf_service.extract_or_remove_pages(
                source, output, pages, remove=True
            )

        elif operation in {"to-jpg", "to-png"}:
            image_format = "jpg" if operation == "to-jpg" else "png"
            output = output.with_suffix(".zip")
            pdf_service.render_pdf(
                source, output, workdir, image_format
            )

        elif operation == "jpg-to-pdf":
            output = output.with_suffix(".pdf")
            pdf_service.jpg_to_pdf(saved_files, output)

        elif operation == "pdf-to-pptx":
            output = output.with_suffix(".pptx")
            pdf_service.pdf_to_pptx(source, output)

        elif operation == "pptx-to-pdf":
            output = output.with_suffix(".pdf")
            pdf_service.pptx_to_pdf(source, output)

        elif operation == "pdf-to-word":
            output = output.with_suffix(".docx")
            pdf_service.pdf_to_word(source, output)

        elif operation == "word-to-pdf":
            output = output.with_suffix(".pdf")
            pdf_service.word_to_pdf(source, output)

        elif operation == "pdf-to-excel":
            output = output.with_suffix(".xlsx")
            pdf_service.pdf_to_excel(source, output)

        elif operation == "excel-to-pdf":
            output = output.with_suffix(".pdf")
            pdf_service.excel_to_pdf(source, output)

        elif operation == "organize":
            output = output.with_suffix(".pdf")
            pdf_service.organize_pdf(source, output, pages)

        elif operation == "sign":
            output = output.with_suffix(".pdf")
            pdf_service.sign_pdf(source, output, watermark_text)

        elif operation == "compare":
            if len(saved_files) != 2:
                raise ValueError("Select exactly two PDF files to compare.")
            output = output.with_suffix(".txt")
            pdf_service.compare_pdfs(saved_files[0], saved_files[1], output)

        elif operation == "repair":
            output = output.with_suffix(".pdf")
            pdf_service.repair_pdf(source, output)

        if not output.exists() or output.stat().st_size == 0:
            raise RuntimeError("Processing did not produce a valid output file.")

        media_types = {
            ".pdf": "application/pdf",
            ".pptx": (
                "application/vnd.openxmlformats-officedocument."
                "presentationml.presentation"
            ),
            ".docx": (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
            ".zip": "application/zip",
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".txt": "text/plain; charset=utf-8",
        }

        return FileResponse(
            path=output,
            filename=output.name,
            media_type=media_types.get(
                output.suffix,
                "application/octet-stream",
            ),
            headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
            background=BackgroundTask(
                shutil.rmtree,
                workdir,
                ignore_errors=True,
            ),
        )

    except ValueError as error:
        shutil.rmtree(workdir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        shutil.rmtree(workdir, ignore_errors=True)
        # Keep stack traces, local paths and converter diagnostics out of API responses.
        raise HTTPException(
            status_code=500,
            detail="Processing failed. Check the file format or try a smaller file. If the issue continues, review the server log.",
        )

    finally:
        for upload in files:
            await upload.close()