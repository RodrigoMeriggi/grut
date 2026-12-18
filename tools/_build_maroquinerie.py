#!/usr/bin/env python3
"""Maroquinerie 2027: crop the six studio boards into original GRUT bags."""

from __future__ import annotations

import html
import json
import unicodedata
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(
    "/Users/rodrigomeriggi/.grok/agent-host-daemon/projects/Users-rodrigomeriggi-Desktop-GRUT/assets"
)
OUT = ROOT / "assets" / "maroquinerie"
SITE = "https://rodrigomeriggi.github.io/grut"
CAT = "MAROQ"
LABEL = "Maroquinerie 2027"

# name, slug, format, price, description. Order is left to right, top to bottom.
BOARDS = [
    (
        "Cata_logo_de_bolsos_GRUT_de_lujo",
        5,
        2,
        [
            ("Prune", "prune", "hombro", 3600, "Bolso de hombro en napa ciruela, con hebilla dorada, cuerpo blando y chapa GRUT."),
            ("Azur", "azur", "mini", 2800, "Mini cartera de solapa en napa cobalto, con cierre dorado y chapa GRUT."),
            ("Argent", "argent", "hombro", 3400, "Bolso saco en cuero metalizado plata, con cordón, borlas y chapa GRUT."),
            ("Forêt", "foret", "hombro", 3500, "Bolso de hombro en napa verde bosque, con curva cruzada y herrajes dorados."),
            ("Ivoire", "ivoire", "mini", 2600, "Mini cartera de mano en napa marfil, con asa rígida y cierre dorado GRUT."),
            ("Cristal", "cristal", "hombro", 4200, "Bolso de hombro con malla de cristal y cadena dorada, chapa GRUT."),
            ("Or", "or", "hombro", 3800, "Bolso de hombro fruncido en napa dorada, con nudo en el asa y chapa GRUT."),
            ("Ambre", "ambre", "mini", 2700, "Mini cartera de solapa en napa ámbar, con cierre dorado y chapa GRUT."),
            ("Cèdre", "cedre", "hombro", 3300, "Bolso barril de hombro en napa burdeos, con asa corta y chapa GRUT."),
            ("Marine", "marine", "hombro", 3600, "Bolso de hombro en napa marina, con cadena dorada y chapa GRUT."),
        ],
    ),
    (
        "Cata_logo_de_lujo_GRUT__20_bolsos",
        5,
        4,
        [
            ("Voyage", "voyage", "viaje", 5400, "Bolso de viaje en napa burdeos, con asas, correa y etiqueta GRUT."),
            ("Vanité", "vanite", "vanity", 3400, "Vanity de napa marfil, con doble cierre y asa rígida dorada GRUT."),
            ("Coffre", "coffre", "viaje", 6200, "Baúl de viaje en cuero negro, con cantoneras y cierre dorados GRUT."),
            ("Réversible", "reversible", "tote", 4600, "Tote reversible en dos cueros, marfil y burdeos, con chapa GRUT."),
            ("Olivier", "olivier", "hombro", 3200, "Bolso de hombro en napa oliva, con asa corta y chapa GRUT."),
            ("Estafette", "estafette", "cruzada", 3100, "Cartera cruzada en napa marfil, con dos bolsillos y correa ancha."),
            ("Seau", "seau", "hombro", 3000, "Bolso saco en napa oliva, con cordón dorado y chapa GRUT."),
            ("Semaine", "semaine", "viaje", 5200, "Bolso de fin de semana en cuero cognac, con asas y etiqueta GRUT."),
            ("Croissant", "croissant", "hombro", 3400, "Bolso media luna en napa marfil, con herraje dorado y chapa GRUT."),
            ("Minuit", "minuit", "mini", 2500, "Mini cartera de solapa en napa negra, con cierre dorado GRUT."),
            ("Tresse", "tresse", "tote", 3900, "Tote de cuero trenzado, con asas cortas y chapa GRUT."),
            ("Lune", "lune", "hombro", 3300, "Bolso media luna en napa ciruela, con correa de mano y chapa GRUT."),
            ("Ligne", "ligne", "cruzada", 3600, "Cartera cruzada en napa marfil, con costuras geométricas y chapa GRUT."),
            ("Nœud", "noeud", "hombro", 3700, "Bolso de hombro en napa marfil, con lazo frontal y chapa GRUT."),
            ("Cylindre", "cylindre", "hombro", 4100, "Bolso cilindro en metal dorado, con asa rígida y chapa GRUT."),
            ("Quille", "quille", "tote", 4000, "Bolso en dos cueros, marfil y negro, con asas cortas y chapa GRUT."),
            ("Daim", "daim", "viaje", 4800, "Bolso de viaje en ante tabaco, con asas blandas y chapa GRUT."),
            ("Éclat", "eclat", "mini", 2900, "Mini clutch de cristal, con cierre dorado GRUT."),
            ("Selle", "selle", "cruzada", 3200, "Cartera cruzada de silla en napa burdeos, con correa y chapa GRUT."),
            ("Poche", "poche", "mini", 2200, "Mini pouch fruncido en napa oliva, con cordón y chapa GRUT."),
        ],
    ),
    (
        "Coleccio_n_de_bolsos_esculto_ricos",
        5,
        2,
        [
            ("Anse", "anse", "escultura", 7800, "Bolso escultórico en metal pulido, de una sola ansa, pieza de atelier GRUT."),
            ("Facette", "facette", "escultura", 6400, "Bolso de hombro facetado en napa burdeos, con aristas y herrajes plateados."),
            ("Noué", "noue", "hombro", 4200, "Bolso de hombro anudado en napa marfil, con cuerpo blando y chapa GRUT."),
            ("Triangle", "triangle", "hombro", 5600, "Bolso de hombro en cuero negro grabado, con triángulo de metal y asa rígida."),
            ("Maille", "maille", "hombro", 6800, "Bolso de hombro en malla de cristal, con cadena plateada."),
            ("Entaille", "entaille", "hombro", 5400, "Bolso de hombro en napa negra, con un corte de metal dorado."),
            ("Verre", "verre", "mini", 7200, "Mini cartera de marco metálico y paneles transparentes, pieza de atelier GRUT."),
            ("Froissé", "froisse", "hombro", 4600, "Bolso saco en cuero metalizado plata, fruncido, con cordones."),
            ("Vague", "vague", "hombro", 5000, "Bolso de hombro en napa oliva, con una ola continua y herraje plateado."),
            ("Strates", "strates",  "mini", 4800, "Mini cartera en capas de napa negra, con filetes de metal."),
        ],
    ),
    (
        "Coleccio_n_futurista_de_bolsos",
        5,
        2,
        [
            ("Liquide", "liquide", "escultura", 8200, "Bolso escultórico de metal líquido, de una sola pieza, atelier GRUT."),
            ("Arête", "arete", "hombro", 5800, "Bolso de hombro facetado en napa negra, con asa rígida plateada."),
            ("Rubis", "rubis", "mini", 7600, "Mini cartera de vidrio rubí facetado, con asa rígida de metal."),
            ("Écaille", "ecaille", "hombro", 6400, "Bolso de hombro cubierto de escamas de metal, con cadena."),
            ("Fente", "fente", "hombro", 5200, "Bolso de hombro en napa marfil, cruzado por una faja de metal."),
            ("Laque", "laque", "hombro", 4800, "Bolso de hombro en charol oliva, de una sola curva."),
            ("Fourrure", "fourrure", "hombro", 7000, "Bolso de hombro en piel burdeos, con asa de cuero y herraje plateado."),
            ("Dalles", "dalles", "escultura", 7400, "Bolso rígido de teselas de metal pulido, con asa de mano."),
            ("Iris", "iris", "hombro", 6800, "Bolso de hombro iridiscente, de una sola curva, pieza de atelier GRUT."),
            ("Cordon", "cordon", "mini", 3600, "Mini pouch de charol negro, fruncido, con cadena y chapa GRUT."),
        ],
    ),
    (
        "Collage_de_diez_bolsos_GRUT",
        5,
        2,
        [
            ("Grenat", "grenat", "hombro", 3400, "Bolso de hombro en napa granate, con costura en diagonal y chapa GRUT."),
            ("Coffret", "coffret", "vanity", 3300, "Vanity de napa marfil, con cierre doble y asa de mano dorada."),
            ("Cabinet", "cabinet", "viaje", 6000, "Baúl de mano en cuero negro, con cantoneras doradas y chapa GRUT."),
            ("Double", "double", "tote", 4400, "Tote reversible en napa marfil y negro, con chapa GRUT."),
            ("Tube", "tube", "hombro", 3800, "Bolso cilindro de hombro en napa oliva, con chapa GRUT."),
            ("Duo", "duo", "cruzada", 3600, "Par de carteras cruzadas en napa negra, con cierres dorados GRUT."),
            ("Doré", "dore", "hombro", 4000, "Bolso saco en napa dorada, con cordón y herrajes GRUT."),
            ("Relais", "relais", "viaje", 5000, "Bolso de viaje en cuero marrón, con franja central y etiqueta GRUT."),
            ("Arc", "arc", "hombro", 3400, "Bolso media luna en napa marfil, con vivo dorado y chapa GRUT."),
            ("Dos", "dos", "cruzada", 4200, "Mochila de napa negra, con solapa y cierres dorados GRUT."),
        ],
    ),
    (
        "Cuadri_cula_de_diez_bolsos_GRUT",
        5,
        2,
        [
            ("Soleil", "soleil", "hombro", 3100, "Bolso de hombro en napa amarilla, con nudo en el asa y chapa GRUT."),
            ("Denim", "denim", "cruzada", 2800, "Cartera cruzada en denim azul, con hebillas y chapa GRUT."),
            ("Ceinture", "ceinture", "hombro", 3000, "Bolso de hombro en napa roja, con cinturón y hebilla GRUT."),
            ("Froncé", "fronce", "hombro", 2900, "Bolso de hombro fruncido en napa marfil, con nudo y chapa GRUT."),
            ("Boucle", "boucle", "hombro", 3200, "Bolso de hombro en napa marrón, con cinturón y hebilla GRUT."),
            ("Cercle", "cercle", "hombro", 3000, "Bolso de hombro en napa salvia, con aro dorado y chapa GRUT."),
            ("Courbe", "courbe", "hombro", 2800, "Bolso de hombro en napa negra, de una sola curva, con chapa GRUT."),
            ("Rose", "rose", "mini", 2600, "Mini cartera de solapa en napa rosa, con cierre dorado GRUT."),
            ("Sable", "sable", "hombro", 3100, "Bolso de hombro en napa arena, con panel geométrico y aro dorado."),
            ("Lilas", "lilas", "hombro", 2700, "Bolso de hombro fruncido en napa lila, con cordón y chapa GRUT."),
        ],
    ),
]


