
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.pdf import router as pdf_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="SR CyberLab - All-in-One Online Tools Platform",
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pdf_router)


@app.get("/")
def home():
    return {
        "success": True,
        "message": "Welcome to SR ToolBox",
        "version": settings.APP_VERSION,
    }


@app.get("/api/health")
def health():
    return {
        "success": True,
        "message": "SR ToolBox Backend is running",
    }


@app.get("/api/v1/tools")
def get_tools():
    return {
        "success": True,
        "tools": [
            {"id": "pdf-merge", "name": "Merge PDF", "category": "PDF"},
            {"id": "pdf-split", "name": "Split PDF", "category": "PDF"},
            {"id": "pdf-compress", "name": "Compress PDF", "category": "PDF"},
            {"id": "pdf-to-pptx", "name": "PDF to PowerPoint", "category": "PDF"},
            {"id": "pptx-to-pdf", "name": "PowerPoint to PDF", "category": "PDF"},
        ],
    }
