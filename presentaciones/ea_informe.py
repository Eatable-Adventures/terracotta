#!/usr/bin/env python3
"""ea_informe: informes de Eatable Adventures en A4 (HTML y PDF), con las mismas piezas que los decks.

El texto fluye de página en página: no se maqueta hoja a hoja. La portada, la cabecera con el logo, el pie con la
confidencialidad y el número de página, y el índice con sus páginas salen solos.

    import ea_informe as I, ea_elementos as X
    partes = [I.portada("Informe", "Título del informe", "Subtítulo", "Cliente Demo", ["Nombre Apellido"], "Mes AAAA"),
              I.indice(),
              I.seccion("Resumen ejecutivo", I.entrada("La respuesta, en dos frases."), I.mensaje("**Mensaje clave.** ..."))]
    doc = I.documento("Título", partes, cliente="Cliente Demo")
    I.exportar(doc, "informe.html", "informe.pdf")

Texto: **negrita**, [[tramo en rojo]] (solo en títulos) y ==dato pendiente==.
Gráficas y mapas: cualquier pieza de ea_elementos con W=ANCHO como máximo, dentro de figura().
Necesita Chrome 131 o posterior (cabecera y pie de página en CSS) y pypdf. Ejemplo completo: templates/documents/build.py.
"""
import html, pathlib, re, subprocess, tempfile

import ea_deck
import ea_elementos as X

ANCHO = 604                    # px útiles: 210 mm menos 25 mm de margen a cada lado
E = html.escape

TXT = {
    "es": dict(indice="Contenido", figura="Figura", tabla="Tabla", fuente="Fuente", copy="© Eatable Adventures. Todos los derechos reservados."),
    "en": dict(indice="Contents", figura="Figure", tabla="Table", fuente="Source", copy="© Eatable Adventures. All rights reserved."),
}


def md(t):
    """Texto escapado con **negrita**, [[rojo]] y ==dato pendiente==; las fechas no se parten."""
    return re.sub(r"\[\[(.+?)\]\]", r'<span class="hl-red">\1</span>', X.md(t))


# ------------------------------------------------------------------ piezas
def portada(tipo, titulo, subtitulo, realizado_para, equipo, fecha, clasificacion=None, idioma="es"):
    """tipo: tipo de documento («Informe», «Propuesta»). equipo: texto o lista de personas. fecha: «Octubre 2026»."""
    t = ea_deck.TXT[idioma]
    eq = "<br>".join(E(x) for x in ([equipo] if isinstance(equipo, str) else equipo))
    datos = [(t["para"], E(realizado_para)), (t["fecha"], E(fecha)), (t["equipo"], eq), (t["clas"], E(clasificacion or t["conf_def"]))]
    return (f'<section class="pt"><div class="pt-banda"><img src="{ea_deck.LOGO_CREMA}" alt="Eatable Adventures. The Beating Heart of Food Innovation"></div>'
            f'<div class="pt-c"><p class="ey">{E(tipo)}</p><h1>{md(titulo)}</h1><p class="pt-s">{md(subtitulo)}</p>'
            f'<dl>{"".join(f"<div><dt>{E(a)}</dt><dd>{b}</dd></div>" for a, b in datos)}</dl></div>'
            f'<p class="pt-copy">{TXT[idioma]["copy"]}</p></section>')


def indice():
    """Índice de secciones y apartados; documento() lo rellena y exportar() pone los números de página."""
    return "<!--INDICE-->"


def seccion(titulo, *cuerpo, numerada=True, pagina_nueva=False):
    """Sección de primer nivel. El título es una conclusión, no un tema. numerada=False para anexos."""
    c = " ".join(k for k, v in (("num", numerada), ("nueva", pagina_nueva)) if v)
    return f'<section class="sec"><h1 class="{c}">{md(titulo)}</h1>{"".join(cuerpo)}</section>'


def apartado(titulo):
    return f"<h2>{md(titulo)}</h2>"


def subapartado(titulo):
    return f"<h3>{md(titulo)}</h3>"


