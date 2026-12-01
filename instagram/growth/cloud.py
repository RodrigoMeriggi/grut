#!/usr/bin/env python3
"""Publish one reel from GitHub, once a day. Skips if Instagram already has one."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from growth import ig_publish, reels


def _quiet(error: BaseException) -> str:
    text = str(error)
    if "access_token" in text or "EAA" in text:
        return "Falló la API de Instagram."
    return text[:400]


def _moment(raw: str):
    text = (raw or "").replace("Z", "+00:00")
    if text.endswith("+0000"):
        text = text[:-5] + "+00:00"
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment


def _already_posted(cfg: dict) -> bool:
    page = ig_publish._graph(
        cfg, "GET", f"{cfg['user_id']}/media",
        params={"fields": "media_product_type,timestamp", "limit": "20"},
    )
    zone = ZoneInfo("America/Argentina/Buenos_Aires")
    today = datetime.now(zone).date()
    for item in page.get("data") or []:
        if item.get("media_product_type") != "REELS":
            continue
        moment = _moment(item.get("timestamp") or "")
        if moment and moment.astimezone(zone).date() == today:
            return True
    return False


def _followers(cfg: dict) -> str:
    info = ig_publish._graph(
        cfg, "GET", cfg["user_id"],
        params={"fields": "followers_count"},
    )
    value = info.get("followers_count")
    return str(value) if value is not None else "no disponible"


def main() -> int:
    try:
        cfg = ig_publish.load_cfg()
        print("seguidores", _followers(cfg))
        if _already_posted(cfg):
            print("ya hay un reel de las últimas 20 horas")
            return 0
        styles = ["atelier", "detail", "editorial", "sequence"]
        day = datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).toordinal()
        style = styles[day % len(styles)]
        need = reels.STYLES[style]["images"]
        options = [item["id"] for item in reels.collections() if item["images"] >= need]
        if not options:
            print("no hay fotos suficientes")
            return 1
        collection = options[day % len(options)]
        record = reels.render(collection, style, str(day))
        source = Path(__file__).resolve().parent / record["file"]
        caption = ig_publish.caption_for(record["images"])
        upload = ig_publish.prepare_upload(source)
        result = ig_publish.publish_file(cfg, upload, caption)
        print("publicado", result.get("permalink") or result.get("media_id"))
        return 0
    except Exception as error:
        print(_quiet(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