def slug_ok(slug: str) -> str:
    text = unicodedata.normalize("NFKD", slug).encode("ascii", "ignore").decode()
    return text


def boxes(w: int, h: int, cols: int, rows: int, mx: int = 8, my: int = 8, gutter: int = 4):
    cw = (w - 2 * mx - (cols - 1) * gutter) / cols
    ch = (h - 2 * my - (rows - 1) * gutter) / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            x0 = round(mx + c * (cw + gutter))
            y0 = round(my + r * (ch + gutter))
            out.append((x0, y0, round(x0 + cw), round(y0 + ch)))
    return out


def crop_all() -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {p.name: p for p in SRC.glob("*.jpg")}
    looks = []
    pid = 1008
    for key, cols, rows, items in BOARDS:
        src = next(p for name, p in files.items() if name.startswith(key))
        im = Image.open(src).convert("RGB")
        cells = boxes(*im.size, cols, rows)
        if len(cells) != len(items):
            raise SystemExit(f"{key}: {len(cells)} cells, {len(items)} names")
        for box, (name, slug, fmt, price, desc) in zip(cells, items):
            slug = slug_ok(slug)
            crop = im.crop(box)
            width = 900
            height = round(crop.height * width / crop.width)
            crop = crop.resize((width, height), Image.Resampling.LANCZOS)
            rel = f"maroquinerie/{slug}.webp"
            crop.save(OUT / f"{slug}.webp", "WEBP", quality=82, method=6)
            looks.append(
                {
                    "id": pid,
                    "name": name,
                    "slug": slug,
                    "fmt": fmt,
                    "price": price,
                    "desc": desc,
                    "img": rel,
                }
            )
            pid += 1
    return looks