def entrada(t):
    """Primer párrafo de una sección, algo mayor."""
    return f'<p class="entrada">{md(t)}</p>'


def parrafo(t):
    return f"<p>{md(t)}</p>"


def lista(items, ordenada=False):
    e = "ol" if ordenada else "ul"
    return f'<{e}>{"".join(f"<li>{md(i)}</li>" for i in items)}</{e}>'


def mensaje(t):
    """Bloque de mensaje clave: gris claro, esquinas rectas y filete rojo."""
    return f'<div class="msj">{md(t)}</div>'


def cita(t, autor):
    return f'<blockquote><p>{md(t)}</p><footer>{md(autor)}</footer></blockquote>'


def cifras(items):
    """De 2 a 4 cifras: [(cifra, rótulo de cinco palabras como mucho)]. La primera va en rojo."""
    return f'<div class="cif">{"".join(f"<div><b>{md(a)}</b><span>{md(b)}</span></div>" for a, b in items)}</div>'


def figura(pieza_html, titulo, fuente):
    """Pieza de ea_elementos con su título (numerado) y su fuente."""
    return f'<figure><figcaption class="fg">{md(titulo)}</figcaption>{pieza_html}{_fuente(fuente)}</figure>'


def tabla(cabeceras, filas, titulo, fuente=None, anchos=None, derecha=()):
    """anchos: porcentajes por columna. derecha: índices de las columnas de cifras."""
    al = lambda i: ' class="r"' if i in derecha else ""
    cols = "".join(f'<col style="width:{a}%">' for a in anchos or [])
    th = "".join(f"<th{al(i)}>{md(c)}</th>" for i, c in enumerate(cabeceras))
    tr = "".join("<tr>" + "".join(f"<td{al(i)}>{md(c)}</td>" for i, c in enumerate(f)) + "</tr>" for f in filas)
    return (f'<figure class="t"><figcaption class="tb">{md(titulo)}</figcaption><table>{cols}<thead><tr>{th}</tr></thead>'
            f"<tbody>{tr}</tbody></table>{_fuente(fuente) if fuente else ''}</figure>")


def _fuente(t):
    return f'<p class="fuente"><!--FUENTE-->{md(t)}</p>'


