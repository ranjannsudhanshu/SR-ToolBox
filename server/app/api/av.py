import shutil
import subprocess
import tempfile
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

router = APIRouter(tags=["Audio and Video Tools"])
MAX_SIZE = 200 * 1024 * 1024
CHUNK = 1024 * 1024
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".gif"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def ffmpeg_path():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:
        raise RuntimeError("FFmpeg support is not installed. Install the server requirements.") from exc


async def store_file(upload: UploadFile, work: Path, allowed: set[str]) -> Path:
    name = (upload.filename or "upload").replace("\\", "/").split("/")[-1]
    ext = Path(name).suffix.lower()
    if ext not in allowed:
        raise ValueError(f"Unsupported media format. Allowed: {', '.join(sorted(allowed))}")
    path = work / f"{uuid4().hex}{ext}"
    size = 0
    with path.open("wb") as stream:
        while chunk := await upload.read(CHUNK):
            size += len(chunk)
            if size > MAX_SIZE:
                raise ValueError("Each audio/video file must be 200 MB or smaller.")
            stream.write(chunk)
    if size == 0:
        raise ValueError("Uploaded file is empty.")
    return path


def execute(args: list[str], timeout: int = 600):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode:
        detail = (result.stderr or result.stdout or "FFmpeg processing failed.")[-1200:]
        raise ValueError(detail)
    

