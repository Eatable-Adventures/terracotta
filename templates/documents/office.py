"""Helpers shared by the Word and PowerPoint builders: tokens, theme, images and text markup."""
import io, pathlib, re, sys

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASSETS = ROOT / "presentaciones" / "assets"
_css = (ROOT / "colors_and_type.css").read_text(encoding="utf-8")
T = {k: v.upper() for k, v in re.findall(r"--([\w-]+):\s*#([0-9A-Fa-f]{6})", _css)}   # always read from the core tokens
PENDING = "FFF1B8"                                                                     # same marker as ea_deck

THEME = dict(dk1=T["fg1"], lt1=T["paper"], dk2=T["fg2"], lt2=T["surface-fill"], accent1=T["red"], accent2=T["ramp-1"], accent3=T["ramp-4"],
             accent4=T["ramp-5"], accent5=T["chart-neutral"], accent6=T["chart-reference"], hlink=T["red"], folHlink=T["ramp-1"])


def theme(xml):
    """Puts the Terracotta colours and Rubik into an Office theme part."""
    xml = xml.decode("utf-8")
    for k, v in THEME.items():
        xml = re.sub(rf"(<a:{k}>).*?(</a:{k}>)", rf'\g<1><a:srgbClr val="{v}"/>\2', xml, flags=re.S)
    xml = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*("[^>]*>)', r"\1Rubik\2", xml)
    xml = re.sub(r'(<a:clrScheme name=")[^"]*', r"\1Terracotta", xml)
    xml = re.sub(r'(<a:fontScheme name=")[^"]*', r"\1Terracotta", xml)
    return re.sub(r'(<a:theme [^>]*name=")[^"]*', r"\1Terracotta", xml).encode("utf-8")


def spans(t):
    """'a **b** [[c]] ==d==' -> [(text, kind)], kind: '', 'b', 'red', 'pending'."""
    out = []
    for m in re.finditer(r"\*\*(.+?)\*\*|\[\[(.+?)\]\]|==(.+?)==|((?:(?!\*\*|\[\[|==).)+)", t):
        b, r, p, x = m.groups()
        out.append((b, "b") if b else (r, "red") if r else (p, "pending") if p else (x, ""))
    return out


def plain(t):
    return "".join(s for s, _ in spans(t))


def png(img):
    b = io.BytesIO()
    img.save(b, "PNG", optimize=True)
    b.seek(0)
    return b


def cover_band(w_mm=210, h_mm=125, px=1654):
    """Cover image of written documents: the official cover background with the cream logo."""
    h = round(px * h_mm / w_mm)
    bg = Image.open(ASSETS / "cover-background.png").convert("RGB")
    bg = bg.resize((round(bg.width * h / bg.height), h), Image.LANCZOS).crop((0, 0, px, h))
    logo = Image.open(ASSETS / "logo-ea-cream.png").convert("RGBA")
    k = px / w_mm
    logo = logo.resize((round(72 * k), round(72 * k * logo.height / logo.width)), Image.LANCZOS)
    bg.paste(logo, (round(25 * k), round(16 * k)), logo)
    page = Image.new("RGB", (px, h + round(9 * k)), "white")      # 9 mm of air below: Google Docs ignores the space before the text
    page.paste(bg)
    return png(page)


def brand_gradient(w=1152, h=1080):
    """--gradient-brand of the core as an image: radial 120% 120% at 18% 115%, yellow, orange, red, burgundy."""
    rgb = lambda n: np.array([int(T[n][i:i + 2], 16) for i in (0, 2, 4)], float)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx / w - .18) / 1.2, (yy / h - 1.15) / 1.2)
    stops, cols = [0, .32, .62, 1], np.array([rgb(c) for c in ("yellow", "orange", "red", "burgundy")])
    return png(Image.fromarray(np.stack([np.interp(r, stops, cols[:, i]) for i in range(3)], -1).astype("uint8")))


def html_png(html, width, height, scale=3):
    """Renders a piece of ea_elementos to PNG with the same Chrome as the decks."""
    import subprocess, tempfile
    sys.path.insert(0, str(ROOT / "presentaciones"))
    import ea_deck, ea_elementos as X
    from inspeccionar_dom import CHROME
    with tempfile.TemporaryDirectory() as d:
        f, o = pathlib.Path(d) / "a.html", pathlib.Path(d) / "a.png"
        f.write_text(f"<!doctype html><meta charset=utf-8><style>{ea_deck.fuentes()}{ea_deck.tokens_terracotta()}{ea_deck.CSS_BASE}{X.CSS}"
                     f"html,body{{background:#fff}}</style><body>{html}</body>", encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", f"--force-device-scale-factor={scale}",
                        f"--window-size={width},{height}", "--virtual-time-budget=5000", f"--screenshot={o}", f.as_uri()],
                       check=True, capture_output=True, timeout=120)
        return Image.open(io.BytesIO(o.read_bytes())).convert("RGB")
