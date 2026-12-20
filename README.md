# SR ToolBox

**SR ToolBox** is an all-in-one utility workspace by **SR CyberLab**.

## Project structure

- `client/` — React + Vite frontend.
- `server/` — FastAPI backend for document processing.

## Current working tools

### PDF / Office (server-side)
Merge, split, compress, rotate, protect, unlock, watermark, extract pages, remove pages, PDF to JPG, PDF to PNG, JPG/images to PDF, PDF to PowerPoint, PowerPoint to PDF, PDF to Word, and Word to PDF.

### Browser-based utilities
Text counter and cleaner tools, case conversion, duplicate-line removal, sorting, text diff, JSON formatter/validator/minifier, Base64 and URL encoding/decoding, HTML entity encoding, UUID generation, JWT payload viewer, SHA-256/SHA-512, password generation and strength checking, secure random generation, and hash-format identification.

Browser-based tools run locally in the user's browser. Their input is not uploaded to the backend. The remaining catalog entries are roadmap items and are not presented as working tools.

## Requirements

- Python 3.11+ recommended.
- Node.js 20.19+ or 22.12+ recommended.
- LibreOffice required for DOCX/PPTX to PDF conversion.
- Optional Tesseract OCR installation improves scanned-PDF to Word conversion.

## Run locally (Windows)

### Backend

```cmd
cd /d D:\coding\SR-ToolBox\server
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

Backend health: http://127.0.0.1:8000/api/health

API docs are available at http://127.0.0.1:8000/docs when `DEBUG=true`.

### Frontend

Open a second terminal:

```cmd
cd /d D:\coding\SR-ToolBox\client
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Configuration

Set environment variables in `server/.env`. Do not commit the real `.env` file. Use `.env.example` as a template.

- `FRONTEND_URL`: primary frontend origin.
- `EXTRA_CORS_ORIGINS`: optional comma-separated additional frontend origins.
- `SOFFICE_PATH`: optional full path to LibreOffice when it is not available on PATH.
- `DEBUG`: defaults to false.

## Upload and privacy notes

- PDF endpoint accepts up to 20 files per request and 50 MB per file.
- Files are written to a temporary work directory and removed after the response is sent.
- Browser-based tools do not upload their text to the backend.
- Only upload files you are authorized to process. Avoid using public/shared computers for sensitive documents.
