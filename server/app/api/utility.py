import io
import json
import shutil
import tempfile
import tarfile
import zipfile
from pathlib import Path, PurePosixPath
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.background import BackgroundTask
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter

router = APIRouter(tags=["Image, Archive and QR Tools"])
MAX_FILE = 50 * 1024 * 1024
MAX_FILES = 20
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
CHUNK = 1024 * 1024


async def save_upload(upload: UploadFile, folder: Path, allowed: set[str]) -> Path:
    name = (upload.filename or "upload").replace("\\", "/").split("/")[-1]
    ext = Path(name).suffix.lower()
    if ext not in allowed:
        raise ValueError(f"Unsupported file type. Allowed: {', '.join(sorted(allowed))}")
    target = folder / f"{uuid4().hex}{ext}"
    size = 0
    with target.open("wb") as stream:
        while chunk := await upload.read(CHUNK):
            size += len(chunk)
            if size > MAX_FILE:
                raise ValueError("Each file must be 50 MB or smaller.")
            stream.write(chunk)
    if not size:
        raise ValueError("Uploaded file is empty.")
    return target


def output_response(path: Path, filename: str, media_type: str):
    return FileResponse(
        path, filename=filename, media_type=media_type,
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.post("/api/v1/image/{operation}")
async def process_image(
    operation: str,
    files: list[UploadFile] = File(...),
    width: int = Form(0),
    height: int = Form(0),
    quality: int = Form(82),
    rotation: int = Form(90),
    watermark_text: str = Form(""),
    crop_x: int = Form(0),
    crop_y: int = Form(0),
    crop_width: int = Form(0),
    crop_height: int = Form(0),
):
    supported = {"compress", "resize", "crop", "convert", "to-webp", "rotate", "flip", "blur", "watermark", "to-pdf", "metadata", "color"}
    if operation not in supported:
        raise HTTPException(404, "Unknown image operation.")
    if not files or len(files) > MAX_FILES:
        raise HTTPException(400, f"Upload between 1 and {MAX_FILES} image files.")
    if operation != "to-pdf" and len(files) != 1:
        raise HTTPException(400, "Select one image for this operation.")
    if not 1 <= quality <= 95:
        raise HTTPException(400, "Quality must be between 1 and 95.")
    if width < 0 or height < 0 or width > 12000 or height > 12000:
        raise HTTPException(400, "Image dimensions must be between 1 and 12000 pixels.")
    work = Path(tempfile.mkdtemp(prefix="sr_image_"))
    try:
        paths = [await save_upload(f, work, IMAGE_EXTS) for f in files]
        if operation == "to-pdf":
            pages = []
            total_pixels = 0
            for path in paths:
                with Image.open(path) as im:
                    if im.width * im.height > 25_000_000:
                        raise ValueError("An image exceeds the 25-megapixel processing limit.")
                    total_pixels += im.width * im.height
                    if total_pixels > 80_000_000:
                        raise ValueError("Combined images exceed the 80-megapixel batch limit.")
                    pages.append(ImageOps.exif_transpose(im).convert("RGB"))
            output = work / "images.pdf"
            if not pages:
                raise ValueError("No valid images were uploaded.")
            pages[0].save(output, "PDF", save_all=True, append_images=pages[1:])
            return FileResponse(output, filename="images.pdf", media_type="application/pdf",
                background=BackgroundTask(shutil.rmtree, work, ignore_errors=True), headers={"Cache-Control":"no-store"})
        source = paths[0]
        with Image.open(source) as original:
            if original.width * original.height > 25_000_000:
                raise ValueError("Image exceeds the 25-megapixel processing limit.")
            image = ImageOps.exif_transpose(original)
            if operation == "metadata":
                data = {"filename": files[0].filename, "format": image.format, "width": image.width,
                        "height": image.height, "mode": image.mode, "has_transparency": "A" in image.getbands()}
                return JSONResponse(data, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
            if operation == "color":
                rgb = image.convert("RGB")
                colors = rgb.resize((1, 1)).getpixel((0, 0))
                return JSONResponse({"average_rgb": list(colors), "average_hex": "#{:02X}{:02X}{:02X}".format(*colors)}, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
            if operation == "resize":
                if not width and not height:
                    raise ValueError("Enter a target width or height.")
                ratio = image.width / image.height
                w = width or max(1, round(height * ratio))
                h = height or max(1, round(width / ratio))
                image.thumbnail((w, h), Image.Resampling.LANCZOS)
            elif operation == "crop":
                if crop_width <= 0 or crop_height <= 0:
                    raise ValueError("Enter crop width and crop height.")
                x2, y2 = crop_x + crop_width, crop_y + crop_height
                if crop_x < 0 or crop_y < 0 or x2 > image.width or y2 > image.height:
                    raise ValueError(f"Crop rectangle must fit within the image ({image.width}x{image.height}).")
                image = image.crop((crop_x, crop_y, x2, y2))
            elif operation == "rotate":
                if rotation not in {90, 180, 270}:
                    raise ValueError("Rotation must be 90, 180 or 270 degrees.")
                image = image.rotate(-rotation, expand=True)
            elif operation == "flip":
                image = ImageOps.mirror(image)
            elif operation == "blur":
                image = image.filter(ImageFilter.GaussianBlur(radius=5))
            elif operation == "watermark":
                if not watermark_text.strip():
                    raise ValueError("Enter watermark text.")
                image = image.convert("RGBA")
                layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(layer)
                font = ImageFont.load_default()
                draw.text((max(10, image.width // 30), max(10, image.height - 35)),
                          watermark_text[:120], fill=(255, 255, 255, 190), stroke_width=1, stroke_fill=(0,0,0,160), font=font)
                image = Image.alpha_composite(image, layer)
            output = work / "result"
            fmt = "JPEG" if operation == "compress" else "WEBP"
            if operation == "convert":
                fmt = "PNG" if source.suffix.lower() in {".jpg", ".jpeg", ".webp"} else "JPEG"
            if operation == "to-webp":
                fmt = "WEBP"
            if operation == "compress":
                fmt = "JPEG" if image.mode not in {"RGBA", "LA"} else "WEBP"
            if fmt == "JPEG" and image.mode not in {"RGB", "L"}:
                image = image.convert("RGB")
            ext = {"JPEG":"jpg", "PNG":"png", "WEBP":"webp"}[fmt]
            output = output.with_suffix("." + ext)
            image.save(output, format=fmt, quality=quality, optimize=True)
        return FileResponse(output, filename=f"sr-toolbox-{operation}.{ext}", media_type="image/" + ("jpeg" if ext == "jpg" else ext), background=BackgroundTask(shutil.rmtree, work, ignore_errors=True), headers={"Cache-Control":"no-store"})
    except ValueError as e:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, str(e))
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, "Could not process this image. Check that the file is a valid supported image.")
    finally:
        for f in files:
            await f.close()


@router.post("/api/v1/archive/{operation}")
async def process_archive(operation: str, files: list[UploadFile] = File(...)):
    if operation not in {"create", "extract", "list", "extract-tar"}:
        raise HTTPException(404, "Unknown archive operation.")
    if not files or len(files) > MAX_FILES:
        raise HTTPException(400, f"Upload between 1 and {MAX_FILES} files.")
    work = Path(tempfile.mkdtemp(prefix="sr_archive_"))
    try:
        if operation == "create":
            saved = [await save_upload(f, work, {Path(f.filename or "").suffix.lower() or ".bin"}) for f in files]
            output = work / "archive.zip"
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
                for f, path in zip(files, saved):
                    safe = Path((f.filename or "file").replace("\\", "/").split("/")[-1]).name
                    z.write(path, safe)
            return FileResponse(output, filename="sr-toolbox-archive.zip", media_type="application/zip",
                                background=BackgroundTask(shutil.rmtree, work, ignore_errors=True), headers={"Cache-Control":"no-store"})
        if len(files) != 1:
            raise HTTPException(400, "Select one archive file.")
        if operation == "extract-tar":
            archive_path = await save_upload(files[0], work, {".tar", ".gz", ".tgz"})
            outdir = work / "extracted"
            outdir.mkdir()
            try:
                with tarfile.open(archive_path, "r:*") as tar:
                    members = tar.getmembers()
                    if len(members) > 5000 or sum(m.size for m in members if m.isfile()) > 250 * 1024 * 1024:
                        raise ValueError("Archive exceeds safe extraction limits.")
                    safe_members = []
                    for member in members:
                        p = PurePosixPath(member.name.replace("\\\\", "/"))
                        if p.is_absolute() or ".." in p.parts or not (member.isfile() or member.isdir()):
                            continue
                        safe_members.append((member, p))
                    for member, p in safe_members:
                        if member.isdir():
                            continue
                        dest = outdir.joinpath(*p.parts)
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        source = tar.extractfile(member)
                        if source:
                            with source, dest.open("wb") as target:
                                shutil.copyfileobj(source, target)
                output = work / "extracted-tar-files.zip"
                with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
                    for path in outdir.rglob("*"):
                        if path.is_file():
                            z.write(path, path.relative_to(outdir).as_posix())
                return FileResponse(output, filename="sr-toolbox-tar-extracted.zip", media_type="application/zip",
                    background=BackgroundTask(shutil.rmtree, work, ignore_errors=True), headers={"Cache-Control":"no-store"})
            except (tarfile.TarError, OSError):
                raise ValueError("This file is not a valid TAR archive.")
        archive_path = await save_upload(files[0], work, {".zip"})
        try:
            with zipfile.ZipFile(archive_path) as z:
                infos = z.infolist()
                if len(infos) > 5000 or sum(i.file_size for i in infos) > 250 * 1024 * 1024:
                    raise ValueError("Archive exceeds safe extraction limits.")
                names = []
                for info in infos:
                    p = PurePosixPath(info.filename.replace("\\", "/"))
                    if p.is_absolute() or ".." in p.parts:
                        raise ValueError("Archive contains an unsafe path and cannot be extracted.")
                    if info.is_dir():
                        continue
                    names.append(info.filename)
                if operation == "list":
                    return JSONResponse({"count": len(names), "files": names[:1000]}, background=BackgroundTask(shutil.rmtree, work, ignore_errors=True))
                outdir = work / "extracted"
                outdir.mkdir()
                for info in infos:
                    p = PurePosixPath(info.filename.replace("\\", "/"))
                    if p.is_absolute() or ".." in p.parts or info.is_dir():
                        continue
                    dest = outdir.joinpath(*p.parts)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(info) as src, dest.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                output = work / "extracted-files.zip"
                with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
                    for path in outdir.rglob("*"):
                        if path.is_file():
                            z.write(path, path.relative_to(outdir).as_posix())
                return FileResponse(output, filename="sr-toolbox-extracted.zip", media_type="application/zip",
                                    background=BackgroundTask(shutil.rmtree, work, ignore_errors=True), headers={"Cache-Control":"no-store"})
        except zipfile.BadZipFile:
            raise ValueError("This file is not a valid ZIP archive.")
    except ValueError as e:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, str(e))
    finally:
        for f in files:
            await f.close()


@router.post("/api/v1/qr/generate")
async def generate_qr(text: str = Form(...), box_size: int = Form(10), border: int = Form(4)):
    if not text.strip() or len(text) > 2000:
        raise HTTPException(400, "Enter text or a URL up to 2000 characters.")
    try:
        import qrcode
        qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M,
                           box_size=max(4, min(box_size, 16)), border=max(2, min(border, 8)))
        qr.add_data(text.strip())
        qr.make(fit=True)
        image = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        stream.seek(0)
        return StreamingResponse(stream, media_type="image/png", headers={"Content-Disposition": 'attachment; filename="sr-toolbox-qr.png"', "Cache-Control":"no-store"})
    except ImportError:
        raise HTTPException(503, "QR generation dependency is not installed on the server.")



@router.post("/api/v1/qr/barcode")
async def generate_barcode(text: str = Form(...)):
    value = text.strip()
    if not value or len(value) > 120:
        raise HTTPException(400, "Enter barcode text up to 120 characters.")
    try:
        import barcode
        from barcode.writer import ImageWriter
        kind = barcode.get("code128", value, writer=ImageWriter())
        stream = io.BytesIO()
        kind.write(stream, options={"module_width": 0.3, "module_height": 18, "quiet_zone": 4, "font_size": 10})
        stream.seek(0)
        return StreamingResponse(stream, media_type="image/png",
            headers={"Content-Disposition": 'attachment; filename="sr-toolbox-barcode.png"', "Cache-Control":"no-store"})
    except ImportError:
        raise HTTPException(503, "Barcode generation dependency is not installed on the server.")
    except Exception:
        raise HTTPException(400, "Could not generate a barcode. Check the input and try again.")
