# Terracotta documentation site

A website that explains how to use Terracotta, with live examples. React, Tailwind 4, shadcn-style components and D3.

```bash
cd site
npm install
npm run dev      # work locally
npm run build    # type check, then a static site in dist/
```

It reads the design system directly from this repository (`colors_and_type.css`, `shadcn/eav-theme.css`, `maps-brand.js`, the logo and the map geometry), so a token change appears in the next build.

| Folder | Content |
|---|---|
| `src/pages/` | One file for each section |
| `src/content/` | The text and examples of each component |
| `src/components/ui/` | Terracotta versions of the shadcn/ui components, ready to copy |
| `src/charts/` | The D3 charts |
| `src/generated/`, `public/slides/`, `public/fonts/` | Generated files: do not edit |

**After a change in `presentaciones/`,** update the generated files:

```bash
pip install fonttools brotli pillow pypdf pymupdf numpy pyyaml
npm run data                                    # element finder and icons
python3 scripts/build_data.py --slides          # also the example slides (needs Chrome, see CHROME_PATH)
```

The build uses relative paths and `#` addresses, so `dist/` works on any static host and in a subfolder. The site is not part of the Claude skill: `build_skill.py` leaves it out.