@router.post("/api/v1/av/{operation}")
async def process_av(
    operation: str,
    files: list[UploadFile] = File(...),
    start: str = Form(""),
    end: str = Form(""),
    width: int = Form(0),
    height: int = Form(0),
    speed: float = Form(1.0),
    volume: float = Form(1.0),
):
    video_ops = {"video-compress", "video-convert", "video-trim", "video-resize", "video-to-mp3",
                 "extract-video-audio", "mute-video", "merge-videos", "rotate-video",
                 "video-thumbnail", "video-to-gif", "gif-to-video"}
    audio_ops = {"audio-convert", "audio-compress", "audio-cut", "audio-merge",
                 "mp3-to-wav", "wav-to-mp3", "audio-extract", "audio-speed", "audio-volume"}
    if operation not in video_ops | audio_ops:
        raise HTTPException(404, "Unknown audio/video operation.")
    if not files or len(files) > 10:
        raise HTTPException(400, "Upload between 1 and 10 files.")
    multi = operation in {"merge-videos", "audio-merge"}
    if not multi and len(files) != 1:
        raise HTTPException(400, "Select exactly one file for this operation.")
    if multi and len(files) < 2:
        raise HTTPException(400, "Select at least two files to merge.")
    if operation in video_ops:
        allowed = VIDEO_EXTS
    elif operation == "audio-extract":
        allowed = VIDEO_EXTS | AUDIO_EXTS
    else:
        allowed = AUDIO_EXTS
    if operation == "gif-to-video":
        allowed = {".gif"}
    if operation == "mp3-to-wav":
        allowed = {".mp3"}
    if operation == "wav-to-mp3":
        allowed = {".wav"}
    if operation in {"video-trim", "audio-cut"} and (not start.strip() or not end.strip()):
        raise HTTPException(400, "Enter start and end times, e.g. 00:00:05 and 00:00:15.")
    if operation in {"video-resize"} and (width < 16 or height < 16 or width > 4096 or height > 4096):
        raise HTTPException(400, "Enter width and height between 16 and 4096 pixels.")
    if operation == "audio-speed" and not 0.5 <= speed <= 2.0:
        raise HTTPException(400, "Audio speed must be between 0.5x and 2x.")
    if operation == "audio-volume" and not 0.1 <= volume <= 3.0:
        raise HTTPException(400, "Volume must be between 0.1x and 3x.")
    work = Path(tempfile.mkdtemp(prefix="sr_av_"))
    try:
        inputs = [await store_file(f, work, allowed) for f in files]
        exe = ffmpeg_path()
        output = work / "result"
        args = [exe, "-hide_banner", "-loglevel", "error", "-y"]
        if operation in {"video-thumbnail", "video-to-gif"}:
            args += ["-ss", start or "00:00:01"]
        for path in inputs:
            args += ["-i", str(path)]
        if operation == "video-compress":
            output = output.with_suffix(".mp4"); args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-c:a", "aac"]
        elif operation == "video-convert":
            output = output.with_suffix(".mp4"); args += ["-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac"]
        elif operation == "video-trim":
            output = output.with_suffix(".mp4"); args += ["-ss", start, "-to", end, "-c:v", "libx264", "-c:a", "aac"]
        elif operation == "video-resize":
            output = output.with_suffix(".mp4"); args += ["-vf", f"scale={width}:{height}", "-c:v", "libx264", "-c:a", "aac"]
        elif operation in {"video-to-mp3", "extract-video-audio", "audio-extract"}:
            output = output.with_suffix(".mp3"); args += ["-vn", "-c:a", "libmp3lame", "-q:a", "3"]
        elif operation == "mute-video":
            output = output.with_suffix(".mp4"); args += ["-c:v", "copy", "-an"]
        elif operation == "merge-videos":
            output = output.with_suffix(".mp4")
            concat_inputs = "".join(f"[{i}:v:0][{i}:a:0]" for i in range(len(inputs)))
            args += ["-filter_complex", f"{concat_inputs}concat=n={len(inputs)}:v=1:a=1[outv][outa]", "-map", "[outv]", "-map", "[outa]", "-c:v", "libx264", "-c:a", "aac"]
        elif operation == "rotate-video":
            output = output.with_suffix(".mp4"); args += ["-vf", "transpose=1", "-c:v", "libx264", "-c:a", "aac"]
        elif operation == "video-thumbnail":
            output = output.with_suffix(".jpg"); args += ["-frames:v", "1", "-q:v", "2"]
        elif operation == "video-to-gif":
            output = output.with_suffix(".gif"); args += ["-vf", "fps=12,scale=480:-1:flags=lanczos"]
        elif operation == "gif-to-video":
            output = output.with_suffix(".mp4"); args += ["-movflags", "+faststart", "-pix_fmt", "yuv420p", "-vf", "fps=24", "-c:v", "libx264"]
        elif operation in {"audio-convert", "wav-to-mp3"}:
            output = output.with_suffix(".mp3"); args += ["-vn", "-c:a", "libmp3lame", "-q:a", "2"]
        elif operation in {"audio-compress"}:
            output = output.with_suffix(".mp3"); args += ["-vn", "-c:a", "libmp3lame", "-b:a", "96k"]
        elif operation == "mp3-to-wav":
            output = output.with_suffix(".wav"); args += ["-vn", "-c:a", "pcm_s16le"]
        elif operation == "audio-cut":
            output = output.with_suffix(".mp3"); args += ["-ss", start, "-to", end, "-vn", "-c:a", "libmp3lame", "-q:a", "2"]
        elif operation == "audio-merge":
            output = output.with_suffix(".mp3")
            concat = "".join(f"[{i}:a:0]" for i in range(len(inputs)))
            args += ["-filter_complex", f"{concat}concat=n={len(inputs)}:v=0:a=1[out]", "-map", "[out]", "-c:a", "libmp3lame", "-q:a", "2"]
        elif operation == "audio-speed":
            output = output.with_suffix(".mp3"); args += ["-filter:a", f"atempo={speed}", "-vn", "-c:a", "libmp3lame", "-q:a", "2"]
        elif operation == "audio-volume":
            output = output.with_suffix(".mp3"); args += ["-filter:a", f"volume={volume}", "-vn", "-c:a", "libmp3lame", "-q:a", "2"]
        args.append(str(output))
        execute(args)
        if not output.exists() or output.stat().st_size == 0:
            raise ValueError("FFmpeg did not create a valid output. Check that the input contains the required audio/video stream.")
        media = {".mp4":"video/mp4", ".mp3":"audio/mpeg", ".wav":"audio/wav", ".gif":"image/gif", ".jpg":"image/jpeg"}
        return FileResponse(output, filename=f"sr-toolbox-{operation}{output.suffix}", media_type=media.get(output.suffix, "application/octet-stream"),
            background=BackgroundTask(shutil.rmtree, work, ignore_errors=True),
            headers={"Cache-Control":"no-store", "X-Content-Type-Options":"nosniff"})
    except ValueError as exc:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(400, str(exc))
    except subprocess.TimeoutExpired:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(408, "Media processing took too long. Try a shorter or smaller file.")
    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(500, "Media processing failed. Check the file format and server logs.")
    finally:
        for upload in files:
            await upload.close()
