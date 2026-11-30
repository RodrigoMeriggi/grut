"""Build silent vertical reels from existing GRUT stills with local FFmpeg."""

from __future__ import annotations

import shutil
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT.parent / "assets"
OUTPUT = Path(__file__).resolve().parent / "output"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
FONTS = (
    "/System/Library/Fonts/Supplemental/Didot.ttc",
    "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
    "/System/Library/Fonts/Supplemental/Georgia.ttf",
    "/Library/Fonts/Georgia.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
)

STYLES = {
    "atelier": {"seconds": 12, "images": 2, "motion": "zoom-in"},
    "detail": {"seconds": 10, "images": 2, "motion": "detail"},
    "editorial": {"seconds": 8, "images": 1, "motion": "zoom-out"},
    "sequence": {"seconds": 14, "images": 3, "motion": "pan"},
}


def ffmpeg_bin() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    brew = Path("/opt/homebrew/bin/ffmpeg")
    return str(brew) if brew.exists() else ""


def collections() -> list[dict]:
    if not ASSETS.exists():
        return []
    rows = []
    for folder in sorted(ASSETS.iterdir()):
        if not folder.is_dir() or folder.name.startswith("_"):
            continue
        images = [path for path in folder.iterdir() if path.suffix.lower() in IMAGE_EXT and not path.name.startswith("_")]
        if len(images) >= 1:
            rows.append({"id": folder.name, "images": len(images)})
    return rows


def _pick(folder: Path, count: int, salt: str) -> list[Path]:
    images = sorted(
        path for path in folder.iterdir() if path.suffix.lower() in IMAGE_EXT and not path.name.startswith("_")
    )
    if not images:
        raise FileNotFoundError(f"No hay imágenes en {folder.name}")
    start = sum(ord(char) for char in salt) % len(images)
    chosen = []
    for offset in range(count):
        chosen.append(images[(start + offset * 3) % len(images)])
    return chosen


def _font() -> str:
    for path in FONTS:
        if Path(path).exists():
            return path
    return ""


def _motion(kind: str, frames: int, index: int) -> str:
    if kind == "zoom-out":
        zoom = f"max(1.18-0.0008*on,1.0)"
    elif kind == "detail":
        zoom = "1.22" if index == 0 else "min(1.05+0.001*on,1.16)"
    elif kind == "pan":
        zoom = "1.12"
    else:
        zoom = "min(1.0+0.001*on,1.16)"
    y = "ih*0.18-(ih/zoom/2)" if kind == "detail" and index == 0 else "ih/2-(ih/zoom/2)"
    x = f"iw*{0.15 if index % 2 else 0.0}+iw/2-(iw/zoom/2)" if kind == "pan" else "iw/2-(iw/zoom/2)"
    return (
        f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s=1080x1920:fps=25,format=yuv420p"
    )


def render(collection: str, style: str, salt: str = "") -> dict:
    binary = ffmpeg_bin()
    if not binary:
        raise RuntimeError("FFmpeg no está instalado en esta Mac.")
    spec = STYLES.get(style) or STYLES["atelier"]
    folder = ASSETS / collection
    if not folder.is_dir():
        raise FileNotFoundError(f"No existe la colección {collection}")
    images = _pick(folder, spec["images"], salt or style)
    seconds = spec["seconds"]
    if not 7 <= seconds <= 15:
        raise ValueError("La duración tiene que quedar entre 7 y 15 segundos.")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    reel_id = uuid.uuid4().hex[:10]
    frames_each = int(seconds * 25 / len(images))
    parts: list[Path] = []
    for index, image in enumerate(images):
        part = OUTPUT / f"{reel_id}-{index}.mp4"
        command = [
            binary, "-y", "-loop", "1", "-i", str(image),
            "-vf", _motion(spec["motion"], frames_each, index),
            "-frames:v", str(frames_each), "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(part),
        ]
        run = subprocess.run(command, capture_output=True, text=True)
        if run.returncode != 0:
            raise RuntimeError((run.stderr or "ffmpeg falló")[-500:])
        parts.append(part)
    final = OUTPUT / f"{reel_id}.mp4"
    if len(parts) == 1:
        clip = parts[0]
        _brand(binary, clip, final)
        clip.unlink(missing_ok=True)
    else:
        concat = OUTPUT / f"{reel_id}.txt"
        concat.write_text("".join(f"file '{path.resolve()}'\n" for path in parts))
        joined = OUTPUT / f"{reel_id}-join.mp4"
        run = subprocess.run(
            [binary, "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-an", "-c", "copy", str(joined)],
            capture_output=True, text=True,
        )
        concat.unlink(missing_ok=True)
        for part in parts:
            part.unlink(missing_ok=True)
        if run.returncode != 0:
            raise RuntimeError((run.stderr or "no se pudo unir el reel")[-500:])
        _brand(binary, joined, final)
        joined.unlink(missing_ok=True)
    poster = OUTPUT / f"{reel_id}.jpg"
    subprocess.run(
        [binary, "-y", "-ss", "1", "-i", str(final), "-frames:v", "1", "-update", "1", str(poster)],
        capture_output=True, text=True,
    )
    return {
        "id": reel_id,
        "collection": collection,
        "style": style if style in STYLES else "atelier",
        "seconds": seconds,
        "images": [str(path.relative_to(ROOT.parent)) for path in images],
        "file": f"output/{reel_id}.mp4",
        "status": "preview",
        "audio": "none",
    }


def _brand(binary: str, source: Path, target: Path) -> None:
    font = _font()
    if not font:
        source.replace(target)
        return
    draw = (
        "drawtext="
        f"fontfile='{font}':text='GRUT':fontsize=34:fontcolor=white@0.82:"
        "x=(w-text_w)/2:y=h-140"
    )
    run = subprocess.run(
        [binary, "-y", "-i", str(source), "-vf", draw, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)],
        capture_output=True, text=True,
    )
    if run.returncode != 0:
        source.replace(target)
