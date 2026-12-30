"""Builds the Word template (.dotx) and the same document as .docx, for Google Docs. Needs python-docx."""
import io, uuid, zipfile

from docx import Document
from docx.enum.style import WD_STYLE_TYPE as ST
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.text import WD_TAB_ALIGNMENT as TAB
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor
from PIL import Image, ImageChops

import office as O
from build_a4 import chart
from content import REPORT, WORD_HELP

HERE, T = O.HERE, O.T
FONTS = ("Regular", "Bold", "Italic", "BoldItalic")
LANG = {"es": "es-ES", "en": "en-GB"}


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


# ------------------------------------------------------------------ styles
def font(style, size=None, color=None, bold=None, italic=None):
    f = style.font
    f.name = "Rubik"
    rf = style.element.get_or_add_rPr().find(qn("w:rFonts"))
    for a in list(rf.attrib):
        del rf.attrib[a]
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        rf.set(qn("w:" + a), "Rubik")
    if size:
        f.size = Pt(size)
    if color:
        f.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic


def para(style, before=0, after=0, line=None, keep=None, left=None):
    p = style.paragraph_format
    p.space_before, p.space_after = Pt(before), Pt(after)
    if line:
        p.line_spacing = line
    if keep is not None:
        p.keep_with_next = keep
    if left is not None:
        p.left_indent = Mm(left)


def ppr_add(style, *els):
    """Adds paragraph properties in the order the schema asks for."""
    order = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "widowControl", "numPr", "pBdr", "shd", "tabs", "spacing", "ind",
             "contextualSpacing", "jc", "outlineLvl"]
    ppr = style.element.get_or_add_pPr()
    for e in els:
        for old in ppr.findall(e.tag):
            ppr.remove(old)
        ppr.append(e)
    key = lambda x: order.index(x.tag.split("}")[1]) if x.tag.split("}")[1] in order else 99
    ppr[:] = sorted(ppr, key=key)


def border(**sides):
    b = el("w:pBdr")
    for s in ("top", "left", "bottom", "right"):
        if s in sides:
            color, sz, space = sides[s]
            b.append(el("w:" + s, val="single", sz=sz, space=space, color=color))
    return b


