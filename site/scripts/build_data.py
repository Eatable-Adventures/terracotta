#!/usr/bin/env python3
"""Generates what the site shows from the presentation layer, so there is one source.

    pip install fonttools brotli pillow && python3 scripts/build_data.py [--slides]

Writes src/generated/ (elements, icons) and public/fonts/. With --slides it also renders
public/slides/ (needs Chrome: CHROME_PATH, or the usual locations). Do not edit the output by hand.
English titles live in scripts/en.txt; a new element without a line there shows its Spanish title.
"""
import io, json, pathlib, re, subprocess, sys, tempfile

SITE = pathlib.Path(__file__).resolve().parents[1]
PRES = SITE.parent / "presentaciones"
sys.path.insert(0, str(PRES))
sys.dont_write_bytecode = True
import ea_deck                              # noqa: E402
import ea_elementos as X                    # noqa: E402
import build_galeria_elementos as G         # noqa: E402
from ea_elementos import iconos as I        # noqa: E402

GEN = SITE / "src" / "generated"
GEN.mkdir(parents=True, exist_ok=True)
ICON_CSS = re.search(r"\.ms\{.*?\}\s*\n?.*?\}", ea_deck.CSS_BASE, re.S).group(0)

# ---- elements
en = dict((k, (t, d)) for k, t, d in (l.split("|") for l in (SITE / "scripts/en.txt").read_text("utf-8").splitlines() if l))
family = {name: fam[0] for fam in X.FAMILIAS for name in fam[3]}
items = []
for k, f in X.FICHAS.items():
    title, data = en.get(k, (f["titulo"], f["datos"]))
    items.append(dict(id=k, title=title, es=f["titulo"], data=data, scale=f["escala"], intents=f["intenciones"],
                      family=family.get(k, ""), alt=f["alternativas"], html=G.ejemplo(k)))
missing = [i["id"] for i in items if i["id"] not in en]
if missing:
    print("No English title yet:", missing)
(GEN / "elements.json").write_text(json.dumps(dict(css=X.CSS + ICON_CSS, items=items), ensure_ascii=False), "utf-8")

# ---- icons: the catalogue plus the few the site chrome needs, as one subset font
UI = """apps arrow_forward bar_chart book calendar_today check check_circle chevron_left chevron_right close code content_copy
dashboard delete download edit error expand_more grid_view groups home info keyboard_return menu more_horiz more_vert notifications open_in_new
palette person_add public remove add replay rocket_launch search search_off slideshow storefront timeline view_list visibility
warning widgets factory science lock arrow_upward arrow_downward unfold_more filter_list north_east cardiology description
light_mode terminal smart_toy progress_activity account_balance ios_share""".split()
points = dict(l.split() for l in (PRES / "assets/fonts/material-symbols.codepoints").read_text().splitlines() if l)
cat = I.catalogo()
names = [n for n in dict.fromkeys(list(cat) + UI) if n in points]
print("Unknown icons:", [n for n in UI if n not in points])
(GEN / "icons.json").write_text(json.dumps(dict(points={n: points[n] for n in names},
    catalogue=[[n, tema, kw] for n, (tema, kw) in cat.items() if n in points]), ensure_ascii=False), "utf-8")
from fontTools import subset                # noqa: E402
fonts = SITE / "public" / "fonts"
fonts.mkdir(parents=True, exist_ok=True)
opt = subset.Options(flavor="woff2", layout_features=[])
font = subset.load_font(str(PRES / "assets/fonts/material-symbols-completo-300.woff2"), opt)
s = subset.Subsetter(opt); s.populate(unicodes=[int(points[n], 16) for n in names]); s.subset(font)
subset.save_font(font, str(fonts / "icons.woff2"), opt)
# element examples write icons as ligatures: they use the catalogue font of the presentation layer
(fonts / "icons-elements.woff2").write_bytes((PRES / "assets/fonts/material-symbols-ea.woff2").read_bytes())
print(len(items), "elements,", len(names), "icons")

# ---- slides
if "--slides" in sys.argv:
    import build_reglas_uso as R            # noqa: E402
    from inspeccionar_dom import CHROME     # noqa: E402
    from PIL import Image                   # noqa: E402
    base = [("cover", ea_deck.portada("Market entry report", "Demo Client", "Market · Competitors · Roadmap", "Demo Client",
                                      "Eatable Adventures team", "January 2027", anio=2027, idioma="en")),
            ("agenda", ea_deck.agenda([("Market", "Size, growth and channels"), ("Competitors", "Who leads and why"),
                                       ("Formulation", "Three levers to the target"), ("Roadmap", "Phases, gates and dates")],
                                      "From market to roadmap", idioma="en")),
            ("divider", ea_deck.portadilla("02", "Competitors", "Who leads and why", visual_html=X.escena_iso("fermentacion", True, W=600))),
            ("closing", ea_deck.cierre("The target is within reach **without changing the line**.", "Demo Client", "Pilot plan", idioma="en"))]
    ex = [(f"grid-{i + 1}", R.slide(b, i + 1, len(R.SLIDES))) for i, (b, *_r) in enumerate(R.SLIDES)]
    out = SITE / "public" / "slides"
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    only = ".deck{padding:0!important;gap:0!important}body{background:#fff!important;margin:0!important;padding:0!important}.slide{margin:0!important;box-shadow:none!important}"
    def shot(item):
        name, html_ = item
        p = tmp / f"{name}.html"
        p.write_text(ea_deck.documento(name, [html_], X.CSS + X.fuente_iconos() + R.CSS_R + only), "utf-8")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / (name + '-p')}",
                        "--force-device-scale-factor=1.5", "--window-size=1280,720", f"--screenshot={tmp / name}.png", p.as_uri()],
                       check=True, capture_output=True, timeout=60)
        Image.open(tmp / f"{name}.png").convert("RGB").save(out / f"{name}.webp", quality=84)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(shot, base + ex))
    print(len(base + ex), "slides")