# ------------------------------------------------------------------ documento
CSS = """
html,body{background:#fff;}
body{font-size:14px;line-height:1.55;color:var(--fg1);counter-reset:sec fig tab;font-variant-numeric:tabular-nums;}
@page{size:210mm 297mm;margin:32mm 25mm 24mm;
@top-right{content:"";width:160mm;background:url(__LOGO__) no-repeat right 12mm/auto 11mm;background-size:auto 11mm;background-position:right 12mm;}
@bottom-left{content:"__PIE__";font:400 8pt Rubik;color:__FG3__;white-space:nowrap;}
@bottom-right{content:counter(page) " / " counter(pages);font:500 8pt Rubik;color:__FG2__;}}
@page portada{margin:0;@top-right{content:none;background:none;}@bottom-left{content:none;}@bottom-right{content:none;}}
@media screen{html{background:#DCD6CC;}body{width:210mm;margin:32px auto;padding:0 0 25mm;box-shadow:var(--shadow-md);}.sec,.ind{padding:12mm 25mm 0;}}
h1,h2,h3,p,ul,ol,figure,blockquote,dl,dd{margin:0;}
h1,h2,h3{font-weight:700;letter-spacing:-.012em;color:var(--fg1);break-after:avoid;break-inside:avoid;text-wrap:balance;}
.hl-red{color:var(--red);font-weight:700;}
.sec h1{font-size:27px;line-height:1.18;margin:40px 0 16px;}
.sec:first-of-type h1,.ind+.sec h1,h1.nueva{margin-top:0;}
h1.nueva,.ind,.ind+.sec{break-before:page;}
h1.num{counter-increment:sec;}
h1.num::before{content:counter(sec,decimal-leading-zero) ".";display:block;font-size:14px;font-weight:400;letter-spacing:0;color:var(--fg3);margin-bottom:6px;}
h2{font-size:18px;line-height:1.3;margin:26px 0 8px;}
h3{font-size:15px;line-height:1.35;margin:18px 0 6px;}
.sec p,.sec ul,.sec ol{margin-bottom:12px;orphans:3;widows:3;}
.sec b{font-weight:700;}
p.entrada{font-size:17px;line-height:1.5;color:var(--fg2);margin-bottom:18px;}
.sec ul,.sec ol{padding-left:22px;}
.sec li{margin-bottom:5px;padding-left:4px;}
.sec li::marker{color:var(--red);font-weight:700;}
.msj{background:var(--surface-fill);border-left:3px solid var(--red);padding:15px 20px;margin:18px 0;break-inside:avoid;}
blockquote{margin:20px 0;padding:0 0 0 20px;break-inside:avoid;}
blockquote p{font-size:17px;font-style:italic;color:var(--fg1);margin-bottom:4px;}
blockquote footer{font-size:12px;color:var(--fg2);}
.cif{display:flex;gap:14px;margin:18px 0;break-inside:avoid;}
.cif div{flex:1;background:var(--surface-fill);border-radius:10px;padding:16px 12px;text-align:center;}
.cif b{display:block;font-size:30px;line-height:1.1;letter-spacing:-.02em;}
.cif div:first-child b{color:var(--red);}
.cif span:not(.hueco){display:block;font-size:12px;line-height:1.35;color:var(--fg2);margin-top:6px;}
figure{margin:22px 0;break-inside:avoid;}
figure.t{break-inside:auto;}
figcaption{font-size:13px;font-weight:700;margin-bottom:12px;break-after:avoid;}
figcaption.fg::before{counter-increment:fig;content:"__FIG__ " counter(fig) ". ";color:var(--red);}
figcaption.tb::before{counter-increment:tab;content:"__TAB__ " counter(tab) ". ";color:var(--red);}
.sec p.fuente{font-size:11px;color:var(--fg3);margin:8px 0 0;}
table{width:100%;border-collapse:collapse;font-size:13px;line-height:1.4;}
thead{display:table-header-group;}
tr{break-inside:avoid;}
th{text-align:left;vertical-align:bottom;font-size:11px;font-weight:700;color:var(--fg2);padding:0 10px 7px 0;border-bottom:1.5px solid var(--fg1);}
td{vertical-align:top;padding:8px 10px 8px 0;border-bottom:1px solid var(--border-1);}
th.r,td.r{text-align:right;} th:last-child,td:last-child{padding-right:0;}
.ind h2{font-size:27px;margin:0 0 22px;}
.ind a{display:flex;gap:12px;color:var(--fg1);text-decoration:none;border-bottom:1px solid var(--border-1);padding:11px 0;font-weight:700;}
.ind a.n2{font-weight:400;color:var(--fg2);padding:7px 0 7px 36px;}
.ind .n{flex:none;width:24px;color:var(--red);} .ind .t{flex:1;} .ind .hl-red{color:inherit;font-weight:inherit;}
.pt{page:portada;position:relative;width:210mm;height:296.8mm;overflow:hidden;background:#fff;break-after:page;}
.pt-banda{height:125mm;background:var(--burgundy) url(__FONDO__) left center/auto 100%;}
.pt-banda img{position:absolute;left:25mm;top:16mm;width:72mm;}
.pt-c{padding:17mm 25mm 0;}
.pt .ey{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--red);margin-bottom:12px;}
.pt h1{font-size:40px;line-height:1.1;letter-spacing:-.02em;}
.pt-s{font-size:19px;line-height:1.4;color:var(--fg2);margin-top:14px;}
.pt dl{position:absolute;left:25mm;right:25mm;bottom:34mm;display:grid;grid-template-columns:1fr 1fr;gap:18px 24px;}
.pt dt{font-size:12px;font-weight:700;} .pt dd{font-size:14px;color:var(--fg2);}
.pt-copy{position:absolute;left:25mm;bottom:15mm;font-size:11px;color:var(--fg3);}
"""


