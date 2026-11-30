"""Publish a local reel through the official Instagram API.

The upload file gets a silent AAC track because Reels require AAC audio.
No music is added.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

requests.sessions.Session.trust_env = False

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(__file__).resolve().parent / "output"

LOOKS = {
    "assets/colors/halter-lima.webp": (
        "Lime Halter", "Women", 3280,
        "A lime halter dress with a knot and a slit. The dress is included. The clutch is styling.",
    ),
    "assets/colors/kimono-palma.webp": (
        "Palm Kimono", "Women", 2680,
        "A palm-print kimono, an ivory top and matching shorts, with a belt. The kimono, top and shorts are included. The bag is styling.",
    ),
    "assets/colors/lazo-marfil.webp": (
        "Ivory Sash", "Women", 3980,
        "An ivory blazer, a burgundy top and wide ecru trousers, with a sash. The blazer, top and trousers are included.",
    ),
    "assets/colors/m-abrigo-marfil.webp": (
        "Ivory Coat", "Men", 4980,
        "An ivory coat, a chocolate sweater and matching trousers. The coat, sweater and trousers are included. The scarf and glasses are styling.",
    ),
    "assets/colors/hombro-bordo.webp": (
        "Burgundy Shoulder", "Women", 2480,
        "A burgundy one-shoulder top and wide ecru trousers. The top and trousers are included. The glasses and the bag are styling.",
    ),
    "assets/colors/m-abrigo-bosque.webp": (
        "Forest Coat", "Men", 4980,
        "A forest-green coat, a turtleneck sweater and chocolate trousers. The coat, sweater and trousers are included. The gloves are styling.",
    ),
    "assets/acc2027/mirage.webp": (
        "Vertige", "Women", 2200,
        "Green crystal earrings with a pavé floral motif. The pair is included.",
    ),
}

COLLECTIONS = {
    "COLORS": "Colors 2027",
    "ACCESSORIES": "Accessories",
    "FOOTWEAR": "Footwear",
    "BRIDAL": "Bridal",
    "DAY": "Day",
    "NIGHT": "Night",
    "RESORT": "Resort",
    "RIVIERA": "Riviera",
    "ESSENTIALS": "Essentials",
    "COCKTAIL": "Cocktail",
    "WINTER": "Winter",
}


def _catalog() -> dict[str, dict]:
    html = (ROOT.parent / "index.html").read_text(encoding="utf-8")
    found: dict[str, dict] = {}
    for match in re.finditer(r"\{id:\d+,[^}]+\}", html):
        block = match.group(0)
        img = re.search(r"img:'([^']+)'", block)
        name = re.search(r"name:'((?:\\'|[^'])*)'", block)
        price = re.search(r"price:(\d+)", block)
        cat = re.search(r"cat:'([^']+)'", block)
        if not (img and name and price and cat):
            continue
        audience = re.search(r"g:'([WM])'", block)
        key = img.group(1).split("?", 1)[0]
        found[key] = {
            "name": name.group(1).replace("\\'", "'"),
            "price": int(price.group(1)),
            "cat": COLLECTIONS.get(cat.group(1), cat.group(1).title()),
            "g": audience.group(1) if audience else "",
        }
    return found


def money(usd: int) -> str:
    return f"USD {usd:,}".replace(",", ".")


def caption_for(images: list[str]) -> str:
    book = _catalog()
    blocks = []
    collections = []
    for image in images:
        rel = image.split("assets/", 1)[-1]
        item = book.get(rel)
        known = LOOKS.get(image) or LOOKS.get("assets/" + rel)
        if item:
            name, price = item["name"], item["price"]
            audience = {"W": "Women", "M": "Men"}.get(item.get("g") or "", "")
            if item["cat"] not in collections:
                collections.append(item["cat"])
        elif known:
            name, audience, price = known[0], known[1], known[2]
        else:
            raise ValueError(f"No hay ficha de catálogo para {image}")
        who = f" · {audience}" if audience else ""
        detail = f"{known[3]}\n" if known else ""
        blocks.append(f"{name}{who}\n{detail}Reference price: {money(price)}")
    title = " · ".join(collections) or "GRUT"
    body = "\n\n".join(blocks)
    return (
        f"{title} · GRUT Buenos Aires\n\n"
        f"{body}\n\n"
        "Private presentation · Made to order\n"
        "Sizes and availability are confirmed at the atelier.\n\n"
        "atelier@grut.com\n\n"
        "#GRUT #GRUTBuenosAires"
    )


def load_cfg() -> dict[str, str]:
    load_dotenv(ROOT / ".env")
    token = os.getenv("IG_ACCESS_TOKEN", "").strip()
    if not token or not os.getenv("IG_USER_ID", "").strip():
        raise RuntimeError("Faltan IG_USER_ID o IG_ACCESS_TOKEN.")
    host = "graph.instagram.com" if token.startswith("IGQ") else "graph.facebook.com"
    return {
        "user_id": os.getenv("IG_USER_ID", "").strip(),
        "token": token,
        "version": os.getenv("IG_API_VERSION", "v26.0").strip() or "v26.0",
        "host": host,
    }


def _graph(cfg: dict[str, str], method: str, path: str, **kwargs: Any) -> dict:
    url = f"https://{cfg['host']}/{cfg['version']}/{path}"
    params = dict(kwargs.pop("params", {}) or {})
    params["access_token"] = cfg["token"]
    res = requests.request(method, url, params=params, timeout=120, **kwargs)
    body = res.json() if res.content else {}
    if res.status_code >= 400 or "error" in body:
        raise RuntimeError(json.dumps(body, ensure_ascii=False)[:800])
    return body


def prepare_upload(source: Path) -> Path:
    binary = "/opt/homebrew/bin/ffmpeg"
    if not Path(binary).exists():
        binary = "ffmpeg"
    target = source.with_name(source.stem + "-ig.mp4")
    command = [
        binary, "-y", "-i", str(source),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-g", "50", "-keyint_min", "50",
        "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart", "-use_editlist", "0",
        str(target),
    ]
    run = subprocess.run(command, capture_output=True, text=True)
    if run.returncode != 0:
        raise RuntimeError((run.stderr or "ffmpeg falló")[-500:])
    return target


def publish_file(cfg: dict[str, str], path: Path, caption: str) -> dict[str, str]:
    created = _graph(
        cfg, "POST", f"{cfg['user_id']}/media",
        data={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption,
            "share_to_feed": "true",
        },
    )
    container = created.get("id")
    if not container:
        raise RuntimeError(f"Sin contenedor: {created}")
    size = path.stat().st_size
    with path.open("rb") as handle:
        upload = requests.post(
            f"https://rupload.facebook.com/ig-api-upload/{cfg['version']}/{container}",
            data=handle,
            headers={
                "Authorization": f"OAuth {cfg['token']}",
                "offset": "0",
                "file_size": str(size),
            },
            timeout=180,
        )
    uploaded = upload.json() if upload.content else {}
    if upload.status_code >= 400 or not uploaded.get("success"):
        raise RuntimeError(json.dumps(uploaded, ensure_ascii=False)[:800])
    deadline = time.time() + 360
    info: dict = {}
    while time.time() < deadline:
        info = _graph(cfg, "GET", container, params={"fields": "status_code,status"})
        code = (info.get("status_code") or "").upper()
        if code == "FINISHED":
            break
        if code in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Contenedor inválido: {info}")
        time.sleep(5)
    else:
        raise TimeoutError(f"El reel no quedó listo: {info}")
    published = _graph(cfg, "POST", f"{cfg['user_id']}/media_publish", data={"creation_id": container})
    media_id = published.get("id") or ""
    permalink = ""
    if media_id:
        meta = _graph(cfg, "GET", media_id, params={"fields": "permalink,media_product_type"})
        permalink = meta.get("permalink") or ""
        if meta.get("media_product_type") not in {None, "REELS"}:
            raise RuntimeError(f"No se publicó como reel: {meta.get('media_product_type')}")
    return {"media_id": media_id, "permalink": permalink, "container": container}
