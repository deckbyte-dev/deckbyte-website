# Brand

Taken from the owner's logo file (`Logo_Final.pdf`, made in Adobe Illustrator). Nothing here is a design decision beyond what that file shows. How the brand is used on the site is up to the owner and will be described in the conversation.

## Company name

Deckbyte Technologies. The short name used in the logo, headings and copy is **Deckbyte**.

## Logo

The mark is a small square next to a larger L shape with a cut corner. The wordmark is DECKBYTE in capital letters beside it. The mark is always crimson. The letters are white on a dark background and black on a light one.

## Colour

| Name | Hex | RGB |
|---|---|---|
| Crimson | `#CC0E4E` | 204, 14, 78 |
| Black | `#000000` | 0, 0, 0 |
| White | `#FFFFFF` | 255, 255, 255 |

## Files in `static/images/brand/`

| File | Use |
|---|---|
| `logo.svg`, `logo.png` | Mark in crimson, wordmark in black. For light backgrounds |
| `logo-white.svg`, `logo-white.png` | Mark in crimson, wordmark in white. For dark backgrounds |
| `logo-black.svg` | One colour, all black |
| `logo-mono-white.svg` | One colour, all white |
| `icon.svg` | The mark alone, crimson. Also the SVG favicon |
| `icon-white.svg`, `icon-black.svg` | The mark alone in one colour |
| `favicon.ico` | 16, 32 and 48 px, for `/favicon.ico` |
| `favicon-16x16.png`, `favicon-32x32.png`, `favicon-48x48.png` | PNG favicons |
| `apple-touch-icon.png` | 180 x 180, mark on white, for iOS home screens |
| `icon-192.png`, `icon-512.png` | Transparent app icons |
| `icon-maskable-512.png` | Mark on black with a safe zone, for Android |
| `site.webmanifest` | Web app manifest, links the icons above |
| `source/Logo_Final.pdf` | The original file from the owner. Everything above was made from it |

Other brand files:

* `static/images/og/default.png`: 1200 x 630, white wordmark centred on black
* `static/images/social/profile-black-1080.png` and `profile-white-1080.png`: square profile pictures for Instagram, X, LinkedIn and WhatsApp

## Typeface

Geist for text and Geist Mono for code, both by Vercel under the SIL Open Font License. Files are in `static/fonts/geist/`:

* `Geist-Variable.woff2` and `.ttf`: weights 100 to 900 in one file
* `GeistMono-Variable.woff2` and `.ttf`
* `OFL-LICENSE.txt`

Suggested `@font-face` (adjust the path to match where the CSS is served from):

```css
@font-face {
  font-family: "Geist";
  src: url("/static/fonts/geist/Geist-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: "Geist Mono";
  src: url("/static/fonts/geist/GeistMono-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-style: normal;
  font-display: swap;
}
```

Geist includes the rupee sign. It does not include Malayalam, so any Malayalam text needs a fallback font.

## Icons

`static/images/icons/` holds SVGs that use `currentColor`, so they take the text colour of whatever contains them.

* Service icons, named to match the `icon` field in `content/services/*.md`: `globe`, `cart`, `calendar`, `pen-tool`, `megaphone`, `smartphone`, `code`, `server`
* Interface icons: `arrow-right`, `arrow-up-right`, `menu`, `close`, `phone`, `mail`, `map-pin`, `clock`, `check`, `chevron-down`, `plus`, `minus`, `message-circle`, `search`, `link`, `external-link`, `send`
* Social: `whatsapp`, `instagram`, `x`, `github`, `youtube`, `dribbble`, `facebook`

There is no LinkedIn icon because the icon set used no longer includes it. Add one by hand if the company page is created.

Licences are listed in `static/images/icons/LICENSES.md`.
