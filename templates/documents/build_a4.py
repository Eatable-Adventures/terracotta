"""Builds the sample A4 report (HTML and PDF) with presentaciones/ea_informe.py."""
import pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "presentaciones"))
import ea_elementos as X  # noqa: E402
import ea_informe as I  # noqa: E402
from content import REPORT  # noqa: E402


def chart(c, width=I.ANCHO):
    return X.barras_ranking(c["opts"], destacado=c["opts"][2][0], W=width, alto=22, sep=14)


def build(lang):
    c = REPORT[lang]
    parts = [
        I.portada(c["kind"], c["title"], c["subtitle"], c["client_ph"], c["team"], c["date"], idioma=lang),
        I.indice(),
        I.seccion(c["s1"], I.entrada(c["s1_lead"]), I.mensaje(c["s1_msg"]), I.cifras(c["kpis"]), I.lista(c["s1_list"])),
        I.seccion(c["s2"], I.parrafo(c["s2_p"]), I.apartado(c["s2_h"]), I.lista(c["s2_steps"], ordenada=True),
                  I.apartado(c["s2_h2"]), I.parrafo(c["s2_p2"])),
        I.seccion(c["s3"], I.parrafo(c["s3_p"]), I.figura(chart(c), c["fig"], c["fig_src"]), I.apartado(c["s3_h"]),
                  I.tabla(c["tab_head"], c["tab_rows"], c["tab"], c["tab_src"], anchos=[20, 48, 16, 16], derecha=(2, 3)),
                  I.cita(c["quote"], c["quote_by"])),
        I.seccion(c["s4"], I.parrafo(c["s4_p"]), I.tabla(c["next_head"], c["next_rows"], c["next"], anchos=[48, 30, 22]), pagina_nueva=True),
    ]
    doc = I.documento(c["title"], parts, cliente=c["client_ph"], idioma=lang)
    with tempfile.TemporaryDirectory() as d:                     # the HTML is only an intermediate step here
        return I.exportar(doc, f"{d}/report.html", HERE / f"terracotta-a4-{lang}.pdf")


if __name__ == "__main__":
    for lang in REPORT:
        print(lang, build(lang), "pages")
