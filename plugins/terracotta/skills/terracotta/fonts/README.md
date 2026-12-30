# Fonts

Terracotta uses one type family: **Rubik**, in weights 300, 400, 500, 700 and 800, plus italics. There is no secondary typeface.

- **Apps and web pages:** `../colors_and_type.css` loads Rubik from Google Fonts, so this folder holds no font files. In a Next.js app, `next/font` also works.
- **Decks and reports:** `../presentaciones/assets/fonts/rubik-latin.woff2` is embedded in every deck, so they work offline.
- **Code and tabular data:** the system monospace font (`--font-mono`) is a functional fallback, not a brand face.
- **Icons:** Google Material Symbols (Outlined, weight 300).

## Going offline

To use Rubik without Google Fonts, replace the `@import` in `colors_and_type.css` with:

```css
@font-face {
  font-family: 'Rubik';
  src: url('presentaciones/assets/fonts/rubik-latin.woff2') format('woff2');
  font-weight: 300 800;
  font-style: normal;
}
```

This file covers Latin characters in upright styles. Italics need their own file from Google Fonts. Rubik is open source (SIL OFL).
