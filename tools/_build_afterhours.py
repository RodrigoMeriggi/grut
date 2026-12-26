#!/usr/bin/env python3
"""After Hours 2027: crop each tee look, upscale, shop, costs, patterns, pages."""
import html
import json
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path("/Users/rodrigomeriggi/Desktop/GRUT")
SRC = Path("/Users/rodrigomeriggi/.grok/agent-host-daemon/projects/Users-rodrigomeriggi-Desktop-GRUT/assets")
OUT = ROOT / "assets" / "afterhours"
OUT.mkdir(parents=True, exist_ok=True)

SITE = "https://rodrigomeriggi.github.io/grut"
LABEL = "After Hours 2027"
CAT = "AFTERHOURS"
TARGET_W = 2000

BOARDS = [
    (
        SRC / "Collage_de_camisetas_GRUT__al_atardecer-994a5998-cb05-450e-8f9c-4d817bd47db2.jpg",
        [(0, 202), (206, 408), (410, 612), (616, 818), (823, 1024)],
        [(88, 341), (368, 651)],
    ),
    (
        SRC / "Coleccio_n_GRUT__After_Hours_2027-684365e4-8da4-4c4e-bd7c-ce65f1c24698.jpg",
        [(0, 203), (207, 405), (410, 611), (616, 818), (822, 1024)],
        [(88, 341), (368, 651)],
    ),
    (
        SRC / "Coleccio_n_Grut___Atardecer_Tropical-0531b531-c390-4140-9225-06ce872fb2ec.jpg",
        [(0, 200), (203, 409), (413, 614), (618, 821), (825, 1024)],
        [(88, 341), (368, 651)],
    ),
]

