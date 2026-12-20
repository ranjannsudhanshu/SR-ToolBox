
import { useMemo, useState } from "react";
import {
  Search, Menu, X, ShieldCheck, Sparkles, ArrowRight,
  FileText, Image, Video, Music, FileSpreadsheet, Code2,
  Shield, Archive, QrCode, Layers, Zap, Globe2, Star,
  ChevronRight, Download, Link2, CheckCircle2, AlertCircle,
  Upload, LoaderCircle, Trash2, ArrowUp, ArrowDown,
  Eye, RotateCcw, Files, Copy, Check
} from "lucide-react";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const MAX_FILE_SIZE = 50 * 1024 * 1024;
const MAX_AV_FILE_SIZE = 200 * 1024 * 1024;
const MAX_FILES = 20;

const browserTools = new Set([
  "Word Counter", "Character Counter", "Case Converter",
  "Remove Duplicate Lines", "Text Sorter", "Find & Replace",
  "Text Reverser", "Remove Extra Spaces", "Lorem Ipsum Generator",
  "Text Diff Checker", "Text Cleaner", "Line Break Remover",
  "JSON Formatter", "JSON Validator", "JSON Minifier",
  "Base64 Encoder", "Base64 Decoder", "URL Encoder", "URL Decoder",
  "HTML Entity Encoder", "HTML Formatter", "UUID Generator",
  "JWT Decoder", "SHA-256 Generator", "SHA-512 Generator",
  "Password Generator", "Password Strength Checker",
  "Secure Random Generator", "Hash Identifier", "XML Formatter", "QR Code Scanner",
  "CSS Formatter", "JavaScript Formatter", "Regex Tester", "QR Code Generator",
  "URL QR Generator", "Wi-Fi QR Generator", "Barcode Generator"
]);

const categories = [
  { name: "PDF Tools", icon: FileText, color: "blue", tools: [
    "Merge PDF", "Split PDF", "Compress PDF", "PDF to Word",
    "Word to PDF", "PDF to Excel", "Excel to PDF", "PDF to JPG",
    "JPG to PDF", "PDF to PNG", "Rotate PDF", "Unlock PDF",
    "Protect PDF", "Add Watermark", "Remove Pages", "Extract Pages",
    "Organize PDF", "Sign PDF", "Compare PDF", "Repair PDF",
    "PDF to PowerPoint", "PowerPoint to PDF"
  ]},
  { name: "Image Tools", icon: Image, color: "purple", tools: [
    "Image Compressor", "Image Resizer", "Image Cropper", "Image Converter",
    "JPG to PNG", "PNG to JPG", "WebP Converter", "Image to PDF",
    "Remove Image Background", "Blur Image", "Rotate Image", "Flip Image",
    "Add Image Watermark", "Image Color Picker", "Image Metadata Viewer"
  ]},
  { name: "Video Tools", icon: Video, color: "pink", tools: [
    "Video Downloader", "Direct Video URL Downloader", "Supported URL Checker",
    "Video Compressor", "Video Converter", "Video Trimmer", "Video Cropper",
    "Video Resizer", "Video to GIF", "GIF to Video", "Video to MP3",
    "Extract Video Audio", "Mute Video", "Merge Videos", "Rotate Video",
    "Video Thumbnail Extractor", "Video Metadata Viewer"
  ]},
  { name: "Audio Tools", icon: Music, color: "orange", tools: [
    "Audio Converter", "Audio Compressor", "Audio Cutter", "Audio Merger",
    "MP3 to WAV", "WAV to MP3", "Extract Audio", "Change Audio Speed",
    "Audio Volume Changer", "Audio Metadata Viewer"
  ]},
  { name: "Document & Office", icon: FileSpreadsheet, color: "green", tools: [
    "Word Viewer", "Excel Viewer", "PowerPoint Viewer", "Word to HTML",
    "HTML to Word", "CSV to Excel", "Excel to CSV", "CSV Viewer",
    "Markdown to PDF", "Text to PDF", "Document Word Counter", "Compare Documents"
  ]},
  { name: "Text Tools", icon: FileText, color: "cyan", tools: [
    "Word Counter", "Character Counter", "Case Converter",
    "Remove Duplicate Lines", "Text Sorter", "Find & Replace",
    "Text Reverser", "Remove Extra Spaces", "Lorem Ipsum Generator",
    "Text Diff Checker", "Text Cleaner", "Line Break Remover"
  ]},
  { name: "Developer Tools", icon: Code2, color: "indigo", tools: [
    "JSON Formatter", "JSON Validator", "JSON Minifier", "XML Formatter",
    "HTML Formatter", "CSS Formatter", "JavaScript Formatter",
    "Base64 Encoder", "Base64 Decoder", "URL Encoder", "URL Decoder",
    "HTML Entity Encoder", "Regex Tester", "UUID Generator", "JWT Decoder"
  ]},
  { name: "Security & Hash Tools", icon: Shield, color: "red", tools: [
    "MD5 Generator", "SHA-256 Generator", "SHA-512 Generator",
    "Password Generator", "Password Strength Checker", "Text Hash Checker",
    "File Checksum", "HMAC Generator", "Secure Random Generator", "Hash Identifier"
  ]},
  { name: "ZIP & Archive", icon: Archive, color: "amber", tools: [
    "Create ZIP", "Extract ZIP", "View ZIP Contents", "Compress Files",
    "Extract TAR", "Archive Converter"
  ]},
  { name: "QR & Barcode", icon: QrCode, color: "teal", tools: [
    "QR Code Generator", "QR Code Scanner", "URL QR Generator",
    "Wi-Fi QR Generator", "Barcode Generator"
  ]}
];

const descriptions = {
  "Merge PDF": "Combine multiple PDF documents into one file.",
  "Split PDF": "Split every page of a PDF into separate files.",
  "Compress PDF": "Optimize a PDF document to reduce its file size.",
  "PDF to Word": "Extract PDF text into an editable Word document.",
  "Word to PDF": "Convert DOCX documents into PDF format.",
  "PDF to Excel": "Extract PDF table data into Excel spreadsheets.",
  "Excel to PDF": "Convert Excel spreadsheets into PDF documents.",
  "PDF to JPG": "Convert PDF pages into JPG images.",
  "JPG to PDF": "Combine images into a single PDF document.",
  "PDF to PNG": "Convert PDF pages into PNG images.",
  "Rotate PDF": "Rotate all pages of a PDF document.",
  "Unlock PDF": "Remove PDF password protection using its password.",
  "Protect PDF": "Protect a PDF document with a password.",
  "Add Watermark": "Add custom watermark text to PDF pages.",
  "Remove Pages": "Remove selected pages from a PDF.",
  "Extract Pages": "Extract selected pages into a new PDF.",
  "PDF to PowerPoint": "Convert PDF pages into PowerPoint slides.",
  "PowerPoint to PDF": "Convert PPT and PPTX presentations into PDF.",
  "Video Downloader": "Validate authorized direct video file URLs.",
  "Direct Video URL Downloader": "Check direct video file URLs.",
  "Supported URL Checker": "Check whether a direct video URL is supported.",
  "Image Compressor": "Optimize images for faster sharing.",
  "Image Resizer": "Change image dimensions easily.",
  "JSON Formatter": "Format and beautify JSON data.",
  "Password Generator": "Generate strong random passwords.",
  "QR Code Generator": "Create QR codes from text or links.",
  "Word Counter": "Count words, characters and lines.",
  "Base64 Encoder": "Encode text into Base64 format.",
  "SHA-256 Generator": "Generate SHA-256 hashes from text."
};

