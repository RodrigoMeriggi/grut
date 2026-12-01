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
    "hook": {"seconds": 9, "images": 1, "motion": "hook"},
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
    elif kind == "hook":
        zoom = "min(1.12+0.0007*on,1.2)"
    else:
        zoom = "min(1.0+0.001*on,1.16)"
    y = "ih*0.18-(ih/zoom/2)" if kind == "detail" and index == 0 else "ih/2-(ih/zoom/2)"
    x = f"iw*{0.15 if index % 2 else 0.0}+iw/2-(iw/zoom/2)" if kind == "pan" else "iw/2-(iw/zoom/2)"
    return (
        f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s=1080x1920:fps=25,format=yuv420p"
    )


def render(collection: str, style: str, salt: str = "", images=None, title: str = "") -> dict:
    binary = ffmpeg_bin()
    if not binary:
        raise RuntimeError("FFmpeg no está instalado en esta Mac.")
    spec = STYLES.get(style) or STYLES["atelier"]
    folder = ASSETS / collection
    if not folder.is_dir():
        raise FileNotFoundError(f"No existe la colección {collection}")
    images = [Path(item).resolve() for item in (images or _pick(folder, spec["images"], salt or style))]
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
        _brand(binary, clip, final, title)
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
        _brand(binary, joined, final, title)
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


def _has_drawtext(binary: str) -> bool:
    run = subprocess.run([binary, "-filters"], capture_output=True, text=True)
    return "drawtext" in run.stdout


def _brand(binary: str, source: Path, target: Path, title: str = "") -> None:
    font = _font()
    line = title.strip()
    if font and _has_drawtext(binary) and _brand_drawtext(binary, source, target, font, line):
        return
    if font and _brand_overlay(binary, source, target, font, line):
        return
    if line:
        raise RuntimeError("No se pudo escribir la frase del reel.")
    source.replace(target)


def _brand_drawtext(binary: str, source: Path, target: Path, font: str, title: str) -> bool:
    filters = [
        "drawtext="
        f"fontfile='{font}':text='GRUT':fontsize=34:fontcolor=white@0.82:"
        "x=(w-text_w)/2:y=h-140"
    ]
    hook = None
    if title:
        hook = source.with_suffix(".hook.txt")
        hook.write_text(title + "\n", encoding="utf-8")
        filters.append(
            "drawtext="
            f"fontfile='{font}':textfile='{hook}':fontsize=62:fontcolor=white:"
            "borderw=2:bordercolor=black@0.55:"
            "x=(w-text_w)/2:y=240:enable='lt(t\\,2.5)'"
        )
    run = subprocess.run(
        [binary, "-y", "-i", str(source), "-vf", ",".join(filters), "-an",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)],
        capture_output=True, text=True,
    )
    if hook:
        hook.unlink(missing_ok=True)
    return run.returncode == 0 and target.exists()


def _brand_overlay(binary: str, source: Path, target: Path, font: str, title: str) -> bool:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    logo = source.with_suffix(".logo.png")
    hook = source.with_suffix(".hook.png") if title else None
    try:
        _label(Image, ImageDraw, ImageFont, font, "GRUT", 34, 1680).save(logo)
        inputs = [binary, "-y", "-i", str(source), "-i", str(logo)]
        graph = "[0:v][1:v]overlay=0:0"
        if hook:
            _label(Image, ImageDraw, ImageFont, font, title, 62, 240).save(hook)
            inputs.extend(["-i", str(hook)])
            graph = "[0:v][2:v]overlay=0:0:enable='lt(t\\,2.5)'[base];[base][1:v]overlay=0:0"
        run = subprocess.run(
            inputs + ["-filter_complex", graph, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                      "-movflags", "+faststart", str(target)],
            capture_output=True, text=True,
        )
        return run.returncode == 0 and target.exists()
    finally:
        logo.unlink(missing_ok=True)
        if hook:
            hook.unlink(missing_ok=True)


def _label(image_mod, draw_mod, font_mod, font: str, text: str, size: int, top: int):
    canvas = image_mod.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    pen = draw_mod.Draw(canvas)
    face = font_mod.truetype(font, size)
    box = pen.textbbox((0, 0), text, font=face)
    pen.text(
        ((1080 - (box[2] - box[0])) // 2, top), text, font=face,
        fill=(255, 255, 255, 235), stroke_width=3, stroke_fill=(0, 0, 0, 160),
    )
    return canvas