# id, slug, name, price, desc
LOOKS = [
    (1078, "black-essential", "Black Essential", 980, "Remera negra de jersey de algodón, cuello redondo y manga corta, con GRUT bordado al pecho. Incluye la remera. El pantalón y los anteojos son de styling."),
    (1079, "black-void", "Black Void", 1180, "Remera negra de jersey, vista de espalda, con una palmera trazada a pincel. Incluye la remera."),
    (1080, "black-texture", "Black Texture", 1080, "Remera negra de punto texturado, cuello redondo y manga corta, con cadena fina. Incluye la remera. La cadena, el pantalón y los anteojos son de styling."),
    (1081, "black-racing", "Black Racing", 1080, "Remera negra de jersey con vivos claros en hombro y manga, y GRUT al pecho. Incluye la remera. Los anteojos son de styling."),
    (1082, "black-wave", "Black Wave", 1180, "Remera negra de jersey con una ola trazada a pincel sobre el pecho. Incluye la remera."),
    (1083, "black-striped", "Black Striped", 1080, "Remera negra de jersey con dos franjas claras en pecho y manga. Incluye la remera. Los anteojos son de styling."),
    (1084, "black-emblem", "Black Emblem", 980, "Remera negra de jersey con GRUT en tono sobre tono al pecho. Incluye la remera."),
    (1085, "black-botanic", "Black Botanic", 1180, "Remera negra de jersey con una rama de hojas al frente. Incluye la remera. Los anteojos y el reloj son de styling."),
    (1086, "black-horizon", "Black Horizon", 1080, "Remera negra de jersey con un horizonte y un sol de línea fina. Incluye la remera. El gorro y los anteojos son de styling."),
    (1087, "black-premium", "Black Premium", 1280, "Remera negra de jersey con parche GRUT al pecho. Incluye la remera. Los anteojos, el reloj y el pantalón son de styling."),
    (1088, "white-essential", "White Essential", 980, "Remera blanca de jersey de algodón, cuello redondo y manga corta, con GRUT al pecho. Incluye la remera. Los anteojos son de styling."),
    (1089, "white-palm", "White Palm Back", 1180, "Remera blanca de jersey, vista de espalda, con dos palmeras. Incluye la remera. Los anteojos son de styling."),
    (1090, "white-texture", "White Texture", 1080, "Remera blanca de punto texturado, cuello redondo y manga corta, con cadena y medalla. Incluye la remera. La cadena, el pantalón y los anteojos son de styling."),
    (1091, "white-racing", "White Racing", 1080, "Remera blanca de jersey con vivos oscuros en hombro y manga, y GRUT al pecho. Incluye la remera. Los anteojos son de styling."),
    (1092, "white-ocean", "White Ocean", 1180, "Remera blanca de jersey con una ola trazada a pincel sobre el pecho. Incluye la remera."),
    (1093, "white-striped", "White Striped", 1080, "Remera blanca de jersey con dos franjas oscuras en pecho y manga. Incluye la remera. Los anteojos son de styling."),
    (1094, "white-emboss", "White Emboss", 1280, "Remera blanca de jersey con GRUT en relieve al pecho. Incluye la remera."),
    (1095, "white-botanic", "White Botanic", 1180, "Remera blanca de jersey con una rama de hojas al frente. Incluye la remera. Los anteojos son de styling."),
    (1096, "white-horizon", "White Horizon", 1080, "Remera blanca de jersey con un horizonte y un sol de línea fina. Incluye la remera. El gorro y los anteojos son de styling."),
    (1097, "white-premium", "White Premium", 1280, "Remera blanca de jersey con parche GRUT al pecho. Incluye la remera. Los anteojos y el pantalón son de styling."),
    (1098, "wave", "Wave", 1180, "Remera gris lavado con una ola clara trazada a pincel. Incluye la remera. El pantalón y los anteojos son de styling."),
    (1099, "linen", "Linen", 1080, "Remera de lino crudo con escote en V. Incluye la remera. El pantalón, el reloj y la pulsera son de styling."),
    (1100, "coral", "Coral", 1180, "Remera coral de jersey con un coral claro al pecho. Incluye la remera. Los anteojos y el reloj son de styling."),
    (1101, "nautic", "Nautic", 1080, "Remera cruda de jersey con franjas marino en la manga y un velero bordado. Incluye la remera. El gorro, los anteojos y el pantalón son de styling."),
    (1102, "shadow", "Shadow", 1180, "Remera negra de jersey con palmeras en sombra sobre el pecho. Incluye la remera."),
    (1103, "azure", "Azure", 1180, "Remera blanca de jersey con una ola azul al frente. Incluye la remera. Los anteojos y el reloj son de styling."),
    (1104, "circle", "Circle", 1180, "Remera negra de jersey con un círculo de línea clara. Incluye la remera. Los anteojos y el pantalón son de styling."),
    (1105, "tropic", "Tropic", 1180, "Remera cruda de jersey con hojas tropicales oscuras. Incluye la remera. El reloj es de styling."),
    (1106, "mineral", "Mineral", 1080, "Remera gris mineral de jersey, con costura al pecho y etiqueta GRUT. Incluye la remera. Los anteojos y el reloj son de styling."),
    (1107, "horizon", "Horizon", 1180, "Remera de jersey con degradé de atardecer, del crudo al azul profundo. Incluye la remera."),
]


def upscale(im):
    w, h = im.size
    while w * 2 < TARGET_W:
        im = im.resize((w * 2, h * 2), Image.Resampling.LANCZOS)
        w, h = im.size
    scale = TARGET_W / w
    im = im.resize((TARGET_W, max(1, round(h * scale))), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = ImageEnhance.Color(im).enhance(1.05)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.8, percent=70, threshold=2))
    return im


def crop_all():
    boxes = []
    natives = []
    for path, cols, rows in BOARDS:
        im = Image.open(path).convert("RGB")
        for y0, y1 in rows:
            for x0, x1 in cols:
                crop = im.crop((x0, y0, x1, y1))
                boxes.append(crop)
                natives.append(crop.size)
    if len(boxes) != len(LOOKS):
        raise SystemExit(f"crops {len(boxes)} looks {len(LOOKS)}")
    for look, im, native in zip(LOOKS, boxes, natives):
        up = upscale(im)
        dest = OUT / f"{look[1]}.webp"
        up.save(dest, "WEBP", quality=95, method=6)
        print(look[0], look[1], native, "->", up.size, dest.stat().st_size)


def js(value):
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def money(n):
    return f"{n:,}".replace(",", ".")


def patch_once(text, old, new, label, times=1):
    found = text.count(old)
    if found != times:
        raise SystemExit(f"{label}: expected {times}, found {found}")
    return text.replace(old, new, times)


def bom_for(slug):
    qty = 1.3 if "texture" in slug or slug == "linen" else 1.1
    if slug in {"black-premium", "white-premium", "white-emboss"}:
        return [["jersey", qty], ["boton", 1]]
    return [["jersey", qty]]