const pdfOperations = {
  "Merge PDF": { operation: "merge", accept: ".pdf", multiple: true },
  "Split PDF": { operation: "split", accept: ".pdf" },
  "Compress PDF": { operation: "compress", accept: ".pdf" },
  "PDF to Word": { operation: "pdf-to-word", accept: ".pdf" },
  "PDF to Excel": { operation: "pdf-to-excel", accept: ".pdf" },
  "Excel to PDF": { operation: "excel-to-pdf", accept: ".xlsx,.xls" },
  "Organize PDF": { operation: "organize", accept: ".pdf", pages: true },
  "Sign PDF": { operation: "sign", accept: ".pdf", watermark: true },
  "Compare PDF": { operation: "compare", accept: ".pdf", multiple: true },
  "Repair PDF": { operation: "repair", accept: ".pdf" },
  "Word to PDF": { operation: "word-to-pdf", accept: ".docx" },
  "PDF to JPG": { operation: "to-jpg", accept: ".pdf" },
  "JPG to PDF": { operation: "jpg-to-pdf", accept: ".jpg,.jpeg,.png,.webp", multiple: true },
  "PDF to PNG": { operation: "to-png", accept: ".pdf" },
  "Rotate PDF": { operation: "rotate", accept: ".pdf", rotation: true },
  "Unlock PDF": { operation: "unlock", accept: ".pdf", password: true },
  "Protect PDF": { operation: "protect", accept: ".pdf", password: true },
  "Add Watermark": { operation: "watermark", accept: ".pdf", watermark: true },
  "Remove Pages": { operation: "remove-pages", accept: ".pdf", pages: true },
  "Extract Pages": { operation: "extract-pages", accept: ".pdf", pages: true },
  "PDF to PowerPoint": { operation: "pdf-to-pptx", accept: ".pdf" },
  "PowerPoint to PDF": { operation: "pptx-to-pdf", accept: ".pptx,.ppt" }
};


const archiveOperations = {
  "Create ZIP": { endpoint: "archive", operation: "create", accept: "*/*", multiple: true },
  "Compress Files": { endpoint: "archive", operation: "create", accept: "*/*", multiple: true },
  "Extract ZIP": { endpoint: "archive", operation: "extract", accept: ".zip" },
  "Extract TAR": { endpoint: "archive", operation: "extract-tar", accept: ".tar,.tar.gz,.tgz" },
  "View ZIP Contents": { endpoint: "archive", operation: "list", accept: ".zip" }
};

const imageOperations = {
  "Image Compressor": { endpoint: "image", operation: "compress", accept: "image/*", quality: true },
  "Image Resizer": { endpoint: "image", operation: "resize", accept: "image/*", dimensions: true },
  "Image Cropper": { endpoint: "image", operation: "crop", accept: "image/*", crop: true },
  "Image Converter": { endpoint: "image", operation: "convert", accept: "image/*", quality: true },
  "JPG to PNG": { endpoint: "image", operation: "convert", accept: ".jpg,.jpeg", quality: true },
  "PNG to JPG": { endpoint: "image", operation: "convert", accept: ".png", quality: true },
  "WebP Converter": { endpoint: "image", operation: "to-webp", accept: "image/*", quality: true },
  "Image to PDF": { endpoint: "image", operation: "to-pdf", accept: "image/*", multiple: true },
  "Blur Image": { endpoint: "image", operation: "blur", accept: "image/*" },
  "Rotate Image": { endpoint: "image", operation: "rotate", accept: "image/*", rotation: true },
  "Flip Image": { endpoint: "image", operation: "flip", accept: "image/*" },
  "Add Image Watermark": { endpoint: "image", operation: "watermark", accept: "image/*", watermark: true },
  "Image Color Picker": { endpoint: "image", operation: "color", accept: "image/*" },
  "Image Metadata Viewer": { endpoint: "image", operation: "metadata", accept: "image/*" }
};


const avOperations = {
  "Video Compressor": { endpoint: "av", operation: "video-compress", accept: "video/*" },
  "Video Converter": { endpoint: "av", operation: "video-convert", accept: "video/*" },
  "Video Trimmer": { endpoint: "av", operation: "video-trim", accept: "video/*", timeRange: true },
  "Video Resizer": { endpoint: "av", operation: "video-resize", accept: "video/*", dimensions: true },
  "Video to GIF": { endpoint: "av", operation: "video-to-gif", accept: "video/*", startTime: true },
  "GIF to Video": { endpoint: "av", operation: "gif-to-video", accept: ".gif" },
  "Video to MP3": { endpoint: "av", operation: "video-to-mp3", accept: "video/*" },
  "Extract Video Audio": { endpoint: "av", operation: "extract-video-audio", accept: "video/*" },
  "Mute Video": { endpoint: "av", operation: "mute-video", accept: "video/*" },
  "Merge Videos": { endpoint: "av", operation: "merge-videos", accept: "video/*", multiple: true },
  "Rotate Video": { endpoint: "av", operation: "rotate-video", accept: "video/*" },
  "Video Thumbnail Extractor": { endpoint: "av", operation: "video-thumbnail", accept: "video/*", startTime: true },
  "Audio Converter": { endpoint: "av", operation: "audio-convert", accept: "audio/*" },
  "Audio Compressor": { endpoint: "av", operation: "audio-compress", accept: "audio/*" },
  "Audio Cutter": { endpoint: "av", operation: "audio-cut", accept: "audio/*", timeRange: true },
  "Audio Merger": { endpoint: "av", operation: "audio-merge", accept: "audio/*", multiple: true },
  "MP3 to WAV": { endpoint: "av", operation: "mp3-to-wav", accept: ".mp3" },
  "WAV to MP3": { endpoint: "av", operation: "wav-to-mp3", accept: ".wav" },
  "Extract Audio": { endpoint: "av", operation: "audio-extract", accept: "audio/*,video/*" },
  "Change Audio Speed": { endpoint: "av", operation: "audio-speed", accept: "audio/*", speed: true },
  "Audio Volume Changer": { endpoint: "av", operation: "audio-volume", accept: "audio/*", volume: true }
};


const documentOperations = {
  "Word Viewer": { endpoint: "document", operation: "word-viewer", accept: ".docx" },
  "Excel Viewer": { endpoint: "document", operation: "excel-viewer", accept: ".xlsx" },
  "PowerPoint Viewer": { endpoint: "document", operation: "powerpoint-viewer", accept: ".pptx" },
  "Word to HTML": { endpoint: "document", operation: "word-to-html", accept: ".docx" },
  "HTML to Word": { endpoint: "document", operation: "html-to-word", accept: ".html,.htm" },
  "CSV to Excel": { endpoint: "document", operation: "csv-to-excel", accept: ".csv" },
  "Excel to CSV": { endpoint: "document", operation: "excel-to-csv", accept: ".xlsx" },
  "CSV Viewer": { endpoint: "document", operation: "csv-viewer", accept: ".csv" },
  "Markdown to PDF": { endpoint: "document", operation: "markdown-to-pdf", accept: ".md,.markdown" },
  "Text to PDF": { endpoint: "document", operation: "text-to-pdf", accept: ".txt" },
  "Document Word Counter": { endpoint: "document", operation: "document-word-counter", accept: ".docx,.pdf,.txt" },
  "Compare Documents": { endpoint: "document", operation: "compare-documents", accept: ".docx,.pdf,.txt", multiple: true }
};

const allTools = categories.flatMap(category =>
  category.tools.map((name, index) => ({
    id: `${category.name}-${index}`,
    name,
    category: category.name,
    description: descriptions[name] || `Use ${name.toLowerCase()} quickly with SR ToolBox.`,
    Icon: category.icon
  }))
);

