from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.pdf import router as pdf_router
from app.api.utility import router as utility_router
from app.api.av import router as av_router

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
    operations = [
        ("merge", "Merge PDF"), ("split", "Split PDF"),
        ("compress", "Compress PDF"), ("rotate", "Rotate PDF"),
        ("protect", "Protect PDF"), ("unlock", "Unlock PDF"),
        ("watermark", "Add Watermark"), ("extract-pages", "Extract Pages"),
        ("remove-pages", "Remove Pages"), ("to-jpg", "PDF to JPG"),
        ("to-png", "PDF to PNG"), ("jpg-to-pdf", "JPG to PDF"),
        ("pdf-to-pptx", "PDF to PowerPoint"), ("pptx-to-pdf", "PowerPoint to PDF"),
        ("pdf-to-word", "PDF to Word"), ("word-to-pdf", "Word to PDF"),
        ("pdf-to-excel", "PDF to Excel"), ("excel-to-pdf", "Excel to PDF"),
        ("organize", "Organize PDF"), ("sign", "Sign PDF"),
        ("compare", "Compare PDF"), ("repair", "Repair PDF"),
    ]
    return {
        "success": True,
        "tools": [
            {"id": operation, "name": name, "category": "PDF", "status": "available"}
            for operation, name in operations
        ],
    }