def patch_index():
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    if "afterhours/black-essential" in text:
        raise SystemExit("index already")
    lines = []
    for i, slug, name, price, desc in LOOKS:
        lines.append(
            "{id:%d,g:'M',name:%s,cat:'AFTERHOURS',price:%d,img:%s,pos:'center 8%%',desc:%s},"
            % (i, js(name), price, js(f"afterhours/{slug}.webp"), js(desc))
        )
    text = patch_once(text, "},\n];let gender", "},\n" + "\n".join(lines) + "\n];let gender", "products")
    card = (
        '<article class="collection-card" onclick="filter(\'AFTERHOURS\')">'
        '<img src="assets/afterhours/black-essential.webp" alt="After Hours 2027" style="object-position:center 8%">'
        "<div><h3>After Hours 2027</h3><p>Treinta remeras de hombre.</p><span>DESCUBRIR →</span></div></article>"
    )
    text = patch_once(
        text,
        '<article class="collection-card" onclick="filter(\'COLORS\')"><img src="assets/colors/m-abrigo-teal.webp?v=1" alt="Colors 2027 Men"',
        card + '<article class="collection-card" onclick="filter(\'COLORS\')"><img src="assets/colors/m-abrigo-teal.webp?v=1" alt="Colors 2027 Men"',
        "men card",
    )
    text = patch_once(
        text,
        '<button role="menuitem" onclick="filter(\'COLORS\')">Colors 2027</button>',
        '<button role="menuitem" onclick="filter(\'AFTERHOURS\')">After Hours 2027</button><button role="menuitem" onclick="filter(\'COLORS\')">Colors 2027</button>',
        "nav",
    )
    text = patch_once(
        text,
        '<button onclick="toggleMenu();filter(\'COLORS\')">Colors 2027</button>',
        '<button onclick="toggleMenu();filter(\'AFTERHOURS\')">After Hours 2027</button><button onclick="toggleMenu();filter(\'COLORS\')">Colors 2027</button>',
        "mobile",
    )
    text = patch_once(
        text,
        '<button data-cat="COLORS" onclick="filter(\'COLORS\')">Colors 2027</button>',
        '<button data-cat="AFTERHOURS" data-only="M" onclick="filter(\'AFTERHOURS\')">After Hours 2027</button><button data-cat="COLORS" onclick="filter(\'COLORS\')">Colors 2027</button>',
        "filters",
    )
    text = patch_once(
        text,
        "if(current==='MAROQ'){const n=products.filter(p=>own(p)&&p.cat==='MAROQ').length;return 'Maroquinerie 2027 · '+n+' bolsos'}",
        "if(current==='AFTERHOURS'){const n=products.filter(p=>own(p)&&p.cat==='AFTERHOURS').length;return 'After Hours 2027 · '+n+' remeras'}if(current==='MAROQ'){const n=products.filter(p=>own(p)&&p.cat==='MAROQ').length;return 'Maroquinerie 2027 · '+n+' bolsos'}",
        "eyebrow",
    )
    text = patch_once(
        text,
        "c==='MAROQ'?'Maroquinerie 2027':c==='COLORS'?'Colors 2027':",
        "c==='AFTERHOURS'?'After Hours 2027':c==='MAROQ'?'Maroquinerie 2027':c==='COLORS'?'Colors 2027':",
        "title",
    )
    text = patch_once(
        text,
        "p.cat==='MAROQ'?'Maroquinerie 2027':p.cat==='COLORS'?'Colors 2027':",
        "p.cat==='AFTERHOURS'?'After Hours 2027':p.cat==='MAROQ'?'Maroquinerie 2027':p.cat==='COLORS'?'Colors 2027':",
        "pills",
        2,
    )
    text = patch_once(
        text,
        "selected.cat==='MAROQ'?'Maroquinerie 2027':selected.cat==='WATCHES'?'Relojes':selected.cat",
        "selected.cat==='AFTERHOURS'?'After Hours 2027':selected.cat==='MAROQ'?'Maroquinerie 2027':selected.cat==='WATCHES'?'Relojes':selected.cat",
        "modal",
    )
    text = patch_once(
        text,
        'href="colecciones/colors-2027.html"',
        'href="colecciones/after-hours-2027.html" onclick="event.preventDefault();filter(\'AFTERHOURS\');location.hash=\'men\'">After Hours 2027</a><a href="colecciones/colors-2027.html"',
        "footer",
    )
    text = patch_once(
        text,
        "if(g==='W'&&(current==='NAVY'||current==='GROOM'||current==='GENTLEMAN'||current==='AFTERDARK'||current==='SIGNATURE'||current==='WEEKEND'||current==='LEATHER'))current='SEL';",
        "if(g==='W'&&(current==='NAVY'||current==='GROOM'||current==='GENTLEMAN'||current==='AFTERDARK'||current==='AFTERHOURS'||current==='SIGNATURE'||current==='WEEKEND'||current==='LEATHER'))current='SEL';",
        "gender",
    )
    style = '<style>.product-img img[src*="afterhours/"],.modal>img[src*="afterhours/"],.cart-item img[src*="afterhours/"]{object-fit:cover;object-position:center 8%}</style>'
    text = patch_once(text, "</head>", style + "</head>", "css")
    path.write_text(text, encoding="utf-8")
    print("index")