const popularNames = [
  "Merge PDF", "Compress PDF", "PDF to PowerPoint",
  "PowerPoint to PDF", "Image Compressor", "JSON Formatter",
  "Password Generator", "Video Downloader"
];

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function getOutputExtension(operation, endpoint = "pdf") {
  if (endpoint === "archive") return operation === "list" ? "json" : "zip";
  if (["split", "to-jpg", "to-png"].includes(operation)) return "zip";
  if (endpoint === "document") {
    if (operation === "word-to-html") return "html";
    if (operation === "html-to-word") return "docx";
    if (operation === "csv-to-excel") return "xlsx";
    if (operation === "excel-to-csv") return "csv";
    if (operation.endsWith("to-pdf")) return "pdf";
    return "json";
  }
  if (endpoint === "av") {
    if (operation === "video-to-gif") return "gif";
    if (operation === "gif-to-video") return "mp4";
    if (operation === "video-thumbnail") return "jpg";
    if (operation === "mp3-to-wav") return "wav";
    if (operation.startsWith("audio-") || operation.includes("mp3") || operation === "wav-to-mp3") return "mp3";
    return "mp4";
  }
  if (endpoint === "image") {
    if (operation === "to-pdf") return "pdf";
    if (["metadata", "color"].includes(operation)) return "json";
    if (operation === "to-png") return "png";
    if (operation === "to-jpg") return "jpg";
    if (operation === "convert") return "png or jpg";
    return "webp";
  }
  if (operation === "pdf-to-pptx") return "pptx";
  if (operation === "pdf-to-word") return "docx";
  if (operation === "pdf-to-excel") return "xlsx";
  if (operation === "compare") return "txt";
  return "pdf";
}

