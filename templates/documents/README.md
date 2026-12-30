# Document templates

Word, Google Docs, PowerPoint, Google Slides and A4 reports, on the Terracotta brand. Every template comes in Spanish (`es`) and English (`en`).

| You need | Use | How |
|---|---|---|
| A document in **Word** | `terracotta-word-es.dotx` · `-en.dotx` | Double-click it: Word opens a new document based on the template. |
| A document in **Google Docs** | `terracotta-word-es.docx` · `-en.docx` | Upload it to Drive, then **Open with > Google Docs**. |
| Slides in **PowerPoint** | `terracotta-powerpoint-es.potx` · `-en.potx` | Double-click it: PowerPoint opens a new presentation. |
| Slides in **Google Slides** | `terracotta-powerpoint-es.pptx` · `-en.pptx` | Upload it to Drive, then **Open with > Google Slides**. |
| An **A4 report in PDF**, with Terracotta charts | `presentaciones/ea_informe.py` | A Python script. `terracotta-a4-es.pdf` is the sample; `build_a4.py` is the script that makes it. |

**Which one?** If other people will edit it, Word or Google Docs. If it is a finished report with charts and maps, A4. For decks, the HTML system in `presentaciones/` is still the first choice, because it has all the visual pieces; use PowerPoint when the client asks for a file they can edit.

## Typeface

Rubik is the only family. Google Docs and Slides already have it. The Word files carry it inside. PowerPoint does not: install the four files in `fonts/` (SIL Open Font License), or the text falls back to another typeface.

## Rules inside the templates

- **Titles are conclusions**, bold, with one fragment in red: style **Terracotta Red** in Word, theme colour *Accent 1* in PowerPoint. Never red in body text. This is the rule for decks and reports in `presentaciones/`, not the one for apps.
- **Support blocks are grey** (`--surface-fill`) with a red edge, never cream.
- **Charts:** grey, with the focus in red. The Office theme carries the palette, so a chart with several categories takes the red ramp by itself. For a single series, set it to *Accent 5* and colour the focus with *Accent 1*.
- **Missing data** goes in the yellow marker (**Terracotta Pending**). None can remain when you deliver.
- **The client's name** goes on the cover and in the footer. In PowerPoint the footer is edited once: **View > Slide Master**.
- All figures in the samples are invented. Do not commit documents with client names or data: this repository is public.

## What is inside

**Word and Google Docs:** cover, contents, numbered headings, lead paragraph, key message, figures row, lists, chart, tables with captions and sources, quote, next steps, and a how-to page to delete before delivery.

**PowerPoint and Google Slides:** eight layouts (cover, agenda, section, title and content, two columns, chart and reading, title only, closing), on the same canvas and positions as `ea_deck.py`. The chart is native and its data can be edited.

**A4:** cover, contents with page numbers, header, footer and all the text pieces. Any piece of `ea_elementos` up to 604 px wide goes inside `figura()`. Needs Chrome 131 or later.

## Rebuild

Colours are read from `colors_and_type.css`, and sample text from `content.py`. After changing either of them:

```bash
pip install python-docx python-pptx pypdf numpy pillow
python3 templates/documents/build.py
python3 build_skill.py
```

Do not edit the Word and PowerPoint files by hand: the next build overwrites them.