def patch_costos():
    path = ROOT / "costos.html"
    text = path.read_text(encoding="utf-8")
    if "afterhours/black-essential" in text:
        raise SystemExit("costos already")
    rows = []
    for i, slug, name, price, desc in LOOKS:
        bom = ",".join('["%s", %s]' % (k, q) for k, q in bom_for(slug))
        rows.append(
            '[%d,%s,%s,%d,%s,%s,[%s],\'M\'],'
            % (i, json.dumps(name, ensure_ascii=False), json.dumps(CAT), price, json.dumps(f"afterhours/{slug}.webp"), json.dumps("Remera", ensure_ascii=False), bom)
        )
    needle = "].map(([id,name,cat,price,img,includes,bom,g='W'])"
    text = patch_once(text, needle, "\n" + "\n".join(rows) + "\n" + needle, "costos")
    path.write_text(text, encoding="utf-8")
    print("costos")


def patch_moldes():
    path = ROOT / "moldes.html"
    text = path.read_text(encoding="utf-8")
    if "afterhours/black-essential" in text:
        raise SystemExit("moldes already")
    objs, boms = [], []
    for i, slug, name, price, desc in LOOKS:
        objs.append(
            json.dumps(
                {
                    "id": i,
                    "name": name,
                    "cat": CAT,
                    "g": "M",
                    "img": f"afterhours/{slug}.webp",
                    "desc": desc,
                    "accessory": False,
                },
                ensure_ascii=False,
            )
        )
        boms.append("  %d:[%s]," % (i, ", ".join('["%s", %s]' % (k, q) for k, q in bom_for(slug))))
    anchor = '"accessory": false}];'
    text = patch_once(text, anchor, '"accessory": false},' + ",".join(objs) + "];", "moldes products")
    bom_anchor = '  1007:[["gabardina", 3.4], ["forro", 1.6], ["camiseria", 1.6], ["lino", 1.5], ["boton", 8]],\n};'
    text = patch_once(text, bom_anchor, '  1007:[["gabardina", 3.4], ["forro", 1.6], ["camiseria", 1.6], ["lino", 1.5], ["boton", 8]],\n' + "\n".join(boms) + "\n};", "moldes bom")
    path.write_text(text, encoding="utf-8")
    print("moldes")


PAGE_CSS = """*{box-sizing:border-box}body{margin:0;background:#f6f3ed;color:#1f1b16;font-family:'DM Sans',system-ui,sans-serif;font-weight:300;line-height:1.6}
a{color:inherit}header,main,footer{max-width:1180px;margin:0 auto;padding:24px}header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e2dbcf}
.logo{font-family:Italiana,serif;font-size:30px;letter-spacing:.18em;text-decoration:none}.logo small{display:block;font-family:'DM Sans';font-size:9px;letter-spacing:.4em}
h1,h2{font-family:Italiana,serif;font-weight:400;letter-spacing:.04em}h1{font-size:clamp(36px,6vw,64px);margin:.2em 0}.eyebrow{font-size:11px;letter-spacing:.25em;text-transform:uppercase;color:#8a8175}
nav.crumbs{font-size:12px;letter-spacing:.08em;color:#8a8175}nav.crumbs a{text-decoration:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:28px;list-style:none;padding:0}.grid a{text-decoration:none}
.grid img{width:100%;aspect-ratio:3/4;object-fit:cover;object-position:center 8%;background:#efe8dc}.grid h3{font-weight:400;margin:10px 0 0;font-size:16px}.grid span{font-size:13px;color:#8a8175}
.product{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}.product img{width:100%;background:#efe8dc}
.price{font-size:20px;letter-spacing:.06em}.btn{display:inline-block;margin-top:18px;padding:14px 26px;background:#1f1b16;color:#f6f3ed;text-decoration:none;font-size:12px;letter-spacing:.2em}
footer{border-top:1px solid #e2dbcf;font-size:12px;letter-spacing:.12em;color:#8a8175}@media(max-width:760px){.product{grid-template-columns:1fr}}"""