def js(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def money(n: int) -> str:
    return f"USD {n:,}".replace(",", ".")


def write_product(item: dict) -> None:
    name = item["name"]
    desc = item["desc"] + " Incluye la pieza. Presentación privada y fabricación bajo pedido."
    url = f"{SITE}/productos/{item['id']}-{item['slug']}.html"
    img = f"{SITE}/assets/{item['img']}"
    title = f"{name} — {LABEL} | GRUT Buenos Aires"
    meta = f"{name}, colección {LABEL} de GRUT Buenos Aires (Mujer). {desc}"
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE}/#organization",
                "name": "GRUT",
                "url": f"{SITE}/",
            },
            {
                "@type": "Product",
                "name": name,
                "description": desc,
                "image": img,
                "sku": f"GRUT-{item['id']}",
                "category": LABEL,
                "url": url,
                "brand": {"@type": "Brand", "name": "GRUT"},
                "offers": {
                    "@type": "Offer",
                    "price": item["price"],
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/MadeToOrder",
                    "url": url,
                },
                "audience": {"@type": "PeopleAudience", "suggestedGender": "female"},
            },
        ],
    }
    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GRUT Buenos Aires">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400&family=Italiana&display=swap">
<style>*{{box-sizing:border-box}}body{{margin:0;background:#f6f3ed;color:#1f1b16;font-family:'DM Sans',system-ui,sans-serif;font-weight:300;line-height:1.6}}
a{{color:inherit}}header,main,footer{{max-width:1180px;margin:0 auto;padding:24px}}header{{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e2dbcf}}
.logo{{font-family:Italiana,serif;font-size:30px;letter-spacing:.18em;text-decoration:none}}.logo small{{display:block;font-family:'DM Sans';font-size:9px;letter-spacing:.4em}}
h1{{font-family:Italiana,serif;font-weight:400;letter-spacing:.04em;font-size:clamp(36px,6vw,64px);margin:.2em 0}}.eyebrow{{font-size:11px;letter-spacing:.25em;text-transform:uppercase;color:#8a8175}}
nav.crumbs{{font-size:12px;letter-spacing:.08em;color:#8a8175}}nav.crumbs a{{text-decoration:none}}
.product{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}}.product img{{width:100%;background:#efe8dc;object-fit:contain}}
.price{{font-size:20px;letter-spacing:.06em}}.btn{{display:inline-block;margin-top:18px;padding:14px 26px;background:#1f1b16;color:#f6f3ed;text-decoration:none;font-size:12px;letter-spacing:.2em}}
footer{{border-top:1px solid #e2dbcf;font-size:12px;letter-spacing:.12em;color:#8a8175}}@media(max-width:760px){{.product{{grid-template-columns:1fr}}}}</style>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<header><a class="logo" href="../">GRUT<small>BUENOS AIRES</small></a><a href="../catalogo.html">Colecciones</a></header>
<main>
<nav class="crumbs"><a href="../">GRUT</a> / <a href="../colecciones/maroquinerie-2027.html">{LABEL}</a> / {html.escape(name)}</nav>
<article class="product">
<img src="../assets/{item['img']}" alt="{html.escape(name)} — GRUT {LABEL}">
<div>
<p class="eyebrow">GRUT · {LABEL} · {html.escape(item['fmt'])}</p>
<h1>{html.escape(name)}</h1>
<p>{html.escape(desc)}</p>
<p class="price">{money(item['price'])}</p>
<p class="eyebrow">Presentación privada · Fabricación bajo pedido</p>
<a class="btn" href="../?p={item['id']}">VER EN LA TIENDA</a>
</div>
</article>
</main>
<footer>GRUT BUENOS AIRES · MODA DE LUJO PRÊT-À-PORTER · PRESENTACIÓN PRIVADA · FABRICACIÓN BAJO PEDIDO · <a href="mailto:atelier@grut.com">atelier@grut.com</a></footer>
</body>
</html>
"""
    path = ROOT / "productos" / f"{item['id']}-{item['slug']}.html"
    path.write_text(page, encoding="utf-8")


def write_collection(looks: list[dict]) -> None:
    url = f"{SITE}/colecciones/maroquinerie-2027.html"
    intro = (
        "Setenta bolsos originales de la maison: mini carteras, bolsos de viaje, vanity, "
        "totes reversibles, carteras cruzadas y diseños de hombro. Cuero y materiales de atelier, "
        "con chapa GRUT. Se presentan en privado y se confeccionan bajo pedido."
    )
    items = []
    cards = []
    for i, item in enumerate(looks, 1):
        items.append(
            {
                "@type": "ListItem",
                "position": i,
                "url": f"{SITE}/productos/{item['id']}-{item['slug']}.html",
                "name": item["name"],
            }
        )
        cards.append(
            "<li><a href=\"../productos/{id}-{slug}.html\"><img loading=\"lazy\" class=\"c\" src=\"../assets/{img}\" alt=\"{name}\"><h3>{name}</h3><span>{fmt} · {price}</span></a></li>".format(
                id=item["id"],
                slug=item["slug"],
                img=item["img"],
                name=html.escape(item["name"]),
                fmt=html.escape(item["fmt"]),
                price=money(item["price"]),
            )
        )
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "GRUT", "url": f"{SITE}/"},
            {
                "@type": "CollectionPage",
                "name": f"GRUT {LABEL}",
                "url": url,
                "description": intro,
                "mainEntity": {"@type": "ItemList", "numberOfItems": len(looks), "itemListElement": items},
            },
        ],
    }
    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{LABEL} — Colección | GRUT Buenos Aires</title>
<meta name="description" content="{html.escape(intro)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{LABEL} — Colección | GRUT Buenos Aires">
<meta property="og:description" content="{html.escape(intro)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/{looks[0]['img']}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400&family=Italiana&display=swap">
<style>*{{box-sizing:border-box}}body{{margin:0;background:#f6f3ed;color:#1f1b16;font-family:'DM Sans',system-ui,sans-serif;font-weight:300;line-height:1.6}}
a{{color:inherit}}header,main,footer{{max-width:1180px;margin:0 auto;padding:24px}}header{{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e2dbcf}}
.logo{{font-family:Italiana,serif;font-size:30px;letter-spacing:.18em;text-decoration:none}}.logo small{{display:block;font-family:'DM Sans';font-size:9px;letter-spacing:.4em}}
h1{{font-family:Italiana,serif;font-weight:400;font-size:clamp(36px,6vw,64px);margin:.2em 0}}.eyebrow{{font-size:11px;letter-spacing:.25em;text-transform:uppercase;color:#8a8175}}
nav.crumbs{{font-size:12px;letter-spacing:.08em;color:#8a8175}}nav.crumbs a{{text-decoration:none}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:28px;list-style:none;padding:0}}.grid a{{text-decoration:none}}
.grid img{{width:100%;aspect-ratio:1/1;object-fit:contain;background:#efe8dc}}.grid h3{{font-weight:400;margin:10px 0 0;font-size:16px}}.grid span{{font-size:13px;color:#8a8175}}
.btn{{display:inline-block;margin-top:18px;padding:14px 26px;background:#1f1b16;color:#f6f3ed;text-decoration:none;font-size:12px;letter-spacing:.2em}}
footer{{border-top:1px solid #e2dbcf;font-size:12px;letter-spacing:.12em;color:#8a8175}}</style>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<header><a class="logo" href="../">GRUT<small>BUENOS AIRES</small></a><a href="../catalogo.html">Colecciones</a></header>
<main>
<nav class="crumbs"><a href="../">GRUT</a> / <a href="../catalogo.html">Colecciones</a> / {LABEL}</nav>
<p class="eyebrow">GRUT Buenos Aires · Colección 2027</p>
<h1>{LABEL}</h1>
<p>{html.escape(intro)}</p>
<p><a class="btn" href="../?c=MAROQ">VER LA COLECCIÓN EN LA TIENDA</a></p>
<ul class="grid">
{''.join(cards)}
</ul>
</main>
<footer>GRUT BUENOS AIRES · <a href="mailto:atelier@grut.com">atelier@grut.com</a></footer>
</body>
</html>
"""
    (ROOT / "colecciones" / "maroquinerie-2027.html").write_text(page, encoding="utf-8")


def patch_once(text: str, old: str, new: str, label: str, times: int = 1) -> str:
    found = text.count(old)
    if found != times:
        raise SystemExit(f"{label}: expected {times}, found {found}")
    return text.replace(old, new, times)


def patch_index(looks: list[dict]) -> None:
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    lines = []
    for item in looks:
        desc = item["desc"] + " Incluye la pieza."
        lines.append(
            "{id:%d,name:%s,cat:'MAROQ',price:%d,img:%s,desc:%s,g:'W',accessory:true,pos:'center'},"
            % (item["id"], js(item["name"]), item["price"], js(item["img"]), js(desc))
        )
    text = patch_once(text, "},\n];let gender", "},\n" + "\n".join(lines) + "\n];let gender", "products")
    card = (
        '<article class="collection-card" onclick="filter(\'MAROQ\')">'
        f'<img src="assets/{looks[0]["img"]}" alt="{LABEL}" style="object-fit:contain;background:#f3efe8">'
        f"<div><h3>{LABEL}</h3><p>Setenta bolsos de la maison.</p><span>DESCUBRIR →</span></div></article>"
    )
    text = patch_once(
        text,
        '<article class="collection-card" onclick="filter(\'WDAY\')">',
        card + '<article class="collection-card" onclick="filter(\'WDAY\')">',
        "card",
    )
    text = patch_once(
        text,
        '<button role="menuitem" onclick="filter(\'WDAY\')">',
        '<button role="menuitem" onclick="filter(\'MAROQ\')">Maroquinerie 2027</button><button role="menuitem" onclick="filter(\'WDAY\')">',
        "nav",
    )
    text = patch_once(
        text,
        '<button onclick="toggleMenu();filter(\'WDAY\')">',
        '<button onclick="toggleMenu();filter(\'MAROQ\')">Maroquinerie 2027</button><button onclick="toggleMenu();filter(\'WDAY\')">',
        "mobile",
    )
    text = patch_once(
        text,
        '<button data-cat="WDAY" onclick="filter(\'WDAY\')">Women\'s Day</button>',
        '<button data-cat="MAROQ" onclick="filter(\'MAROQ\')">Maroquinerie 2027</button><button data-cat="WDAY" onclick="filter(\'WDAY\')">Women\'s Day</button>',
        "filters",
        1,
    )
    text = patch_once(
        text,
        'if(current===\'WDAY\'){const n=products.filter(p=>own(p)&&p.cat===\'WDAY\').length;return \'Women\\\'s Day · \'+n+\' looks\'}',
        'if(current===\'MAROQ\'){const n=products.filter(p=>own(p)&&p.cat===\'MAROQ\').length;return \'Maroquinerie 2027 · \'+n+\' bolsos\'}if(current===\'WDAY\'){const n=products.filter(p=>own(p)&&p.cat===\'WDAY\').length;return \'Women\\\'s Day · \'+n+\' looks\'}',
        "eyebrow",
    )
    text = patch_once(
        text,
        "c==='COLORS'?'Colors 2027':c==='WDAY'?'Women\\'s Day':",
        "c==='MAROQ'?'Maroquinerie 2027':c==='COLORS'?'Colors 2027':c==='WDAY'?'Women\\'s Day':",
        "title",
    )
    text = patch_once(
        text,
        "p.cat==='COLORS'?'Colors 2027':p.cat==='WDAY'?'Women\\'s Day':",
        "p.cat==='MAROQ'?'Maroquinerie 2027':p.cat==='COLORS'?'Colors 2027':p.cat==='WDAY'?'Women\\'s Day':",
        "pills",
        2,
    )
    text = patch_once(
        text,
        "selected.cat==='WATCHES'?'Relojes':selected.cat",
        "selected.cat==='MAROQ'?'Maroquinerie 2027':selected.cat==='WATCHES'?'Relojes':selected.cat",
        "modal",
    )
    text = patch_once(
        text,
        'href="colecciones/womens-day.html"',
        'href="colecciones/maroquinerie-2027.html" onclick="event.preventDefault();filter(\'MAROQ\');location.hash=\'shop\'">Maroquinerie 2027</a><a href="colecciones/womens-day.html"',
        "footer",
    )
    style = '<style>.product-img img[src*="maroquinerie/"],.modal>img[src*="maroquinerie/"],.cart-item img[src*="maroquinerie/"]{object-fit:contain;object-position:center;background:#f3efe8}</style>'
    text = patch_once(text, "</head>", style + "</head>", "css", 1)
    path.write_text(text, encoding="utf-8")


def patch_catalog() -> None:
    path = ROOT / "catalogo.html"
    text = path.read_text(encoding="utf-8")
    item = (
        '<li><a href="colecciones/maroquinerie-2027.html"><img loading="lazy" src="assets/maroquinerie/prune.webp" alt="GRUT Maroquinerie 2027"><h3>Maroquinerie 2027</h3><span>70 bolsos</span></a></li>'
    )
    text = patch_once(
        text,
        '<li><a href="colecciones/colors-2027.html">',
        item + '<li><a href="colecciones/colors-2027.html">',
        "catalog card",
    )
    text = text.replace(
        "Colors 2027, Colors 2027 Men.",
        "Maroquinerie 2027, Colors 2027, Colors 2027 Men.",
        1,
    )
    path.write_text(text, encoding="utf-8")


def patch_sitemap(looks: list[dict]) -> None:
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    rows = ['  <url><loc>' + SITE + '/colecciones/maroquinerie-2027.html</loc><lastmod>2026-12-18</lastmod></url>']
    for item in looks:
        rows.append(
            f"  <url><loc>{SITE}/productos/{item['id']}-{item['slug']}.html</loc><lastmod>2026-12-18</lastmod></url>"
        )
    block = "\n".join(rows) + "\n"
    text = patch_once(text, "</urlset>", block + "</urlset>", "sitemap")
    path.write_text(text, encoding="utf-8")


def write_posts(looks: list[dict]) -> None:
    import csv

    path = ROOT / "instagram" / "posts_maroquinerie.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["image", "caption", "publish_at", "status"])
        for item in looks:
            caption = (
                f"{item['name']}\n"
                f"Maroquinerie 2027 · {item['fmt']} · GRUT Buenos Aires\n\n"
                f"{item['desc']}\n\n"
                f"Precio de referencia: {money(item['price'])}\n"
                "Presentación privada · Bajo pedido\n"
                "Consultas: atelier@grut.com\n\n"
                "#GRUT #GRUTBuenosAires #Maroquinerie #GRUT2027"
            )
            writer.writerow([f"../assets/{item['img']}", caption, "", "pending"])


def main() -> None:
    looks = crop_all()
    for item in looks:
        write_product(item)
    write_collection(looks)
    patch_index(looks)
    patch_catalog()
    patch_sitemap(looks)
    write_posts(looks)
    print(f"bags {len(looks)} ids {looks[0]['id']}-{looks[-1]['id']}")


if __name__ == "__main__":
    main()