def documento(titulo, partes, cliente, idioma="es", css_extra=""):
    """HTML autocontenido. exportar() pone los números de página del índice."""
    t, cuerpo, entradas, n = TXT[idioma], "\n".join(partes), [], [0, 0]

    def ancla(m):
        nivel, attrs, txt = m.group(1), m.group(2), m.group(3)
        if "sec-" in attrs:
            return m.group(0)
        n[0] += 1
        num = ""
        if nivel == "1" and "num" in attrs:
            n[1] += 1
            num = f"{n[1]:02d}."
        entradas.append((f"sec-{n[0]}", nivel, num, txt))
        return f'<h{nivel}{attrs} id="sec-{n[0]}">{txt}</h{nivel}>'

    cabeza, sep, resto = cuerpo.partition("</section>")          # la portada no entra en el índice
    if 'class="pt"' not in cabeza:
        cabeza, sep, resto = "", "", cuerpo
    resto = re.sub(r"<h([12])((?: class=\"[^\"]*\")?)>(.*?)</h\1>", ancla, resto)
    filas = "".join(f'<a class="n{nv}" href="#{a}">' + (f'<span class="n">{num}</span>' if nv == "1" else "")
                    + f'<span class="t">{tx}</span><span></span></a>' for a, nv, num, tx in entradas)
    resto = resto.replace("<!--INDICE-->", f'<nav class="ind"><h2>{t["indice"]}</h2>{filas}</nav>')
    cuerpo = (cabeza + sep + resto).replace("<!--FUENTE-->", t["fuente"] + ": ")
    pie = ea_deck.TXT[idioma]["pie"].format(c=cliente).replace("\\", "\\\\").replace('"', '\\"').replace("<", "\\3C ")
    css = CSS
    for k, v in {"__LOGO__": ea_deck.PNG("logo-wordmark.png"), "__FONDO__": ea_deck.FONDO, "__PIE__": pie, "__FG2__": X.FG2,
                 "__FG3__": X.FG3, "__FIG__": t["figura"], "__TAB__": t["tabla"]}.items():
        css = css.replace(k, v)
    base = re.sub(r"@page\{[^}]*\}", "", ea_deck.CSS_BASE)        # el tamaño de slide no vale aquí
    return (f'<!doctype html>\n<html lang="{idioma}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{E(titulo)}</title>\n<style>\n{ea_deck.fuentes()}\n{ea_deck.tokens_terracotta()}\n{base}\n{X.CSS}\n{X.fuente_iconos()}\n{css}\n{css_extra}\n</style></head>\n"
            f"<body>\n{cuerpo}\n</body></html>\n")


def _imprimir(ruta_html, ruta_pdf):
    from inspeccionar_dom import CHROME
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={ruta_pdf}", pathlib.Path(ruta_html).resolve().as_uri()], check=True, capture_output=True, timeout=180)


def exportar(doc, ruta_html, ruta_pdf):
    """Escribe el HTML y el PDF. Imprime dos veces: la primera da la página de cada título y la segunda los pone en el índice."""
    from pypdf import PdfReader
    with tempfile.TemporaryDirectory() as d:
        h, p = pathlib.Path(d) / "a.html", pathlib.Path(d) / "a.pdf"
        h.write_text(doc, encoding="utf-8")
        _imprimir(h, p)
        r = PdfReader(p)
        pag = {k.lstrip("/"): r.get_destination_page_number(v) + 1 for k, v in r.named_destinations.items()}
    doc = re.sub(r'(href="#(sec-\d+)">.*?<span>)(</span></a>)', lambda m: m.group(1) + str(pag.get(m.group(2), "")) + m.group(3), doc)
    pathlib.Path(ruta_html).write_text(doc, encoding="utf-8")
    _imprimir(ruta_html, ruta_pdf)
    return len(PdfReader(ruta_pdf).pages)