def styles(doc, lang):
    s = doc.styles
    rpr = s.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
    for l in rpr.findall(qn("w:lang")):
        l.set(qn("w:val"), LANG[lang])
    new = lambda name, base="Normal", kind=ST.PARAGRAPH: _new(s, name, base, kind)
    n = s["Normal"]
    font(n, 10.5, T["fg1"]); para(n, 0, 8, 1.3)
    n.paragraph_format.widow_control = True
    for name, size, before, after, line in (("Heading 1", 20, 28, 10, 1.1), ("Heading 2", 14, 18, 6, 1.15), ("Heading 3", 11.5, 12, 4, 1.2)):
        font(s[name], size, T["fg1"], True, False); para(s[name], before, after, line, True)
        s[name].paragraph_format.keep_together = True
    font(s["Title"], 30, T["fg1"], True); para(s["Title"], 6, 8, 1.05)
    for b in s["Title"].element.iter(qn("w:pBdr")):
        b.getparent().remove(b)
    font(s["Subtitle"], 14, T["fg2"], False, False); para(s["Subtitle"], 0, 0, 1.25)
    for st in (s["Title"], s["Subtitle"]):
        for t in ("w:spacing", "w:kern"):
            for x in st.element.rPr.findall(qn(t)):
                st.element.rPr.remove(x)
    font(s["Caption"], 9.5, T["fg1"], True); para(s["Caption"], 14, 6, 1.2, True)
    font(s["Quote"], 12.5, T["fg1"], False, True); para(s["Quote"], 14, 2, 1.35, True, 6)
    font(s["Header"], 8, T["fg3"]); font(s["Footer"], 8, T["fg3"]); para(s["Header"]); para(s["Footer"])
    font(s["List Bullet"]); font(s["List Number"])
    for name in ("List Bullet", "List Number"):
        para(s[name], 0, 4, 1.3)
    st = new("Terracotta Eyebrow"); font(st, 9, T["red"]); para(st, 4, 0, 1.2, True); st.font.all_caps = True
    st.element.rPr.append(el("w:spacing", val=28))
    st = new("Terracotta Lead"); font(st, 12.5, T["fg2"]); para(st, 0, 12, 1.35)
    st = new("Terracotta Callout"); para(st, 10, 14, 1.3)
    st.paragraph_format.left_indent, st.paragraph_format.right_indent = Mm(4.5), Mm(3)
    st.paragraph_format.keep_together = True
    f = T["surface-fill"]
    ppr_add(st, border(top=(f, 4, 9), left=(T["red"], 24, 10), bottom=(f, 4, 9), right=(f, 4, 8)), el("w:shd", val="clear", color="auto", fill=f))
    st = new("Terracotta Source"); font(st, 8.5, T["fg3"]); para(st, 5, 14, 1.2)
    st = new("Terracotta Attribution"); font(st, 9, T["fg2"]); para(st, 0, 14, 1.2, None, 6)
    st = new("Terracotta Figure"); para(st, 0, 0, 1.0, True)
    st = new("Terracotta Table"); font(st, 9.5, T["fg1"]); para(st, 3, 3, 1.2)
    st = new("Terracotta Table Header"); font(st, 8.5, T["fg2"], True); para(st, 2, 4, 1.15, True)
    st = new("Terracotta Number"); font(st, 22, T["fg1"], True); para(st, 8, 2, 1.0, True); st.paragraph_format.alignment = AL.CENTER
    st = new("Terracotta Number Label"); font(st, 9, T["fg2"]); para(st, 0, 8, 1.2); st.paragraph_format.alignment = AL.CENTER
    st = new("Terracotta Contents Title"); font(st, 20, T["fg1"], True); para(st, 0, 14, 1.1, True)
    for name, b, c, left in (("TOC 1", True, "fg1", 0), ("TOC 2", False, "fg2", 9)):
        st = new(name); font(st, 10.5 if b else 10, T[c], b); para(st, 6 if b else 1, 3, 1.2, None, left)
        st.paragraph_format.tab_stops.add_tab_stop(Mm(9)) if b else None
        st.paragraph_format.tab_stops.add_tab_stop(Mm(160), TAB.RIGHT)
    red = _new(s, "Terracotta Red", None, ST.CHARACTER); red.font.color.rgb = RGBColor.from_string(T["red"])
    pend = _new(s, "Terracotta Pending", None, ST.CHARACTER); pend.font.bold = True
    pend.element.get_or_add_rPr().append(el("w:shd", val="clear", color="auto", fill=O.PENDING))


def _new(s, name, base, kind):
    st = s[name] if name in [x.name for x in s] else s.add_style(name, kind)
    if base:
        st.base_style = s[base]
    st.quick_style, st.hidden, st.unhide_when_used = True, False, False
    return st


