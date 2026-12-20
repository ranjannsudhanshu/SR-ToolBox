# SR ToolBox

**SR ToolBox** is an all-in-one digital utility workspace by **SR CyberLab**.

## Technology

- Frontend: React 19, Vite 8, Lucide icons.
- Backend: FastAPI, Pillow, PyMuPDF, python-docx, python-pptx, pypdf, openpyxl, QR generation and bundled FFmpeg.
- Temporary uploads are processed on the server and cleaned after the response. Browser text tools and QR scanning run locally.

## Working tools

### PDF and Office
Merge, split, compress, rotate, protect, unlock, watermark, extract/remove pages, organize pages, add a visible text signature, compare text content of two PDFs, attempt PDF repair, PDF to JPG/PNG/Word/Excel/PowerPoint, JPG/images to PDF, Word/Excel/PowerPoint to PDF.

Notes:
- PDF to PowerPoint currently places each PDF page as a slide image; it does not create editable slide text.
- PDF to Excel extracts detectable tables; when no table is detected it writes page text into a worksheet.
- Sign PDF adds visible signature text. It is not a certificate-backed digital signature.
- Compare PDF reports extracted text differences, not pixel-perfect visual differences.
- OCR for scanned PDFs requires Tesseract installed separately.

### Image
Compress, resize, crop by pixel coordinates, convert JPG/PNG/WebP, rotate, flip, blur, add text watermark, image metadata, average-color sampling, and convert multiple images to PDF.

Background removal is not currently implemented.

### Audio and video
FFmpeg-backed video compression/conversion/trimming/resizing, GIF conversion, video-to-MP3, audio extraction, mute, merge, rotate, thumbnail extraction, audio conversion/compression/cutting/merging, speed and volume adjustment.

The backend uses the `imageio-ffmpeg` package to provide FFmpeg. Processing limits and timeouts apply; very large or unusual media may fail.

### ZIP and QR
Create ZIP, compress selected files, extract ZIP and TAR safely, list ZIP contents, generate QR codes and Code 128 barcodes, and scan QR images in supported browsers.

### Document and Office
View DOCX/XLSX/PPTX text and worksheet data, convert Word to HTML and HTML to Word (text-focused), CSV to Excel and Excel to CSV, view CSV, create simple PDFs from text/Markdown, count document words, and compare extracted text from two documents.

### Text, developer and security utilities
Text counters and cleaners, case conversion, duplicate-line removal, sorting, text diff, JSON format/validation/minification, XML/CSS/JavaScript formatting helpers, Base64 and URL encoding/decoding, HTML entity encoding, regex tester, UUID, JWT payload viewer, SHA-256/SHA-512, password generation and strength check, secure random generation and hash-format identification.

Some catalog entries remain roadmap items. In particular, AI background removal, advanced video crop/metadata, audio metadata, archive format conversion and direct video-platform downloading are not implemented. They are not labelled as working until implemented and tested.

## Run locally on Windows

### Backend

```cmd
cd /d D:\coding\SR-ToolBox\server
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

Backend health: http://127.0.0.1:8000/api/health

API documentation: http://127.0.0.1:8000/docs when `DEBUG=true`.

### Frontend

Open another terminal:

```cmd
cd /d D:\coding\SR-ToolBox\client
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Configuration

Set values in `server/.env`; do not commit the real `.env`.

- `FRONTEND_URL`: primary frontend origin.
- `EXTRA_CORS_ORIGINS`: comma-separated additional origins.
- `SOFFICE_PATH`: optional LibreOffice executable path.
- `DEBUG`: defaults to false.

LibreOffice is required for Word, Excel and PowerPoint to PDF conversions. Tesseract is optional for OCR.

## Limits and safety

- PDF and image endpoints: up to 50 MB per file.
- Audio/video endpoints: up to 200 MB per file, maximum 10 inputs.
- ZIP extraction checks for unsafe paths and applies file-count and expanded-size limits.
- QR scanning uses the browser's BarcodeDetector API when supported.
- Do not upload files you do not have permission to process.
