from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.pdf import router as pdf_router
from app.api.utility import router as utility_router
from app.api.av import router as av_router
from app.api.document import router as document_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SR CyberLab - All-in-One Online Tools Platform",
    debug=settings.DEBUG,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(pdf_router)
app.include_router(utility_router)
app.include_router(av_router)
app.include_router(document_router)


@app.get("/")
def home():
    return {
        "success": True,
        "message": "Welcome to SR ToolBox",
        "version": settings.APP_VERSION,
    }


@app.get("/api/health")
def health():
    return {"success": True, "message": "SR ToolBox Backend is running"}


@app.get("/api/v1/tools")
def get_tools():
    tools = [
        # PDF and Office
        ("merge", "Merge PDF", "PDF"), ("split", "Split PDF", "PDF"),
        ("compress", "Compress PDF", "PDF"), ("rotate", "Rotate PDF", "PDF"),
        ("protect", "Protect PDF", "PDF"), ("unlock", "Unlock PDF", "PDF"),
        ("watermark", "Add Watermark", "PDF"), ("extract-pages", "Extract Pages", "PDF"),
        ("remove-pages", "Remove Pages", "PDF"), ("to-jpg", "PDF to JPG", "PDF"),
        ("to-png", "PDF to PNG", "PDF"), ("jpg-to-pdf", "JPG to PDF", "PDF"),
        ("pdf-to-pptx", "PDF to PowerPoint", "PDF"), ("pptx-to-pdf", "PowerPoint to PDF", "PDF"),
        ("pdf-to-word", "PDF to Word", "PDF"), ("word-to-pdf", "Word to PDF", "PDF"),
        ("pdf-to-excel", "PDF to Excel", "PDF"), ("excel-to-pdf", "Excel to PDF", "PDF"),
        ("organize", "Organize PDF", "PDF"), ("sign", "Sign PDF", "PDF"),
        ("compare", "Compare PDF", "PDF"), ("repair", "Repair PDF", "PDF"),
        # Image
        ("image-compress", "Image Compressor", "Image"), ("image-resize", "Image Resizer", "Image"),
        ("image-crop", "Image Cropper", "Image"), ("image-convert", "Image Converter", "Image"),
        ("image-to-pdf", "Image to PDF", "Image"), ("image-rotate", "Rotate Image", "Image"),
        ("image-flip", "Flip Image", "Image"), ("image-blur", "Blur Image", "Image"),
        ("image-watermark", "Add Image Watermark", "Image"), ("image-metadata", "Image Metadata Viewer", "Image"),
        # Archive and QR
        ("archive-create", "Create ZIP", "Archive"), ("archive-extract", "Extract ZIP", "Archive"),
        ("archive-list", "View ZIP Contents", "Archive"), ("archive-tar", "Extract TAR", "Archive"),
        ("qr-generate", "QR Code Generator", "QR"), ("qr-scan", "QR Code Scanner", "QR"),
        ("barcode-generate", "Barcode Generator", "QR"),
        # Audio and video
        ("video-compress", "Video Compressor", "Video"), ("video-convert", "Video Converter", "Video"),
        ("video-trim", "Video Trimmer", "Video"), ("video-resize", "Video Resizer", "Video"),
        ("video-gif", "Video to GIF", "Video"), ("video-audio", "Video to MP3", "Video"),
        ("video-mute", "Mute Video", "Video"), ("video-merge", "Merge Videos", "Video"),
        ("video-rotate", "Rotate Video", "Video"), ("video-thumbnail", "Video Thumbnail Extractor", "Video"),
        ("audio-convert", "Audio Converter", "Audio"), ("audio-compress", "Audio Compressor", "Audio"),
        ("audio-cut", "Audio Cutter", "Audio"), ("audio-merge", "Audio Merger", "Audio"),
        ("audio-speed", "Change Audio Speed", "Audio"), ("audio-volume", "Audio Volume Changer", "Audio"),
        # Document
        ("word-viewer", "Word Viewer", "Document"), ("excel-viewer", "Excel Viewer", "Document"),
        ("ppt-viewer", "PowerPoint Viewer", "Document"), ("word-html", "Word to HTML", "Document"),
        ("html-word", "HTML to Word", "Document"), ("csv-excel", "CSV to Excel", "Document"),
        ("excel-csv", "Excel to CSV", "Document"), ("csv-viewer", "CSV Viewer", "Document"),
        ("markdown-pdf", "Markdown to PDF", "Document"), ("text-pdf", "Text to PDF", "Document"),
    ]
    return {
        "success": True,
        "tools": [
            {"id": tool_id, "name": name, "category": category, "status": "available"}
            for tool_id, name, category in tools
        ],
    }
