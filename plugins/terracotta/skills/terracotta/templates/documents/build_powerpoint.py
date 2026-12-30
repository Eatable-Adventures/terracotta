"""Builds the PowerPoint template (.potx) and the same deck as .pptx, for Google Slides. Needs python-pptx.

It carries the fixed base of presentaciones/ea_deck.py into real PowerPoint layouts: same canvas (1280 x 720 px) and same positions.
"""
import io, zipfile
from xml.sax.saxutils import escape

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Pt

import office as O
from content import REPORT, SLIDES

HERE, T = O.HERE, O.T
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
LANG = {"es": "es-ES", "en": "en-GB"}
px = lambda v: round(v * 9525)
scheme = lambda c: f'<a:solidFill><a:schemeClr val="{c}"/></a:solidFill>'
rgb = lambda c: f'<a:solidFill><a:srgbClr val="{c}"/></a:solidFill>'
FG3 = rgb(T["fg3"])


# ------------------------------------------------------------------ master and layouts
class Frame:
    """Writes the shapes of a master or a layout as XML. Positions in px of the 1280 x 720 canvas."""

    def __init__(self, obj, lang):
        self.obj, self.lang, self.n = obj, lang, 1
        self.tree = obj._element.cSld.spTree
        for e in list(self.tree)[2:]:
            self.tree.remove(e)
        bg = obj._element.cSld.find(qn("p:bg"))
        if bg is not None:
            obj._element.cSld.remove(bg)

    def add(self, xml):
        self.tree.append(parse_xml(xml))

    def _id(self):
        self.n += 1
        return self.n

    def xfrm(self, box, tag="a"):
        x, y, w, h = map(px, box)
        return f'<{tag}:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></{tag}:xfrm>'

    def ph(self, name, kind, idx, box, prompt, size, color="tx1", bold=False, fill="", anchor="t", inset=(0, 0, 0, 0), levels="", spc=None, line=100, align="l", caps=False, italic=False):
        t = f'type="{kind}" ' if kind else ""
        i = f'idx="{idx}"' if idx is not None else ""
        col = color if color.startswith("<") else scheme(color)
        l, tp, r, b = map(px, inset)
        lvl = levels or (f'<a:lvl1pPr marL="0" indent="0" algn="{align}"><a:lnSpc><a:spcPct val="{line * 1000}"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:buNone/>'
                         f'<a:defRPr sz="{round(size * 100)}" b="{int(bold)}" i="{int(italic)}"{f" spc={chr(34)}{spc}{chr(34)}" if spc else ""}{" cap=" + chr(34) + "all" + chr(34) if caps else ""}>{col}</a:defRPr></a:lvl1pPr>')
        self.add(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{self._id()}" name="{escape(name)}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph {t}{i}/></p:nvPr></p:nvSpPr>'
                 f'<p:spPr>{self.xfrm(box)}{fill}</p:spPr><p:txBody><a:bodyPr lIns="{l}" tIns="{tp}" rIns="{r}" bIns="{b}" anchor="{anchor}"><a:normAutofit/></a:bodyPr>'
                 f'<a:lstStyle>{lvl}</a:lstStyle><a:p><a:r><a:rPr lang="{LANG[self.lang]}"/><a:t>{escape(prompt)}</a:t></a:r></a:p></p:txBody></p:sp>')

    def text(self, name, box, runs, size, color, align="l", bold=False, anchor="t"):
        self.add(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{self._id()}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>{self.xfrm(box)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                 f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="{anchor}"/><a:lstStyle/><a:p><a:pPr algn="{align}"/>'
                 + "".join((f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr lang="{LANG[self.lang]}" sz="{round(size * 100)}" b="1">{color}<a:latin typeface="+mn-lt"/></a:rPr><a:t>‹#›</a:t></a:fld>'
                            if r is None else f'<a:r><a:rPr lang="{LANG[self.lang]}" sz="{round(size * 100)}" b="{int(bold)}">{color}<a:latin typeface="+mn-lt"/></a:rPr><a:t>{escape(r)}</a:t></a:r>') for r in runs)
                 + '</a:p></p:txBody></p:sp>')

    def rect(self, name, box, fill, geom="rect", adj=""):
        self.add(f'<p:sp {NS}><p:nvSpPr><p:cNvPr id="{self._id()}" name="{name}"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>{self.xfrm(box)}<a:prstGeom prst="{geom}"><a:avLst>{adj}</a:avLst></a:prstGeom>{fill}<a:ln><a:noFill/></a:ln></p:spPr></p:sp>')

    def pic(self, name, box, image, descr=""):
        _, rid = self.obj.part.get_or_add_image_part(image)
        self.add(f'<p:pic {NS}><p:nvPicPr><p:cNvPr id="{self._id()}" name="{escape(name)}" descr="{escape(descr)}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
                 f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{self.xfrm(box)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def body_levels(size=14):
    """Body text: level 1 plain, levels 2 and 3 with a red bullet."""
    out = ""
    for i, (s, mar, col) in enumerate(((size, 0, "tx1"), (size, 18, "tx1"), (size - 2, 38, "tx2"), (size - 2, 58, "tx2"), (size - 2, 78, "tx2"))):
        bu = '<a:buNone/>' if not i else f'<a:buClr><a:schemeClr val="accent1"/></a:buClr><a:buFont typeface="Arial"/><a:buChar char="•"/>'
        out += (f'<a:lvl{i + 1}pPr marL="{px(mar)}" indent="{-px(16) if i else 0}" algn="l"><a:lnSpc><a:spcPct val="110000"/></a:lnSpc><a:spcBef><a:spcPts val="{800 if i < 2 else 400}"/></a:spcBef>{bu}'
                f'<a:defRPr sz="{round(s * 100)}" b="0">{scheme(col)}<a:latin typeface="+mn-lt"/></a:defRPr></a:lvl{i + 1}pPr>')
    return out


# grey support band with the 3 px red edge, in one fill so that an unused band leaves nothing behind
BAND = ('<a:gradFill rotWithShape="1"><a:gsLst><a:gs pos="0"><a:schemeClr val="accent1"/></a:gs><a:gs pos="260"><a:schemeClr val="accent1"/></a:gs>'
        '<a:gs pos="261"><a:schemeClr val="bg2"/></a:gs><a:gs pos="100000"><a:schemeClr val="bg2"/></a:gs></a:gsLst><a:lin ang="0" scaled="0"/></a:gradFill>')


def build_frames(prs, lang):
    c, r = SLIDES[lang], REPORT[lang]
    P, footer = c["prompts"], r["footer"].format(c=r["client_ph"])
    master = prs.slide_master
    for rel in master.part.rels.values():
        if rel.reltype.endswith("/theme"):
            rel.target_part._blob = O.theme(rel.target_part.blob)
    while len(prs.slide_layouts) > len(c["layouts"]):
        prs.slide_layouts.remove(prs.slide_layouts[-1])

    # master: styles, logo, light point behind the title and footer
    m = Frame(master, lang)
    white = f'<p:bg {NS}><p:bgPr><a:solidFill><a:schemeClr val="bg1"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
    master._element.cSld.insert(0, parse_xml(white))
    logo = str(O.ASSETS / "logo-wordmark.png")
    m.pic("Light point", (-17, 23, 150, 150), light_point())
    m.pic("Logo", (1137, 28, 79, 40), logo, "Eatable Adventures")
    m.rect("Footer line", (64, 680, 1152, 1), rgb(T["border-1"]))
    m.text("Confidentiality and page (edit the client here)", (740, 687, 476, 18), [footer + " · ", None], 8.5, FG3, "r")
    m.ph("Title", "title", None, (64, 82, 1050, 68), P["title"], 21, bold=True, line=95)
    m.ph("Body", "body", 1, (64, 172, 1152, 404), P["body"], 14, levels=body_levels())
    tx = master._element.find(qn("p:txStyles"))
    new = parse_xml(f'<p:txStyles {NS}><p:titleStyle><a:lvl1pPr algn="l"><a:lnSpc><a:spcPct val="95000"/></a:lnSpc><a:spcBef><a:spcPct val="0"/></a:spcBef><a:buNone/><a:defRPr sz="2100" b="1" kern="1200">{scheme("tx1")}<a:latin typeface="+mj-lt"/></a:defRPr></a:lvl1pPr></p:titleStyle>'
                    f'<p:bodyStyle>{body_levels()}</p:bodyStyle><p:otherStyle><a:lvl1pPr algn="l"><a:defRPr sz="1400">{scheme("tx1")}<a:latin typeface="+mn-lt"/></a:defRPr></a:lvl1pPr></p:otherStyle></p:txStyles>')
    tx.getparent().replace(tx, new)

    L = []
    for i, name in enumerate(c["layouts"]):
        lay = prs.slide_layouts[i]
        lay._element.cSld.set("name", name)
        lay._element.attrib.pop("type", None)
        lay._element.set("preserve", "1"); lay._element.set("userDrawn", "1")
        L.append(Frame(lay, lang))
        if i in (0, 1, 2, 7):
            lay._element.set("showMasterSp", "0")

    # 1 cover: positions of ea_deck.portada()
    f = L[0]
    f.pic("Background", (0, 0, 1280, 720), str(O.ASSETS / "cover-background.png"))
    f.pic("Logo", (315, 35, 298, 60), str(O.ASSETS / "logo-ea-cream.png"), "Eatable Adventures. The Beating Heart of Food Innovation")
    cream = rgb(T["cream"])
    f.ph("Title", "ctrTitle", None, (319, 200, 836, 110), c["cover"][0], 33, cream, True, line=100)
    f.ph("Subtitle", "subTitle", 1, (319, 347, 804, 44), c["sub"], 20, cream)
    f.rect("Line", (655, 486, 1, 106), scheme("bg1"))
    for k, (label, x, y) in enumerate(zip(r["meta"], (323, 689, 323, 689), (481, 481, 540, 540))):
        f.text(label, (x, y, 310, 18), [label], 9.5, cream, bold=True)
        f.ph(label + " ", "body", 10 + k, (x, y + 19, 310, 40 if k == 2 else 24), [r["client_ph"], r["date"], P["name"], r["conf"]][k], 12 if k != 2 else 11, "bg1")
    f.text("Rights", (319, 672, 600, 18), [r["rights"]], 9.5, cream)

    # 2 agenda
    f = L[1]
    f.pic("Light point", (27, 239, 150, 150), light_point())
    f.pic("Logo", (1137, 28, 79, 40), logo, "Eatable Adventures")
    f.ph("Label", "body", 10, (108, 254, 420, 22), c["agenda_ey"], 10, "accent1", True, caps=True, spc=60)
    f.ph("Title", "title", None, (108, 282, 440, 76), "AGENDA", 48, bold=True)
    f.rect("Line", (558, 150, 1, 420), rgb(T["border-1"]))
    num = (f'<a:lvl1pPr marL="{px(48)}" indent="{-px(48)}" algn="l"><a:lnSpc><a:spcPct val="100000"/></a:lnSpc><a:spcBef><a:spcPts val="2200"/></a:spcBef><a:buClr><a:schemeClr val="accent1"/></a:buClr>'
           f'<a:buFont typeface="+mj-lt"/><a:buAutoNum type="arabicPeriod"/><a:defRPr sz="1500" b="1">{scheme("tx1")}</a:defRPr></a:lvl1pPr>')
    f.ph("Sections", "body", 1, (590, 150, 594, 420), P["eyebrow"][4:], 15, levels=num, anchor="ctr")

    # 3 section divider: photo and white card
    f = L[2]
    f.obj._element.cSld.insert(0, parse_xml(white.replace("bg1", "bg2")))
    f.ph("Photo", "pic", 13, (0, 0, 1280, 720), P["photo"], 14, "tx2", align="r", inset=(0, 90, 64, 0))
    # the card is the fill of the subtitle: it has to live on the slide, above the photo
    f.ph("Card and subtitle", "body", 11, (64, 412, 600, 244), c["sec"][2], 13, "tx2", line=110, inset=(40, 158, 40, 20),
         fill='<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 6500"/></a:avLst></a:prstGeom>' + scheme("bg1"))
    f.ph("Number", "body", 10, (104, 440, 200, 66), P["num"], 48, "accent1", anchor="ctr")
    f.ph("Title", "title", None, (104, 516, 520, 46), c["sec"][1], 25, bold=True)

    def head(f):
        f.ph("Eyebrow", "body", 10, (64, 46, 700, 22), P["eyebrow"], 10.5, FG3, anchor="ctr")
        f.ph("Title", "title", None, (64, 82, 1050, 68), P["title"], 21, bold=True, line=95)
        f.ph("Source", "body", 12, (64, 687, 660, 18), P["source"], 8.5, "tx2")

    def band(f):
        f.ph("Conclusion", "body", 11, (64, 604, 1152, 54), P["band"], 12, fill=BAND, anchor="ctr", inset=(20, 6, 20, 6), line=105)

    # 4 title and content · 5 two columns · 6 chart and reading · 7 title only
    head(L[3]); L[3].ph("Content", None, 1, (64, 172, 1152, 412), P["body"], 14, levels=body_levels()); band(L[3])
    f = L[4]; head(f)
    for k, x in enumerate((64, 654)):
        f.ph(f"Block title {k + 1}", "body", 13 + k, (x, 172, 562, 28), P["name"], 13, "tx1", True, anchor="ctr")
        f.ph(f"Content {k + 1}", None, 1 + k, (x, 212, 562, 372), P["body"], 14, levels=body_levels())
    band(f)
    f = L[5]; head(f)
    f.ph("Chart", None, 1, (64, 172, 764, 412), P["chart"], 14, levels=body_levels())
    f.ph("Reading", "body", 2, (856, 172, 360, 412), P["body"], 13, levels=body_levels(13)); band(f)
    head(L[6])

    # 8 closing
    f = L[7]
    f.pic("Brand gradient", (512, 0, 768, 720), O.brand_gradient(1536, 1440))
    f.ph("Title", "title", None, (64, 226, 420, 70), c["thanks"], 40, bold=True, anchor="ctr")
    f.ph("Key message", "body", 1, (64, 322, 400, 96), P["band"], 11, "tx2", fill=BAND.replace("260", "750").replace("261", "751"), inset=(24, 14, 20, 14), anchor="ctr", line=120)
    f.pic("Logo", (1089, 32, 127, 64), white_logo(), "Eatable Adventures")
    f.text("Let's Beat", (576, 316, 640, 88), ["Let's Beat"], 48, cream, bold=True, anchor="ctr")
    f.text("Confidentiality", (640, 658, 576, 18), [footer], 9, cream, "r")


def white_logo():
    from PIL import Image
    a = Image.open(O.ASSETS / "logo-wordmark.png").convert("RGBA").getchannel("A")
    out = Image.new("RGBA", a.size, "white"); out.putalpha(a)
    return O.png(out)


def light_point():
    """assets/amber-glow.png, reduced: it is shown at 150 px."""
    from PIL import Image
    return O.png(Image.open(O.ASSETS / "amber-glow.png").resize((300, 300), Image.LANCZOS))


# ------------------------------------------------------------------ sample slides
def write(p, t, lang):
    for txt, kind in O.spans(t):
        r = p.add_run(); r.text = txt
        r._r.get_or_add_rPr().set("lang", LANG[lang])
        if kind in ("b", "pending"):
            r.font.bold = True
        if kind == "red":
            r.font.color.theme_color = TC.ACCENT_1
        if kind == "pending":
            h = parse_xml(f'<a:highlight {NS}><a:srgbClr val="{O.PENDING}"/></a:highlight>')
            r._r.rPr.append(h)


def fill(slide, idx, items, lang):
    ph = next(s for s in slide.placeholders if s.placeholder_format.idx == idx)
    items = [items] if isinstance(items, str) else items
    for i, t in enumerate(items):
        p = ph.text_frame.paragraphs[0] if i == 0 else ph.text_frame.add_paragraph()
        if isinstance(t, tuple):
            p.level, t = t
        write(p, t, lang)
    return ph


def drop(slide, *idxs):
    for s in list(slide.placeholders):
        if s.placeholder_format.idx in idxs:
            s._element.getparent().remove(s._element)


def chart(slide, ph, c, r):
    """Native chart, with its data editable in PowerPoint: grey bars and the focus in red."""
    box = (ph.left, ph.top, ph.width, ph.height)
    ph._element.getparent().remove(ph._element)
    data = CategoryChartData(number_format="0")
    opts = sorted(r["opts"], key=lambda o: o[1])
    data.categories = [o[0] for o in opts]
    data.add_series(r["unit"], [o[1] for o in opts])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, *box, data)
    gf.name = "Chart"; gf._element.nvGraphicFramePr.cNvPr.set("descr", r["fig_alt"])
    ch = gf.chart
    ch.has_legend, ch.has_title = False, True
    ch.font.size, ch.font.name = Pt(12), "Rubik"
    tf = ch.chart_title.text_frame; tf.text = f'{r["unit"]} ({r["fig_src"].rstrip(".")})'
    f = tf.paragraphs[0].runs[0].font; f.size, f.bold = Pt(11), False; f.color.theme_color = TC.TEXT_2
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines, va.minimum_scale = False, 0
    va.tick_label_position, va.major_tick_mark = XL_TICK_LABEL_POSITION.NONE, XL_TICK_MARK.NONE
    va.format.line.fill.background()
    ca.format.line.color.rgb = RGBColor.from_string(T["fg1"]); ca.has_major_gridlines = False
    ca.major_tick_mark = XL_TICK_MARK.NONE
    pl = ch.plots[0]; pl.gap_width, pl.has_data_labels, pl.vary_by_categories = 55, True, False
    dl = pl.data_labels; dl.show_value, dl.position = True, XL_LABEL_POSITION.OUTSIDE_END; dl.font.size, dl.font.bold = Pt(13), True
    s = pl.series[0]; s.format.fill.solid(); s.format.fill.fore_color.theme_color = TC.ACCENT_5
    pt = s.points[len(opts) - 1]; pt.format.fill.solid(); pt.format.fill.fore_color.theme_color = TC.ACCENT_1


def table(slide, head, rows, widths, top, lang, right=(), row_h=44):
    gf = slide.shapes.add_table(1 + len(rows), len(head), px(64), px(top), px(sum(widths)), px(row_h * (1 + len(rows))))
    gf.name = "Table"
    t = gf.table
    pr = t._tbl.tblPr
    for a in list(pr.attrib):
        del pr.attrib[a]
    pr.set("firstRow", "1")
    pr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"      # no style, no grid
    t.rows[0].height = px(32)
    for i, w in enumerate(widths):
        t.columns[i].width = px(w)
    for y, vals in enumerate([head] + rows):
        for x, v in enumerate(vals):
            cell = t.cell(y, x)
            cell.margin_left, cell.margin_right, cell.vertical_anchor = 0, px(16), 3 if y else 4
            p = cell.text_frame.paragraphs[0]
            write(p, v, lang)
            if x in right:
                p.alignment = 3
            for r in p.runs:
                r.font.size = Pt(13 if y else 10.5)
                r.font.color.theme_color = TC.TEXT_1 if y else TC.TEXT_2
                if not y:
                    r.font.bold = True
            color, w = (T["border-1"], 1) if y else (T["fg1"], 1.5)
            tc = cell._tc.get_or_add_tcPr()
            tc.insert(0, parse_xml(f'<a:lnB {NS} w="{px(w)}">{rgb(color)}</a:lnB>'))
            if y:                                                    # Google Slides reads the inner lines from the row below
                up, uw = (T["fg1"], 1.5) if y == 1 else (T["border-1"], 1)
                tc.insert(0, parse_xml(f'<a:lnT {NS} w="{px(uw)}">{rgb(up)}</a:lnT>'))


def compose(lang):
    c, r = SLIDES[lang], REPORT[lang]
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1280), px(720)
    build_frames(prs, lang)
    lay = prs.slide_layouts

    def content(i, title):
        s = prs.slides.add_slide(lay[i])
        fill(s, 0, title, lang); fill(s, 10, c["eyebrow"], lang)
        return s

    src = f'{r["source"]}: {r["fig_src"]}'
    s = prs.slides.add_slide(lay[0]); fill(s, 0, list(c["cover"]), lang); fill(s, 1, c["sub"], lang)
    for i, v in enumerate((r["client_ph"], r["date"], r["team"], r["conf"])):
        fill(s, 10 + i, v, lang)
    s = prs.slides.add_slide(lay[1]); fill(s, 0, "AGENDA", lang); fill(s, 10, c["agenda_ey"], lang); fill(s, 1, c["agenda"], lang)
    s = prs.slides.add_slide(lay[2]); fill(s, 10, c["sec"][0], lang); fill(s, 0, c["sec"][1], lang); fill(s, 11, c["sec"][2], lang)
    s = content(3, c["t_text"]); fill(s, 1, [(1, b) for b in c["body"]], lang); fill(s, 11, c["band"], lang); fill(s, 12, src, lang)
    s = content(4, c["t_two"])
    for i, (h, b) in enumerate(c["two"]):
        fill(s, 13 + i, h, lang); fill(s, 1 + i, [(1, x) for x in b], lang)
    fill(s, 11, c["band"], lang); fill(s, 12, src, lang)
    s = content(5, c["t_chart"]); fill(s, 2, c["read"], lang); fill(s, 11, c["band"], lang); fill(s, 12, src, lang)
    chart(s, next(p for p in s.placeholders if p.placeholder_format.idx == 1), c, r)
    s = content(6, c["t_table"]); fill(s, 12, src, lang); table(s, r["tab_head"], r["tab_rows"], [220, 572, 180, 180], 180, lang, (2, 3), 64)
    s = content(6, c["t_next"]); drop(s, 12); table(s, r["next_head"], r["next_rows"], [572, 340, 240], 180, lang, row_h=64)
    s = prs.slides.add_slide(lay[7]); fill(s, 0, c["thanks"], lang); fill(s, 1, c["closing"], lang)
    cp = prs.core_properties
    cp.title, cp.author, cp.keywords, cp.language = c["cover"][0], "Eatable Adventures", "Terracotta", LANG[lang]
    return prs


def save(prs, path):
    b = io.BytesIO(); prs.save(b)
    for ext, kind in ((".pptx", "presentation"), (".potx", "template")):
        with zipfile.ZipFile(b) as src, zipfile.ZipFile(f"{path}{ext}", "w", zipfile.ZIP_DEFLATED) as dst:
            for n in src.namelist():
                d = src.read(n)
                if n == "[Content_Types].xml":
                    d = d.replace(b"presentationml.presentation.main+xml", f"presentationml.{kind}.main+xml".encode())
                dst.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), d, zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    for lang in SLIDES:
        save(compose(lang), HERE / f"terracotta-powerpoint-{lang}")
        print("powerpoint", lang)