export default function App() {
  const [activeCategory, setActiveCategory] = useState("All Tools");
  const [search, setSearch] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [selectedTool, setSelectedTool] = useState(null);

  const [files, setFiles] = useState([]);
  const [pages, setPages] = useState("");
  const [password, setPassword] = useState("");
  const [watermarkText, setWatermarkText] = useState("");
  const [rotation, setRotation] = useState("90");
  const [imageWidth, setImageWidth] = useState("1200");
  const [imageHeight, setImageHeight] = useState("");
  const [imageQuality, setImageQuality] = useState("82");
  const [cropX, setCropX] = useState("0");
  const [cropY, setCropY] = useState("0");
  const [cropWidth, setCropWidth] = useState("");
  const [cropHeight, setCropHeight] = useState("");
  const [qrImageUrl, setQrImageUrl] = useState("");
  const [startTime, setStartTime] = useState("00:00:00");
  const [endTime, setEndTime] = useState("00:00:10");
  const [audioSpeed, setAudioSpeed] = useState("1");
  const [audioVolume, setAudioVolume] = useState("1");

  const [reviewStep, setReviewStep] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [processStatus, setProcessStatus] = useState("");
  const [processError, setProcessError] = useState("");

  const [videoUrl, setVideoUrl] = useState("");
  const [downloadStatus, setDownloadStatus] = useState("");
  const [downloadError, setDownloadError] = useState("");
  const [browserInput, setBrowserInput] = useState("");
  const [browserOutput, setBrowserOutput] = useState("");
  const [browserError, setBrowserError] = useState("");
  const [browserRunning, setBrowserRunning] = useState(false);

  const filteredTools = useMemo(() => {
    const query = search.trim().toLowerCase();

    return allTools.filter(tool => {
      const matchesCategory =
        activeCategory === "All Tools" || tool.category === activeCategory;

      const matchesSearch =
        !query ||
        tool.name.toLowerCase().includes(query) ||
        tool.category.toLowerCase().includes(query) ||
        tool.description.toLowerCase().includes(query);

      return matchesCategory && matchesSearch;
    });
  }, [activeCategory, search]);

  const popularTools = allTools.filter(tool => popularNames.includes(tool.name));

  const selectedPdfConfig = selectedTool
    ? (pdfOperations[selectedTool.name] || imageOperations[selectedTool.name] || archiveOperations[selectedTool.name] || avOperations[selectedTool.name] || documentOperations[selectedTool.name])
    : null;

  const isDownloader =
    selectedTool?.name === "Video Downloader" ||
    selectedTool?.name === "Direct Video URL Downloader" ||
    selectedTool?.name === "Supported URL Checker";

  const totalFileSize = files.reduce((sum, file) => sum + file.size, 0);

  function resetToolState() {
    setFiles([]);
    setPages("");
    setPassword("");
    setWatermarkText("");
    setRotation("90");
    setImageWidth("1200");
    setImageHeight("");
    setImageQuality("82");
    setCropX("0");
    setCropY("0");
    setCropWidth("");
    setCropHeight("");
    setStartTime("00:00:00");
    setEndTime("00:00:10");
    setAudioSpeed("1");
    setAudioVolume("1");
    if (qrImageUrl) URL.revokeObjectURL(qrImageUrl);
    setQrImageUrl("");
    setReviewStep(false);
    setProcessStatus("");
    setProcessError("");
    setVideoUrl("");
    setDownloadStatus("");
    setDownloadError("");
    setBrowserInput("");
    setBrowserOutput("");
    setBrowserError("");
  }

  function closeTool() {
    if (processing) return;
    setSelectedTool(null);
    resetToolState();
  }

  function openTool(tool) {
    if (processing) return;
    resetToolState();
    setSelectedTool(tool);
  }

  function selectCategory(name) {
    if (processing) return;
    setActiveCategory(name);
    setSearch("");
    setMobileMenu(false);
    closeTool();
  }

  function handleFileChange(event) {
    const selected = Array.from(event.target.files || []);
    event.target.value = "";

    if (!selected.length) return;

    setFiles(previous => {
      const combined = [...previous];

      selected.forEach(file => {
        const duplicate = combined.some(item =>
          item.name === file.name &&
          item.size === file.size &&
          item.lastModified === file.lastModified
        );

        if (!duplicate) combined.push(file);
      });

      if (combined.length > MAX_FILES) {
        setProcessError(`Maximum ${MAX_FILES} files are allowed.`);
        return combined.slice(0, MAX_FILES);
      }

      const maxSize = selectedPdfConfig?.endpoint === "av" ? MAX_AV_FILE_SIZE : MAX_FILE_SIZE;
      const oversized = combined.find(file => file.size > maxSize);

      if (oversized) {
        setProcessError(`${oversized.name} is larger than ${Math.round(maxSize / (1024 * 1024))} MB.`);
      } else {
        setProcessError("");
      }

      return combined;
    });

    setReviewStep(false);
    setProcessStatus("");
  }

  function removeSelectedFile(index) {
    setFiles(previous => previous.filter((_, i) => i !== index));
    setProcessError("");
    setProcessStatus("");
    setReviewStep(false);
  }

  function moveSelectedFile(index, direction) {
    setFiles(previous => {
      const updated = [...previous];
      const target = index + direction;

      if (target < 0 || target >= updated.length) return previous;

      [updated[index], updated[target]] = [
        updated[target],
        updated[index]
      ];

      return updated;
    });

    setReviewStep(false);
  }

  function validatePdfTask() {
    if (!selectedPdfConfig) return "This PDF operation is not configured.";

    if (files.length === 0) {
      return "Please select at least one file.";
    }

    if (!selectedPdfConfig.multiple && files.length > 1) {
      return "This operation currently supports one file at a time.";
    }

    if (files.length > MAX_FILES) {
      return `Maximum ${MAX_FILES} files are allowed.`;
    }
    if (selectedPdfConfig.endpoint === "av" && files.length > 10) return "Audio/video tools support up to 10 files per task.";

    const maxSize = selectedPdfConfig.endpoint === "av" ? MAX_AV_FILE_SIZE : MAX_FILE_SIZE;
    if (files.some(file => file.size > maxSize)) {
      return `Each file must be ${Math.round(maxSize / (1024 * 1024))} MB or smaller.`;
    }

    if (files.some(file => file.size === 0)) {
      return "One or more selected files are empty.";
    }

    if (selectedPdfConfig.operation === "merge" && files.length < 2) {
      return "Add at least two PDF files to merge.";
    }
    if (selectedPdfConfig.operation === "compare" && files.length !== 2) {
      return "Select exactly two PDF files to compare.";
    }

    if (selectedPdfConfig.dimensions && !imageWidth && !imageHeight) return "Enter a target width or height.";
    if (selectedPdfConfig.endpoint === "av" && selectedPdfConfig.dimensions && (!imageWidth || !imageHeight)) return "Enter both video width and height.";
    if (selectedPdfConfig.timeRange && (!startTime.trim() || !endTime.trim())) return "Enter start and end times.";
    if (selectedPdfConfig.operation === "audio-merge" && files.length < 2) return "Select at least two audio files.";
    if (selectedPdfConfig.operation === "compare-documents" && files.length !== 2) return "Select exactly two documents to compare.";
    if (selectedPdfConfig.crop && (!cropWidth || !cropHeight)) return "Enter crop width and height.";
    if (selectedPdfConfig.password && !password.trim()) {
      return "Please enter the PDF password.";
    }

    if (
      selectedPdfConfig.operation === "protect" &&
      password.length < 6
    ) {
      return "Password must contain at least 6 characters.";
    }

    if (selectedPdfConfig.pages && !pages.trim()) {
      return "Enter page numbers, for example 1,3-5.";
    }

    if (selectedPdfConfig.watermark && !watermarkText.trim()) {
      return "Please enter watermark text.";
    }

    return "";
  }

  function openReview() {
    const error = validatePdfTask();

    if (error) {
      setProcessError(error);
      return;
    }

    setProcessError("");
    setProcessStatus("");
    setReviewStep(true);
  }

  async function processPdf() {
    const error = validatePdfTask();

    if (error) {
      setProcessError(error);
      setReviewStep(false);
      return;
    }

    setProcessError("");
    setProcessStatus("");
    setProcessing(true);

    const formData = new FormData();

    files.forEach(file => formData.append("files", file));

    if (selectedPdfConfig.pages) {
      formData.append("pages", pages.trim());
    }

    if (selectedPdfConfig.password) {
      formData.append("password", password);
    }

    if (selectedPdfConfig.watermark) {
      formData.append("watermark_text", watermarkText.trim());
    }

    if (selectedPdfConfig.rotation) {
      formData.append("rotation", rotation);
    }
    if (selectedPdfConfig.dimensions) {
      formData.append("width", imageWidth);
      if (imageHeight) formData.append("height", imageHeight);
    }
    if (selectedPdfConfig.quality) formData.append("quality", imageQuality);
    if (selectedPdfConfig.timeRange) {
      formData.append("start", startTime);
      formData.append("end", endTime);
    }
    if (selectedPdfConfig.startTime) formData.append("start", startTime);
    if (selectedPdfConfig.speed) formData.append("speed", audioSpeed);
    if (selectedPdfConfig.volume) formData.append("volume", audioVolume);
    if (selectedPdfConfig.crop) {
      formData.append("crop_x", cropX);
      formData.append("crop_y", cropY);
      formData.append("crop_width", cropWidth);
      formData.append("crop_height", cropHeight);
    }

    setProcessStatus("Uploading files and processing your task. Please wait...");

    try {
      const response = await fetch(
        `${API_BASE}/api/v1/${selectedPdfConfig.endpoint || "pdf"}/${selectedPdfConfig.operation}`,
        {
          method: "POST",
          body: formData
        }
      );

      if (!response.ok) {
        let message = `Server error (${response.status}).`;

        try {
          const errorData = await response.json();
          message = errorData.detail || message;
        } catch {
          // Use default error.
        }

        throw new Error(message);
      }

      if (selectedPdfConfig.operation === "list" || ["metadata", "color", "word-viewer", "excel-viewer", "powerpoint-viewer", "csv-viewer", "document-word-counter", "compare-documents"].includes(selectedPdfConfig.operation)) {
        const data = await response.json();
        if (selectedPdfConfig.operation === "list") {
          setBrowserOutput(data.files.map((name, index) => `${index + 1}. ${name}`).join("\n") || "This ZIP archive is empty.");
          setProcessStatus(`Archive contains ${data.count} files.`);
        } else {
          setBrowserOutput(JSON.stringify(data, null, 2));
          setProcessStatus("Image information is ready.");
        }
        setReviewStep(false);
        return;
      }

      const blob = await response.blob();

      if (!blob.size) {
        throw new Error("The server returned an empty file.");
      }

      const disposition =
        response.headers.get("content-disposition") || "";

      const filenameMatch = disposition.match(/filename="?([^";]+)"?/i);

      const filename = filenameMatch
        ? filenameMatch[1]
        : `sr-toolbox-${selectedPdfConfig.operation}.${getOutputExtension(selectedPdfConfig.operation, selectedPdfConfig.endpoint || "pdf")}`;

      const downloadUrl = URL.createObjectURL(blob);
      const anchor = document.createElement("a");

      anchor.href = downloadUrl;
      anchor.download = filename;

      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();

      window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);

      setProcessStatus("Success! Your output file has been downloaded.");
      setReviewStep(false);
    } catch (error) {
      setProcessError(
        error.message === "Failed to fetch"
          ? "Cannot connect to the backend. Check that FastAPI is running at port 8000."
          : error.message
      );
      setProcessStatus("");
    } finally {
      setProcessing(false);
    }
  }


  async function runBrowserTool() {
    const name = selectedTool?.name;
    const value = browserInput;
    setBrowserError("");
    setBrowserOutput("");
    setBrowserRunning(true);
    if (qrImageUrl) URL.revokeObjectURL(qrImageUrl);
    setQrImageUrl("");
    try {
      let result = "";
      const bytes = new TextEncoder().encode(value);
      const toBase64 = text => btoa(Array.from(new TextEncoder().encode(text), b => String.fromCharCode(b)).join(""));
      const fromBase64 = text => new TextDecoder().decode(Uint8Array.from(atob(text.trim()), c => c.charCodeAt(0)));
      const digest = async algorithm => {
        const hash = await crypto.subtle.digest(algorithm, bytes);
        return Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
      };
      switch (name) {
        case "Word Counter":
          result = `Words: ${(value.trim().match(/\S+/g) || []).length}\nCharacters: ${value.length}\nCharacters (without spaces): ${value.replace(/\s/g, "").length}\nLines: ${value ? value.split(/\r?\n/).length : 0}`; break;
        case "Character Counter":
          result = `Characters: ${value.length}\nCharacters (without spaces): ${value.replace(/\s/g, "").length}\nWords: ${(value.trim().match(/\S+/g) || []).length}`; break;
        case "Case Converter": result = value.toUpperCase() === value ? value.toLowerCase() : value.toUpperCase(); break;
        case "Remove Duplicate Lines": result = [...new Set(value.split(/\r?\n/))].join("\n"); break;
        case "Text Sorter": result = value.split(/\r?\n/).sort((a,b) => a.localeCompare(b)).join("\n"); break;
        case "Find & Replace": {
          const sections = value.split("\n---\n");
          if (sections.length < 2) throw new Error("Use this format: find text, then replacement text, then a line containing ---, then the text to edit.");
          const [find, replacement, ...sourceParts] = sections;
          if (!find) throw new Error("Enter the text to find before the --- separator.");
          result = sourceParts.join("\n---\n").replaceAll(find, replacement); break;
        }
        case "Text Reverser": result = [...value].reverse().join(""); break;
        case "Remove Extra Spaces": result = value.split(/\r?\n/).map(line => line.trim().replace(/\s+/g, " ")).join("\n"); break;
        case "Lorem Ipsum Generator": result = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit. ").repeat(20).trim(); break;
        case "Text Diff Checker": {
          const [a, ...b] = value.split("\n---\n");
          if (!b.length) throw new Error("Separate the two texts with a line containing ---");
          const left = a.split(/\r?\n/), right = b.join("\n---\n").split(/\r?\n/);
          result = left.map((line,i) => line === right[i] ? `  ${line}` : `- ${line}\n+ ${right[i] || ""}`).join("\n"); break;
        }
        case "Text Cleaner": result = value.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").replace(/\t/g, " ").trim(); break;
        case "Line Break Remover": result = value.replace(/\s*\r?\n\s*/g, " ").replace(/\s+/g, " ").trim(); break;
        case "JSON Formatter": result = JSON.stringify(JSON.parse(value), null, 2); break;
        case "JSON Validator": JSON.parse(value); result = "Valid JSON ✓"; break;
        case "JSON Minifier": result = JSON.stringify(JSON.parse(value)); break;
        case "Base64 Encoder": result = toBase64(value); break;
        case "Base64 Decoder": result = fromBase64(value); break;
        case "URL Encoder": result = encodeURIComponent(value); break;
        case "URL Decoder": result = decodeURIComponent(value); break;
        case "HTML Entity Encoder": result = value.replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); break;
        case "HTML Formatter": result = value.replace(/>\s*</g, ">\n<").trim(); break;
        case "UUID Generator": result = crypto.randomUUID(); break;
        case "JWT Decoder": {
          const parts = value.trim().split(".");
          if (parts.length !== 3) throw new Error("Enter a valid three-part JWT.");
          const payload = parts[1].replace(/-/g,"+").replace(/_/g,"/");
          result = JSON.stringify(JSON.parse(fromBase64(payload + "=".repeat((4-payload.length%4)%4))), null, 2); break;
        }
        case "SHA-256 Generator": result = await digest("SHA-256"); break;
        case "SHA-512 Generator": result = await digest("SHA-512"); break;
        case "Password Generator": {
          const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*_-+";
          const random = crypto.getRandomValues(new Uint8Array(24));
          result = Array.from(random, n => alphabet[n % alphabet.length]).join(""); break;
        }
        case "Password Strength Checker": {
          const score = [value.length >= 12, /[a-z]/.test(value), /[A-Z]/.test(value), /\d/.test(value), /[^A-Za-z0-9]/.test(value)].filter(Boolean).length;
          result = `Strength: ${["Very weak","Weak","Fair","Good","Strong","Excellent"][score]}\nLength: ${value.length}\nUse 12+ characters with upper/lowercase, numbers and symbols.`; break;
        }
        case "Secure Random Generator": result = Array.from(crypto.getRandomValues(new Uint8Array(32)), b => b.toString(16).padStart(2,"0")).join(""); break;
        case "Hash Identifier": result = /^[a-f0-9]{32}$/i.test(value.trim()) ? "Possible MD5 (128-bit)" : /^[a-f0-9]{40}$/i.test(value.trim()) ? "Possible SHA-1 (160-bit)" : /^[a-f0-9]{64}$/i.test(value.trim()) ? "Possible SHA-256 (256-bit)" : /^[a-f0-9]{128}$/i.test(value.trim()) ? "Possible SHA-512 (512-bit)" : "Unknown or unsupported hash format"; break;
        case "XML Formatter": {
          const doc = new DOMParser().parseFromString(value, "application/xml");
          if (doc.querySelector("parsererror")) throw new Error("Invalid XML. Check your tags and attributes.");
          result = new XMLSerializer().serializeToString(doc).replace(/></g, ">\\n<"); break;
        }
        case "CSS Formatter": result = value.replace(/\\s*\\{\\s*/g, " {\\n  ").replace(/;\\s*/g, ";\\n  ").replace(/\\s*}\\s*/g, "\\n}\\n").trim(); break;
        case "JavaScript Formatter": result = value.replace(/;\\s*/g, ";\\n").replace(/\\{\\s*/g, "{\\n  ").replace(/\\s*}\\s*/g, "\\n}\\n").trim(); break;
        case "Regex Tester": {
          const split = value.split("\\n---\\n");
          if (split.length < 2) throw new Error("Enter regex pattern, then a line containing ---, then test text.");
          const regex = new RegExp(split[0], "g");
          const matches = [...split.slice(1).join("\\n").matchAll(regex)].map(m => m[0]);
          result = matches.length ? `Found ${matches.length} match(es):\\n${matches.join("\\n")} ` : "No matches found."; break;
        }
        case "QR Code Generator": case "URL QR Generator": case "Wi-Fi QR Generator": case "Barcode Generator": {
          let qrText = value;
          if (name === "Wi-Fi QR Generator" && !value.startsWith("WIFI:")) throw new Error("Enter Wi-Fi QR data as WIFI:T:WPA;S:network-name;P:password;;");
          if (name === "URL QR Generator") {
            try { const url = new URL(value); if (!["http:", "https:"].includes(url.protocol)) throw new Error(); }
            catch { throw new Error("Enter a valid HTTP or HTTPS URL."); }
          }
          if (!qrText.trim()) throw new Error("Enter text to encode first.");
          const data = new FormData(); data.append("text", qrText);
          const endpoint = name === "Barcode Generator" ? "barcode" : "generate";
          const controller = new AbortController();
          const timeoutId = window.setTimeout(() => controller.abort(), 30000);
          let response;
          try {
            response = await fetch(`${API_BASE}/api/v1/qr/${endpoint}`, { method: "POST", body: data, signal: controller.signal });
          } catch (requestError) {
            if (requestError.name === "AbortError") throw new Error("Generation timed out after 30 seconds. Check that the SR ToolBox backend is running.");
            throw new Error(`Cannot reach SR ToolBox backend at ${API_BASE}. Start the backend and try again.`);
          } finally {
            window.clearTimeout(timeoutId);
          }
          if (!response.ok) throw new Error((await response.json()).detail || "QR generation failed.");
          const blob = await response.blob();
          if (qrImageUrl) URL.revokeObjectURL(qrImageUrl);
          setQrImageUrl(URL.createObjectURL(blob));
          result = name === "Barcode Generator" ? "Barcode generated. Use the image preview to download it." : "QR code generated. Use the image preview to download it."; break;
        }
        default: throw new Error("This browser tool is not available.");
      }
      setBrowserOutput(result);
    } catch (error) {
      setBrowserError(error.message || "Unable to process this input.");
    } finally {
      setBrowserRunning(false);
    }
  }


  async function scanQrImage(file) {
    setBrowserError("");
    setBrowserOutput("");
    if (!file) return;
    if (!("BarcodeDetector" in window)) {
      setBrowserError("QR scanning is not supported by this browser. Try the latest Chrome or Edge.");
      return;
    }
    try {
      const bitmap = await createImageBitmap(file);
      const detector = new BarcodeDetector({ formats: ["qr_code"] });
      const codes = await detector.detect(bitmap);
      bitmap.close();
      setBrowserOutput(codes.length ? codes.map((code, index) => `${index + 1}. ${code.rawValue}`).join("\\n") : "No QR code was found in this image.");
    } catch {
      setBrowserError("Could not scan this image. Try a clear JPG or PNG image.");
    }
  }

  function startDownload() {
    setDownloadError("");
    setDownloadStatus("");

    const value = videoUrl.trim();

    if (!value) {
      setDownloadError("Please enter a video URL first.");
      return;
    }

    let parsed;

    try {
      parsed = new URL(value);
    } catch {
      setDownloadError("Please enter a valid URL.");
      return;
    }

    if (!["http:", "https:"].includes(parsed.protocol)) {
      setDownloadError("Only HTTP and HTTPS links are supported.");
      return;
    }

    const extensions = [".mp4", ".webm", ".mov", ".m4v"];

    if (!extensions.some(extension =>
      parsed.pathname.toLowerCase().endsWith(extension)
    )) {
      setDownloadError(
        "Enter a direct video URL ending in MP4, WebM, MOV or M4V."
      );
      return;
    }

    setDownloadStatus(
      "URL format is valid. Actual video downloading is not yet connected."
    );
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-logo"><Layers size={25} /></div>
          <div>
            <h2>SR ToolBox</h2>
            <span>by SR CyberLab</span>
          </div>
          <button className="mobile-close" onClick={() => setMobileMenu(false)}>
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="side-nav">
          <button
            className={activeCategory === "All Tools" ? "nav-item active" : "nav-item"}
            onClick={() => selectCategory("All Tools")}
          >
            <Globe2 size={18} />
            <span>All Tools</span>
            <small>{allTools.length}</small>
          </button>

          <div className="sidebar-label category-label">CATEGORIES</div>

          {categories.map(category => {
            const Icon = category.icon;

            return (
              <button
                key={category.name}
                className={activeCategory === category.name ? "nav-item active" : "nav-item"}
                onClick={() => selectCategory(category.name)}
              >
                <Icon size={18} />
                <span>{category.name}</span>
                <small>{category.tools.length}</small>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-note">
            <ShieldCheck size={21} />
            <strong>Your files, your privacy.</strong>
            <p>Built with privacy and security in mind.</p>
          </div>
          <div className="sidebar-footer">© 2026 SR CyberLab</div>
        </div>
      </aside>

      {mobileMenu && (
        <button
          className="sidebar-overlay"
          aria-label="Close navigation"
          onClick={() => setMobileMenu(false)}
        />
      )}

      <main className="main-area">
        <header className="topbar">
          <button className="menu-toggle" onClick={() => setMobileMenu(true)}>
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            <span>Workspace</span>
            <ChevronRight size={15} />
            <strong>{activeCategory}</strong>
          </div>

          <div className="topbar-right">
            <span className="status-dot" />
            <span>Tools workspace</span>
          </div>
        </header>

        <div className="page-content">
          <section className="hero">
            <div className="hero-content">
              <div className="hero-tag">
                <Sparkles size={14} /> YOUR EVERYDAY DIGITAL TOOLKIT
              </div>

              <h1>
                Everything you need.<br />
                <span>One simple workspace.</span>
              </h1>

              <p>
                Powerful tools for your documents, images, files and
                development workflow — all in one place.
              </p>

              <div className="hero-search">
                <Search size={21} />
                <input
                  type="text"
                  placeholder={`Search ${allTools.length} tools...`}
                  value={search}
                  onChange={event => {
                    setSearch(event.target.value);
                    setActiveCategory("All Tools");
                  }}
                />

                {search && (
                  <button onClick={() => setSearch("")} aria-label="Clear search">
                    <X size={18} />
                  </button>
                )}

                <span className="search-shortcut">SEARCH</span>
              </div>

              <div className="hero-meta">
                <span><Zap size={15} /> Easy to use</span>
                <span><ShieldCheck size={15} /> Privacy focused</span>
                <span><Globe2 size={15} /> Online workspace</span>
              </div>
            </div>

            <div className="hero-visual">
              <div className="visual-orbit orbit-one" />
              <div className="visual-orbit orbit-two" />
              <div className="visual-center"><Layers size={47} /></div>
              <div className="floating-icon float-one"><FileText size={23} /></div>
              <div className="floating-icon float-two"><Image size={23} /></div>
              <div className="floating-icon float-three"><Code2 size={23} /></div>
              <div className="floating-icon float-four"><ShieldCheck size={23} /></div>
            </div>
          </section>

          <section className="stats-row">
            <div className="stat-item">
              <strong>{allTools.length}</strong>
              <span>Tools in catalog</span>
            </div>
            <div className="stat-item">
              <strong>{categories.length}</strong>
              <span>Tool categories</span>
            </div>
            <div className="stat-item">
              <strong>One</strong>
              <span>Unified workspace</span>
            </div>
            <div className="stat-item">
              <strong><ShieldCheck size={20} /></strong>
              <span>Privacy focused</span>
            </div>
          </section>

          {activeCategory === "All Tools" && !search && (
            <section className="popular-section">
              <div className="section-heading">
                <div>
                  <div className="eyebrow">QUICK ACCESS</div>
                  <h2><Star size={20} /> Popular tools</h2>
                  <p>Frequently used tools, all in one place.</p>
                </div>
              </div>

              <div className="popular-grid">
                {popularTools.map(tool => {
                  const Icon = tool.Icon;

                  return (
                    <button
                      className="popular-card"
                      key={tool.id}
                      onClick={() => openTool(tool)}
                    >
                      <span className="popular-icon"><Icon size={21} /></span>
                      <span className="popular-name">{tool.name}</span>
                      <ArrowRight size={17} className="popular-arrow" />
                    </button>
                  );
                })}
              </div>
            </section>
          )}

          <section className="tools-section">
            <div className="section-heading tools-heading">
              <div>
                <div className="eyebrow">EXPLORE WORKSPACE</div>
                <h2>{search ? "Search results" : activeCategory}</h2>
                <p>{filteredTools.length} tools available in this view.</p>
              </div>
              <span className="result-count">{filteredTools.length} TOOLS</span>
            </div>

            {filteredTools.length > 0 ? (
              <div className="tools-grid">
                {filteredTools.map(tool => {
                  const Icon = tool.Icon;
                  const isWorking = Boolean(pdfOperations[tool.name] || imageOperations[tool.name] || archiveOperations[tool.name] || avOperations[tool.name] || documentOperations[tool.name] || browserTools.has(tool.name));

                  return (
                    <article className="tool-card" key={tool.id}>
                      <div className="tool-card-top">
                        <div className={`tool-icon ${categories.find(c => c.name === tool.category)?.color}`}>
                          <Icon size={22} />
                        </div>
                        <span className={isWorking ? "tool-status working" : "coming-soon"}>
                          {pdfOperations[tool.name] ? "SERVER TOOL" : imageOperations[tool.name] || archiveOperations[tool.name] || avOperations[tool.name] || documentOperations[tool.name] ? "SERVER TOOL" : browserTools.has(tool.name) ? "BROWSER / API" : "IN ROADMAP"}
                        </span>
                      </div>

                      <h3>{tool.name}</h3>
                      <p>{tool.description}</p>

                      <div className="tool-card-bottom">
                        <span>{tool.category}</span>
                        <button
                          onClick={() => openTool(tool)}
                          aria-label={`Open ${tool.name}`}
                        >
                          <ArrowRight size={18} />
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            ) : (
              <div className="empty-state">
                <Search size={35} />
                <h3>No tools found</h3>
                <p>Try another search term or choose a different category.</p>
                <button onClick={() => {
                  setSearch("");
                  setActiveCategory("All Tools");
                }}>
                  Show all tools
                </button>
              </div>
            )}
          </section>

          <section className="bottom-banner">
            <div className="banner-icon"><ShieldCheck size={25} /></div>
            <div>
              <h3>Built for a simpler digital workflow.</h3>
              <p>SR ToolBox brings useful everyday utilities into one organized workspace.</p>
            </div>
            <span>SR CYBERLAB</span>
          </section>

          <footer className="main-footer">
            <span>© 2026 SR ToolBox · SR CyberLab</span>
            <span>Tools for your everyday workflow.</span>
          </footer>
        </div>
      </main>

      {selectedTool && (
        <div className="modal-backdrop" onClick={closeTool}>
          <div className="tool-modal" onClick={event => event.stopPropagation()}>
            <button
              className="modal-close"
              onClick={closeTool}
              disabled={processing}
            >
              <X size={20} />
            </button>

            <div className="modal-icon">
              {selectedPdfConfig
                ? <selectedTool.Icon size={27} />
                : isDownloader
                  ? <Download size={27} />
                  : <selectedTool.Icon size={27} />}
            </div>

            <div className="eyebrow">SR TOOLBOX TOOL</div>
            <h2>{selectedTool.name}</h2>
            <p>{selectedTool.description}</p>

            {selectedPdfConfig ? (
              <div className="pdf-tool-panel">

                {!reviewStep ? (
                  <>
                    <div className="file-picker-area">
                      <label className="upload-label" htmlFor="pdf-files">
                        <Upload size={18} />
                        {files.length > 0 ? "Add More Files" : "Select Files"}
                      </label>

                      <input
                        id="pdf-files"
                        type="file"
                        accept={selectedPdfConfig.accept}
                        multiple={Boolean(selectedPdfConfig.multiple)}
                        onChange={handleFileChange}
                        disabled={processing}
                      />

                      <div className="file-hint">
                        {selectedPdfConfig.multiple
                          ? "Add files repeatedly from different folders."
                          : "This operation currently accepts one file."}
                        <br />
                        Maximum {selectedPdfConfig.endpoint === "av" ? "200 MB" : "50 MB"} per file · Maximum 20 files.
                      </div>
                    </div>

                    {files.length > 0 && (
                      <div className="selected-files">
                        <div className="file-list-heading">
                          <strong>
                            <Files size={16} /> {files.length} file(s) selected
                          </strong>
                          <span>{formatSize(totalFileSize)} total</span>
                        </div>

                        {files.map((file, index) => (
                          <div
                            className="selected-file"
                            key={`${file.name}-${file.size}-${file.lastModified}`}
                          >
                            <FileText size={17} />

                            <div className="selected-file-info">
                              <span title={file.name}>{file.name}</span>
                              <small>{formatSize(file.size)}</small>
                            </div>

                            {selectedPdfConfig.multiple && (
                              <div className="file-actions">
                                <button
                                  type="button"
                                  title="Move up"
                                  disabled={index === 0}
                                  onClick={() => moveSelectedFile(index, -1)}
                                >
                                  <ArrowUp size={15} />
                                </button>
                                <button
                                  type="button"
                                  title="Move down"
                                  disabled={index === files.length - 1}
                                  onClick={() => moveSelectedFile(index, 1)}
                                >
                                  <ArrowDown size={15} />
                                </button>
                              </div>
                            )}

                            <button
                              type="button"
                              className="remove-file"
                              title="Remove file"
                              onClick={() => removeSelectedFile(index)}
                            >
                              <Trash2 size={15} />
                            </button>
                          </div>
                        ))}
                      </div>
                    )}

                    {selectedPdfConfig.pages && (
                      <div className="pdf-field">
                        <label htmlFor="page-numbers">Page numbers</label>
                        <input
                          id="page-numbers"
                          type="text"
                          placeholder="Example: 1,3-5"
                          value={pages}
                          onChange={event => setPages(event.target.value)}
                        />
                        <small>Use commas and ranges. Example: 1,3-5</small>
                      </div>
                    )}

                    {selectedPdfConfig.password && (
                      <div className="pdf-field">
                        <label htmlFor="pdf-password">
                          {selectedPdfConfig.operation === "protect"
                            ? "Set password (minimum 6 characters)"
                            : "Enter existing PDF password"}
                        </label>
                        <input
                          id="pdf-password"
                          type="password"
                          placeholder="Enter password"
                          value={password}
                          onChange={event => setPassword(event.target.value)}
                        />
                      </div>
                    )}

                    {selectedPdfConfig.watermark && (
                      <div className="pdf-field">
                        <label htmlFor="watermark-text">Watermark text</label>
                        <input
                          id="watermark-text"
                          type="text"
                          maxLength={100}
                          placeholder="Example: SR CyberLab"
                          value={watermarkText}
                          onChange={event => setWatermarkText(event.target.value)}
                        />
                      </div>
                    )}

                    {selectedPdfConfig.timeRange && (
                      <div className="option-grid">
                        <label>Start time<input type="text" placeholder="00:00:05" value={startTime} onChange={e => setStartTime(e.target.value)} /></label>
                        <label>End time<input type="text" placeholder="00:00:15" value={endTime} onChange={e => setEndTime(e.target.value)} /></label>
                      </div>
                    )}
                    {selectedPdfConfig.startTime && !selectedPdfConfig.timeRange && (
                      <div className="pdf-field"><label>Capture time</label><input type="text" value={startTime} onChange={e => setStartTime(e.target.value)} placeholder="00:00:01" /></div>
                    )}
                    {selectedPdfConfig.speed && (
                      <label className="tool-option">Audio speed: {audioSpeed}x<input type="range" min="0.5" max="2" step="0.1" value={audioSpeed} onChange={e => setAudioSpeed(e.target.value)} /></label>
                    )}
                    {selectedPdfConfig.volume && (
                      <label className="tool-option">Volume: {audioVolume}x<input type="range" min="0.1" max="3" step="0.1" value={audioVolume} onChange={e => setAudioVolume(e.target.value)} /></label>
                    )}
                    {selectedPdfConfig.dimensions && (
                      <div className="option-grid">
                        <label>Width (px)<input type="number" min="1" max="12000" value={imageWidth} onChange={e => setImageWidth(e.target.value)} /></label>
                        <label>Height (px, optional)<input type="number" min="1" max="12000" value={imageHeight} onChange={e => setImageHeight(e.target.value)} /></label>
                      </div>
                    )}
                    {selectedPdfConfig.quality && (
                      <label className="tool-option">Output quality: {imageQuality}%<input type="range" min="1" max="95" value={imageQuality} onChange={e => setImageQuality(e.target.value)} /></label>
                    )}
                    {selectedPdfConfig.crop && (
                      <div className="option-grid">
                        <label>Left X<input type="number" min="0" value={cropX} onChange={e => setCropX(e.target.value)} /></label>
                        <label>Top Y<input type="number" min="0" value={cropY} onChange={e => setCropY(e.target.value)} /></label>
                        <label>Crop width<input type="number" min="1" value={cropWidth} onChange={e => setCropWidth(e.target.value)} /></label>
                        <label>Crop height<input type="number" min="1" value={cropHeight} onChange={e => setCropHeight(e.target.value)} /></label>
                      </div>
                    )}
                    {selectedPdfConfig.rotation && (
                      <div className="pdf-field">
                        <label htmlFor="rotation-angle">Rotation angle</label>
                        <select
                          id="rotation-angle"
                          value={rotation}
                          onChange={event => setRotation(event.target.value)}
                        >
                          <option value="90">90 degrees clockwise</option>
                          <option value="180">180 degrees</option>
                          <option value="270">270 degrees clockwise</option>
                        </select>
                      </div>
                    )}

                    <button
                      className="download-button"
                      onClick={openReview}
                      disabled={processing || files.length === 0}
                    >
                      <Eye size={18} /> Review Before Processing
                    </button>
                  </>
                ) : (
                  <>
                    <div className="review-panel">
                      <div className="review-heading">
                        <CheckCircle2 size={22} />
                        <strong>Review your task</strong>
                      </div>

                      <p>Check all details before confirming.</p>

                      <div className="review-row">
                        <span>Selected tool</span>
                        <strong>{selectedTool.name}</strong>
                      </div>

                      <div className="review-row">
                        <span>Total files</span>
                        <strong>{files.length}</strong>
                      </div>

                      <div className="review-row">
                        <span>Total file size</span>
                        <strong>{formatSize(totalFileSize)}</strong>
                      </div>

                      <div className="review-row">
                        <span>Expected output</span>
                        <strong>
                          {getOutputExtension(selectedPdfConfig.operation, selectedPdfConfig.endpoint || "pdf").toUpperCase()}
                        </strong>
                      </div>

                      {selectedPdfConfig.pages && (
                        <div className="review-row">
                          <span>Page selection</span>
                          <strong>{pages}</strong>
                        </div>
                      )}

                      {selectedPdfConfig.rotation && (
                        <div className="review-row">
                          <span>Rotation</span>
                          <strong>{rotation}°</strong>
                        </div>
                      )}

                      {selectedPdfConfig.watermark && (
                        <div className="review-row">
                          <span>Watermark</span>
                          <strong>{watermarkText}</strong>
                        </div>
                      )}

                      <div className="review-file-list">
                        <strong>Files to process</strong>

                        {files.map((file, index) => (
                          <div key={`${file.name}-${file.size}-${index}`}>
                            {index + 1}. {file.name} — {formatSize(file.size)}
                          </div>
                        ))}
                      </div>

                      <div className="review-warning">
                        <AlertCircle size={17} />
                        Check your selected files and settings. Processing will
                        begin only after you confirm.
                      </div>
                    </div>

                    <button
                      className="download-button"
                      onClick={processPdf}
                      disabled={processing}
                    >
                      {processing
                        ? <><LoaderCircle className="spin" size={18} /> Processing...</>
                        : <><Zap size={18} /> I Confirm — Start Processing</>}
                    </button>

                    <button
                      className="modal-done"
                      onClick={() => setReviewStep(false)}
                      disabled={processing}
                    >
                      <RotateCcw size={15} /> Go Back and Edit
                    </button>
                  </>
                )}

                {processing && (
                  <div className="processing-panel">
                    <LoaderCircle className="spin" size={21} />
                    <div>
                      <strong>Processing your files...</strong>
                      <p>Please keep this window open until the download begins.</p>
                    </div>
                  </div>
                )}

                {processError && (
                  <div className="download-message error">
                    <AlertCircle size={17} /> {processError}
                  </div>
                )}

                {processStatus && (
                  <div className={`download-message ${processError ? "error" : "success"}`}>
                    <CheckCircle2 size={17} /> {processStatus}
                  </div>
                )}
                {browserOutput && (
                  <div className="browser-output"><strong>{selectedPdfConfig?.endpoint === "archive" ? "Archive contents" : "Tool result"}</strong><pre>{browserOutput}</pre></div>
                )}

                <div className="download-notice">
                  <ShieldCheck size={18} />
                  Files are processed by your local SR ToolBox backend.
                  Temporary server files are cleaned after processing.
                </div>
              </div>
            ) : isDownloader ? (
              <div className="downloader-panel">
                <label htmlFor="video-url">Paste a direct video URL</label>

                <div className="video-url-input">
                  <Link2 size={19} />
                  <input
                    id="video-url"
                    type="url"
                    placeholder="https://example.com/video.mp4"
                    value={videoUrl}
                    onChange={event => {
                      setVideoUrl(event.target.value);
                      setDownloadError("");
                      setDownloadStatus("");
                    }}
                  />
                </div>

                <div className="supported-formats">
                  Supported direct file extensions: MP4, WebM, MOV, M4V
                </div>

                <button className="download-button" onClick={startDownload}>
                  <Download size={17} /> Validate video URL
                </button>

                {downloadError && (
                  <div className="download-message error">
                    <AlertCircle size={17} /> {downloadError}
                  </div>
                )}

                {downloadStatus && (
                  <div className="download-message success">
                    <CheckCircle2 size={17} /> {downloadStatus}
                  </div>
                )}

                <div className="download-notice">
                  <ShieldCheck size={18} />
                  Only download content you own or have permission to download.
                  Protected platform content and DRM bypass are not supported.
                </div>
              </div>
            ) : selectedTool.name === "QR Code Scanner" ? (
              <div className="browser-tool-panel">
                <label htmlFor="qr-scan-file">Select an image containing a QR code</label>
                <input id="qr-scan-file" type="file" accept="image/png,image/jpeg,image/webp" onChange={event => scanQrImage(event.target.files?.[0])} />
                {browserError && <div className="download-message error"><AlertCircle size={17} /> {browserError}</div>}
                {browserOutput && <div className="browser-output"><pre>{browserOutput}</pre></div>}
                <div className="download-notice"><ShieldCheck size={18} /> QR scanning is performed in your browser. The selected image is not uploaded.</div>
              </div>
            ) : browserTools.has(selectedTool.name) ? (
              <div className="browser-tool-panel">
                <label htmlFor="browser-tool-input">Input</label>
                <textarea id="browser-tool-input" rows={7} value={browserInput} onChange={event => setBrowserInput(event.target.value)} placeholder="Paste or type your text here..." />
                <button className="download-button" onClick={runBrowserTool} disabled={browserRunning}>{browserRunning ? <><LoaderCircle size={17} className="spin" /> Generating...</> : <><Zap size={17} /> Run {selectedTool.name}</>}</button>
                {browserRunning && <div className="download-notice">Your {selectedTool.name === "Barcode Generator" ? "barcode" : "result"} is being generated. Please wait...</div>}
                {browserError && <div className="download-message error"><AlertCircle size={17} /> {browserError}</div>}
                {qrImageUrl && <div className="qr-preview"><img src={qrImageUrl} alt={selectedTool.name === "Barcode Generator" ? "Generated barcode" : "Generated QR code"} /><a href={qrImageUrl} download={selectedTool.name === "Barcode Generator" ? "sr-toolbox-barcode.png" : "sr-toolbox-qr.png"}>Download {selectedTool.name === "Barcode Generator" ? "barcode" : "QR code"}</a></div>}
                {browserOutput && <div className="browser-output"><div className="review-heading"><Check size={18} /><strong>Result</strong><button type="button" onClick={() => navigator.clipboard.writeText(browserOutput)}><Copy size={15} /> Copy</button></div><pre>{browserOutput}</pre></div>}
                <div className="download-notice"><ShieldCheck size={18} /> Runs locally in your browser unless this tool needs the SR ToolBox QR API.</div>
              </div>
            ) : (
              <div className="modal-status">
                This tool is not implemented yet. It is listed in the roadmap and is not marked as working.
              </div>
            )}

            <button
              className="modal-done"
              onClick={closeTool}
              disabled={processing}
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