def numbering(doc):
    """01. for Heading 1, red bullets and red numbers, each linked to its style."""
    num = doc.part.numbering_part.element
    for x in list(num):
        num.remove(x)
    def level(fmt, text, style, left, hang, color, face=None, bold=True):
        return (f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:pStyle w:val="{style}"/><w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/>'
                f'<w:pPr><w:tabs><w:tab w:val="num" w:pos="{left}"/></w:tabs><w:ind w:left="{left}" w:hanging="{hang}"/></w:pPr><w:rPr><w:rFonts w:ascii="Rubik" w:hAnsi="Rubik" w:cs="Rubik"/>'
                f'{"<w:b/>" if bold else "<w:b w:val=" + chr(34) + "0" + chr(34) + "/>"}<w:color w:val="{color}"/></w:rPr></w:lvl>')
    defs = [level("decimalZero", "%1.", "Heading1", 794, 794, T["red"]), level("bullet", "•", "ListBullet", 397, 284, T["red"]),
            level("decimal", "%1.", "ListNumber", 397, 397, T["red"])]
    for i, l in enumerate(defs):
        num.append(parse_xml(f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{i}"><w:multiLevelType w:val="singleLevel"/>{l}</w:abstractNum>'))
    for i in range(3):
        num.append(parse_xml(f'<w:num {nsdecls("w")} w:numId="{i + 1}"><w:abstractNumId w:val="{i}"/></w:num>'))
    for i, name in enumerate(("Heading 1", "List Bullet", "List Number")):
        np_ = el("w:numPr"); np_.append(el("w:numId", val=i + 1))
        ppr_add(doc.styles[name], np_)
        for ind in doc.styles[name].element.pPr.findall(qn("w:ind")) + doc.styles[name].element.pPr.findall(qn("w:tabs")):
            doc.styles[name].element.pPr.remove(ind)


# ------------------------------------------------------------------ content
def write(p, t):
    for txt, kind in O.spans(t):
        r = p.add_run(txt)
        if kind == "b":
            r.bold = True
        elif kind:
            r.style = "Terracotta Red" if kind == "red" else "Terracotta Pending"
    return p


def field(p, code, cached=""):
    for kind in ("begin", "code", "separate", "text", "end"):
        r = p.add_run()
        if kind == "code":
            i = el("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = f" {code} "; r._r.append(i)
        elif kind == "text":
            r.text = cached
        else:
            r._r.append(el("w:fldChar", fldCharType=kind))


def alt(inline, text):
    for side in "TBLR":
        inline.set("dist" + side, "0")
    inline.docPr.set("descr", text) if text else inline.docPr.set("title", "")


def cell_fmt(c, fill=None, bottom=None, margins=None, white=False):
    pr = c._tc.get_or_add_tcPr()
    b = el("w:tcBorders")
    if white:
        for s in ("left", "right"):
            b.append(el("w:" + s, val="single", sz=36, space=0, color="FFFFFF"))
    if bottom:
        b.append(el("w:bottom", val="single", sz=bottom[1], space=0, color=bottom[0]))
    if len(b):
        pr.append(b)
    if fill:
        pr.append(el("w:shd", val="clear", color="auto", fill=fill))
    if margins:
        m = el("w:tcMar")
        for s, v in margins.items():
            m.append(el("w:" + s, w=v, type="dxa"))
        pr.append(m)


def grid(doc, rows, widths):
    t = doc.add_table(rows=rows, cols=len(widths))
    t.autofit = False
    pr = t._tbl.tblPr
    for x in pr.findall(qn("w:tblW")):
        x.set(qn("w:w"), str(round(sum(widths) * 56.693))); x.set(qn("w:type"), "dxa")
    m = el("w:tblCellMar")
    for s in ("left", "right"):
        m.append(el("w:" + s, w=0 if s == "left" else 140, type="dxa"))
    look = pr.find(qn("w:tblLook"))
    pr.insert(list(pr).index(look), m) if look is not None else pr.append(m)
    for i, w in enumerate(widths):
        t.columns[i].width = Mm(w)
        for c in t.columns[i].cells:
            c.width = Mm(w)
    return t


def table(doc, head, rows, widths, right=()):
    t = grid(doc, 1 + len(rows), widths)
    t.rows[0]._tr.get_or_add_trPr().append(el("w:tblHeader"))
    for r, vals in enumerate([head] + rows):
        t.rows[r]._tr.get_or_add_trPr().insert(0, el("w:cantSplit"))
        for i, v in enumerate(vals):
            c = t.cell(r, i)
            p = c.paragraphs[0]
            p.style = "Terracotta Table" if r else "Terracotta Table Header"
            if i in right:
                p.alignment = AL.RIGHT
            if r < len(rows):
                p.paragraph_format.keep_with_next = True
            write(p, v)
            cell_fmt(c, bottom=(T["border-1"], 6) if r else (T["fg1"], 12))
    return t


def numbers(doc, items):
    t = grid(doc, 1, [160 / len(items)] * len(items))
    for i, (n, label) in enumerate(items):
        c = t.cell(0, i)
        p = c.paragraphs[0]; p.style = "Terracotta Number"
        write(p, f"[[{n}]]" if i == 0 else n)
        write(c.add_paragraph(style="Terracotta Number Label"), label)
        cell_fmt(c, fill=T["surface-fill"], white=True, margins=dict(left=120, right=120))
    gap = doc.add_paragraph(); gap.paragraph_format.space_after = Pt(4); gap.paragraph_format.line_spacing = Pt(6)


def caption(doc, word, title):
    p = doc.add_paragraph(style="Caption")
    n = doc._captions[word] = doc._captions.get(word, 0) + 1
    start = len(p.runs)
    p.add_run(word + " "); field(p, f"SEQ {word} \\* ARABIC", str(n)); p.add_run(". ")
    for r in p.runs[start:]:
        r.style = "Terracotta Red"
    write(p, title)


def heading(doc, t, level=1, numbered=True, new_page=False):
    p = write(doc.add_paragraph(style=f"Heading {level}"), t)
    if new_page:
        p.paragraph_format.page_break_before, p.paragraph_format.space_before = True, Pt(0)
    if not numbered:
        n = el("w:numPr"); n.append(el("w:numId", val=0)); p._p.get_or_add_pPr()._insert_numPr(n)
        p.paragraph_format.left_indent = p.paragraph_format.first_line_indent = Mm(0)
    i = len(doc._toc) + 1
    a, b = el("w:bookmarkStart", id=i, name=f"_Toc{i:08d}"), el("w:bookmarkEnd", id=i)
    p._p.insert(1, a); p._p.append(b)
    if numbered or level > 1:
        num = f"{sum(1 for x in doc._toc if x[0] == 1) + 1:02d}." if level == 1 else ""
        doc._toc.append((level, num, O.plain(t), f"_Toc{i:08d}"))
    return p


def toc(anchor, entries, pages):
    """Real TOC field, with its entries already written so that it reads well before the first update."""
    last = anchor
    for i, (level, num, text, mark) in enumerate(entries):
        p = parse_xml(f'<w:p {nsdecls("w")}><w:pPr><w:pStyle w:val="TOC{level}"/></w:pPr></w:p>')
        r = lambda inner: parse_xml(f'<w:r {nsdecls("w")}>{inner}</w:r>')
        if i == 0:
            p.append(r('<w:fldChar w:fldCharType="begin"/>'))
            p.append(r('<w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText>'))
            p.append(r('<w:fldChar w:fldCharType="separate"/>'))
        h = parse_xml(f'<w:hyperlink {nsdecls("w")} w:anchor="{mark}" w:history="1"/>')
        if num:
            h.append(r(f"<w:t>{num}</w:t>")); h.append(r("<w:tab/>"))
        x = r("<w:t/>"); x[0].text = text; h.append(x)
        h.append(r("<w:tab/>"))
        for inner in ('<w:fldChar w:fldCharType="begin"/>', f'<w:instrText xml:space="preserve"> PAGEREF {mark} \\h </w:instrText>',
                      '<w:fldChar w:fldCharType="separate"/>', f"<w:t>{pages.get(mark, 1)}</w:t>", '<w:fldChar w:fldCharType="end"/>'):
            h.append(r(inner))
        p.append(h)
        if i == len(entries) - 1:
            p.append(r('<w:fldChar w:fldCharType="end"/>'))
        last.addnext(p); last = p


def cover(doc, c):
    p = doc.add_paragraph(style="Terracotta Eyebrow")
    pic = p.add_run().add_picture(O.cover_band(), Mm(210), Mm(134))
    inline = pic._inline
    alt(inline, "Eatable Adventures. The Beating Heart of Food Innovation")
    # inline picture -> picture fixed to the page, with the text below it (Google Docs keeps this wrapping)
    a = parse_xml(f'<wp:anchor {nsdecls("wp", "a", "r")} distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="2" behindDoc="0" locked="1" layoutInCell="1" allowOverlap="0">'
                  '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
                  '<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV></wp:anchor>')
    kids = {k.tag.split("}")[1]: k for k in inline}
    a.append(kids["extent"]); a.append(parse_xml(f'<wp:effectExtent {nsdecls("wp")} l="0" t="0" r="0" b="0"/>'))
    a.append(parse_xml(f'<wp:wrapTopAndBottom {nsdecls("wp")}/>'))
    for k in ("docPr", "cNvGraphicFramePr", "graphic"):
        a.append(kids[k])
    inline.getparent().replace(inline, a)
    p.add_run(c["kind"])
    write(doc.add_paragraph(style="Title"), c["title"])
    s = write(doc.add_paragraph(style="Subtitle"), c["subtitle"]); s.paragraph_format.space_after = Pt(84)
    t = grid(doc, 2, [80, 80])
    vals = [c["client_ph"], c["date"], None, c["conf"]]
    for i, label in enumerate(c["meta"]):
        cell = t.cell(i // 2, i % 2)
        p = cell.paragraphs[0]; p.style = "Terracotta Table"; p.add_run(label).bold = True
        p.paragraph_format.space_after = Pt(0)
        for v in (c["team"] if vals[i] is None else [vals[i]]):
            q = cell.add_paragraph(style="Terracotta Table"); q.add_run(v); q.paragraph_format.space_before = Pt(0); q.paragraph_format.space_after = Pt(1)
        cell.paragraphs[-1].paragraph_format.space_after = Pt(12)
    p = doc.add_paragraph(c["rights"], style="Terracotta Source"); p.paragraph_format.space_before = Pt(26); p.paragraph_format.space_after = Pt(0)


def embed_fonts(doc):
    """Embeds Rubik (SIL OFL) so the document looks right in Word without installing it. ECMA-376 obfuscation."""
    part = next(r.target_part for r in doc.part.rels.values() if r.reltype.endswith("/fontTable"))
    refs = ""
    for i, f in enumerate(FONTS):
        guid = str(uuid.uuid5(uuid.NAMESPACE_URL, "terracotta/" + f)).upper()
        key, data = bytes.fromhex(guid.replace("-", ""))[::-1], bytearray((HERE / "fonts" / f"Rubik-{f}.ttf").read_bytes())
        for k in range(32):
            data[k] ^= key[k % 16]
        fp = Part(PackURI(f"/word/fonts/font{i + 1}.odttf"), "application/vnd.openxmlformats-officedocument.obfuscatedFont", bytes(data), doc.part.package)
        refs += f'<w:embed{f} r:id="{part.relate_to(fp, RT.FONT)}" w:fontKey="{{{guid}}}"/>'
    part._blob = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:fonts {nsdecls("w", "r")}><w:font w:name="Rubik"><w:charset w:val="00"/><w:family w:val="auto"/>'
                  f'<w:pitch w:val="variable"/>{refs}</w:font></w:fonts>').encode()
    s = doc.settings.element
    s.find(qn("w:zoom")).set(qn("w:percent"), "100")
    s.find(qn("w:zoom")).addnext(el("w:embedTrueTypeFonts"))


def compose(lang, pages):
    c = REPORT[lang]
    doc = Document()
    doc._captions, doc._toc = {}, []
    for r in doc.part.rels.values():
        if r.reltype.endswith("/theme"):
            r.target_part._blob = O.theme(r.target_part.blob)
    styles(doc, lang); numbering(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(25)
    sec.top_margin, sec.bottom_margin, sec.header_distance, sec.footer_distance = Mm(32), Mm(24), Mm(12), Mm(12)
    sec.different_first_page_header_footer = True
    p = sec.header.paragraphs[0]; p.alignment = AL.RIGHT
    alt(p.add_run().add_picture(str(O.ASSETS / "logo-wordmark.png"), height=Mm(11))._inline, "Eatable Adventures")
    p = sec.footer.paragraphs[0]
    for t in p.style.element.pPr.findall(qn("w:tabs")):
        p.style.element.pPr.remove(t)
    p.paragraph_format.tab_stops.add_tab_stop(Mm(160), TAB.RIGHT)
    p.add_run(c["footer"].format(c=c["client_ph"]) + "\t"); field(p, "PAGE", "2"); p.add_run(" / "); field(p, "NUMPAGES", "6")

    cover(doc, c)
    ct = doc.add_paragraph(c["contents"], style="Terracotta Contents Title"); ct.paragraph_format.page_break_before = True

    heading(doc, c["s1"], new_page=True)
    write(doc.add_paragraph(style="Terracotta Lead"), c["s1_lead"])
    write(doc.add_paragraph(style="Terracotta Callout"), c["s1_msg"])
    numbers(doc, c["kpis"])
    for x in c["s1_list"]:
        write(doc.add_paragraph(style="List Bullet"), x)
    heading(doc, c["s2"]); write(doc.add_paragraph(), c["s2_p"])
    heading(doc, c["s2_h"], 2)
    for x in c["s2_steps"]:
        write(doc.add_paragraph(style="List Number"), x)
    heading(doc, c["s2_h2"], 2); write(doc.add_paragraph(), c["s2_p2"])

    heading(doc, c["s3"], new_page=True); write(doc.add_paragraph(), c["s3_p"])
    caption(doc, c["figure"], c["fig"])
    img = O.html_png(chart(c), 604, 260)
    box = ImageChops.difference(img, Image.new("RGB", img.size, "white")).getbbox()
    pic = doc.add_paragraph(style="Terracotta Figure").add_run().add_picture(O.png(img.crop((0, max(box[1] - 6, 0), img.width, box[3] + 6))), Mm(160))
    alt(pic._inline, c["fig_alt"])
    doc.add_paragraph(f'{c["source"]}: {c["fig_src"]}', style="Terracotta Source")
    heading(doc, c["s3_h"], 2)
    caption(doc, c["table"], c["tab"])
    table(doc, c["tab_head"], c["tab_rows"], [32, 76, 26, 26], right=(2, 3))
    doc.add_paragraph(f'{c["source"]}: {c["tab_src"]}', style="Terracotta Source")
    write(doc.add_paragraph(style="Quote"), c["quote"]); doc.add_paragraph(c["quote_by"], style="Terracotta Attribution")

    heading(doc, c["s4"], new_page=True); write(doc.add_paragraph(), c["s4_p"])
    caption(doc, c["table"], c["next"])
    table(doc, c["next_head"], c["next_rows"], [78, 48, 34])

    head, rows, steps = WORD_HELP[lang]
    heading(doc, c["ax"], numbered=False, new_page=True); write(doc.add_paragraph(style="Terracotta Lead"), c["ax_lead"])
    table(doc, head, rows, [62, 98])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    for x in steps:
        write(doc.add_paragraph(style="List Bullet"), x)

    toc(ct._p, doc._toc, pages)
    embed_fonts(doc)
    cp = doc.core_properties
    cp.title, cp.author, cp.comments, cp.keywords, cp.language = c["title"], "Eatable Adventures", "", "Terracotta", LANG[lang]
    return doc


def save(doc, path):
    """Writes the .docx and, with the template content type, the .dotx."""
    b = io.BytesIO(); doc.save(b)
    for ext, kind in ((".docx", "document"), (".dotx", "template")):
        with zipfile.ZipFile(b) as src, zipfile.ZipFile(f"{path}{ext}", "w", zipfile.ZIP_DEFLATED) as dst:
            for n in src.namelist():
                d = src.read(n)
                if n == "[Content_Types].xml":
                    d = d.replace(b"wordprocessingml.document.main+xml", f"wordprocessingml.{kind}.main+xml".encode())
                dst.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), d, zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    # Page of each heading in the sample text. Update them here if content.py changes; Word refreshes them with F9.
    PAGES = [3, 3, 3, 3, 4, 4, 5]
    for lang in REPORT:
        save(compose(lang, {f"_Toc{i + 1:08d}": p for i, p in enumerate(PAGES)}), HERE / f"terracotta-word-{lang}")
        print("word", lang)