def write_pages():
    items, cards = [], []
    for i, slug, name, price, desc in LOOKS:
        url = f"{SITE}/productos/{i}-{slug}.html"
        img = f"{SITE}/assets/afterhours/{slug}.webp"
        meta = f"{name}, colección {LABEL} de GRUT Buenos Aires (Hombre). {desc}"
        im = Image.open(OUT / f"{slug}.webp")
        w, h = im.size
        graph = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "GRUT", "url": f"{SITE}/"},
                {
                    "@type": "Product",
                    "name": name,
                    "description": desc,
                    "image": img,
                    "sku": f"GRUT-{i}",
                    "category": LABEL,
                    "url": url,
                    "brand": {"@type": "Brand", "name": "GRUT"},
                    "offers": {
                        "@type": "Offer",
                        "price": price,
                        "priceCurrency": "USD",
                        "availability": "https://schema.org/MadeToOrder",
                        "url": url,
                    },
                    "audience": {"@type": "PeopleAudience", "suggestedGender": "male"},
                },
            ],
        }
        (ROOT / "productos" / f"{i}-{slug}.html").write_text(
            f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(name)} — {LABEL} | GRUT Buenos Aires</title>
<meta name="description" content="{html.escape(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GRUT Buenos Aires">
<meta property="og:title" content="{html.escape(name)} — {LABEL} | GRUT Buenos Aires">
<meta property="og:description" content="{html.escape(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400&family=Italiana&display=swap">
<style>{PAGE_CSS}</style>
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
</head>
<body>
<header><a class="logo" href="../">GRUT<small>BUENOS AIRES</small></a><a href="../catalogo.html">Colecciones</a></header>
<main>
<nav class="crumbs"><a href="../">GRUT</a> / <a href="../colecciones/after-hours-2027.html">{LABEL}</a> / {html.escape(name)}</nav>
<article class="product">
<img src="../assets/afterhours/{slug}.webp" alt="{html.escape(name)} — GRUT {LABEL}" width="{w}" height="{h}">
<div>
<p class="eyebrow">GRUT · {LABEL} · Hombre</p>
<h1>{html.escape(name)}</h1>
<p>{html.escape(desc)}</p>
<p class="price">USD {money(price)}</p>
<p class="eyebrow">Presentación privada · Fabricación bajo pedido</p>
<a class="btn" href="../?p={i}">VER EN LA TIENDA</a>
<p class="eyebrow"><a href="../moldes.html?id={i}">Ver moldes</a> · <a href="../costos.html">Ver costos</a></p>
</div>
</article>
</main>
<footer>GRUT BUENOS AIRES · MODA DE LUJO PRÊT-À-PORTER · PRESENTACIÓN PRIVADA · FABRICACIÓN BAJO PEDIDO · <a href="mailto:atelier@grut.com">atelier@grut.com</a></footer>
</body>
</html>
""",
            encoding="utf-8",
        )
        items.append({"@type": "ListItem", "url": url, "name": name})
        cards.append(
            f'<li><a href="../productos/{i}-{slug}.html"><img loading="lazy" src="../assets/afterhours/{slug}.webp" alt="{html.escape(name)}"><h3>{html.escape(name)}</h3><span>Hombre · USD {money(price)}</span></a></li>'
        )
    blurb = (
        "After Hours 2027: treinta remeras de hombre para Ibiza, Saint-Tropez, Mykonos y Punta del Este. "
        "Diez negras, diez blancas y diez de color, con la confección de la maison."
    )
    desc = f"Colección {LABEL} de GRUT Buenos Aires, moda de lujo prêt-à-porter. 30 piezas (Hombre). " + blurb
    for n, it in enumerate(items, 1):
        it["position"] = n
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "GRUT", "url": f"{SITE}/"},
            {
                "@type": "CollectionPage",
                "name": f"GRUT {LABEL}",
                "url": f"{SITE}/colecciones/after-hours-2027.html",
                "description": desc,
                "mainEntity": {"@type": "ItemList", "numberOfItems": 30, "itemListElement": items},
            },
        ],
    }
    (ROOT / "colecciones" / "after-hours-2027.html").write_text(
        f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{LABEL} — Colección | GRUT Buenos Aires</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}/colecciones/after-hours-2027.html">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GRUT Buenos Aires">
<meta property="og:title" content="{LABEL} — Colección | GRUT Buenos Aires">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE}/colecciones/after-hours-2027.html">
<meta property="og:image" content="{SITE}/assets/afterhours/black-essential.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400&family=Italiana&display=swap">
<style>{PAGE_CSS}</style>
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
</head>
<body>
<header><a class="logo" href="../">GRUT<small>BUENOS AIRES</small></a><a href="../catalogo.html">Colecciones</a></header>
<main>
<nav class="crumbs"><a href="../">GRUT</a> / <a href="../catalogo.html">Colecciones</a> / {LABEL}</nav>
<p class="eyebrow">GRUT Buenos Aires · Colección · Hombre</p>
<h1>{LABEL}</h1>
<p>{html.escape(blurb)}</p>
<p><a class="btn" href="../?c=AFTERHOURS#men">VER LA COLECCIÓN EN LA TIENDA</a></p>
<ul class="grid">
{''.join(cards)}
</ul>
</main>
<footer>GRUT BUENOS AIRES · MODA DE LUJO PRÊT-À-PORTER · PRESENTACIÓN PRIVADA · FABRICACIÓN BAJO PEDIDO · <a href="mailto:atelier@grut.com">atelier@grut.com</a></footer>
</body>
</html>
""",
        encoding="utf-8",
    )
    cat = (ROOT / "catalogo.html").read_text(encoding="utf-8")
    if "after-hours-2027.html" in cat:
        raise SystemExit("catalog already")
    li = '<li><a href="colecciones/maroquinerie-2027.html"><img loading="lazy" src="assets/maroquinerie/prune.webp" alt="GRUT Maroquinerie 2027"><h3>Maroquinerie 2027</h3><span>70 bolsos</span></a></li>'
    add = (
        '<li><a href="colecciones/after-hours-2027.html"><img loading="lazy" src="assets/afterhours/black-essential.webp" alt="GRUT After Hours 2027"><h3>After Hours 2027</h3><span>30 remeras</span></a></li>'
        + li
    )
    cat = patch_once(cat, li, add, "catalog card")
    cat = cat.replace("Colors 2027, Colors 2027 Men.", "After Hours 2027, Colors 2027, Colors 2027 Men.", 1)
    cat = cat.replace(
        "Urban Youth, Maroquinerie 2027, Colors 2027, Colors 2027 Men.",
        "Urban Youth, After Hours 2027, Maroquinerie 2027, Colors 2027, Colors 2027 Men.",
        1,
    )
    old = '"name": "Colors 2027 Men"}]}'
    new = '"name": "Colors 2027 Men"}, {"@type": "ListItem", "position": 48, "url": "https://rodrigomeriggi.github.io/grut/colecciones/after-hours-2027.html", "name": "After Hours 2027"}]}'
    cat = patch_once(cat, old, new, "catalog schema")
    (ROOT / "catalogo.html").write_text(cat, encoding="utf-8")
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if "after-hours-2027.html" in sm:
        raise SystemExit("sitemap already")
    urls = [f"{SITE}/colecciones/after-hours-2027.html"]
    urls += [f"{SITE}/productos/{i}-{slug}.html" for i, slug, *_ in LOOKS]
    block = "\n".join(f"  <url><loc>{u}</loc><lastmod>2026-12-26</lastmod></url>" for u in urls)
    sm = patch_once(sm, "</urlset>", block + "\n</urlset>", "sitemap")
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("pages", len(LOOKS))


def main():
    crop_all()
    patch_index()
    patch_costos()
    patch_moldes()
    write_pages()
    print(f"tees {len(LOOKS)} ids {LOOKS[0][0]}-{LOOKS[-1][0]}")


if __name__ == "__main__":
    main()
