# Design

Built on 26 November 2026 from the owner's direction: a premium, original site with high quality animation, informed by award winning work on awwwards.com.

## Idea

The logo is a small square (a byte) and a larger L with a cut corner. The whole site is built from those two shapes.

* Black stage, crimson `#CC0E4E` as the only signal colour, one light band for reading heavy lists
* Geist only, very large headings with tight spacing
* Sharp corners, with the 45 degree cut from the logo on buttons, tiles, images and portraits
* Small square "bytes" for labels, progress, the cursor and background grids

## Motion

| Where | What happens |
|---|---|
| First visit to the home page | The two logo shapes snap together, then a curtain lifts |
| Home hero | The mark as a lacquered 3D object (WebGL). It assembles, follows the pointer and turns as you scroll |
| Headings | Words rise into place one by one |
| Story paragraphs | Text brightens as you read |
| Services | Rows fill with crimson, a tile with the service icon follows the pointer |
| Process | Six cards stack like a deck, a large counter keeps your place |
| Features | Small moving diagrams, one per point, with a light that follows the pointer |
| Buttons | Label rolls, arrow swaps, slight pull towards the pointer |
| Page changes | A diagonal wipe, using the CSS View Transitions API |
| Footer | The giant wordmark rises letter by letter, live time in Kodungallur |

`prefers-reduced-motion` turns movement off. Touch devices get no cursor or pointer effects. Without JavaScript all text is visible and the menu is a plain list. Without WebGL the flat logo is shown.

## Where to change things

* Colour, type scale, spacing, easing: `static/css/tokens.css`
* Buttons, header, footer: `static/css/components.css`
* Page layouts: `static/css/pages.css`
* Scroll and pointer effects: `static/js/motion.js`
* 3D mark: `static/js/hero.js`

No animation library is used, so the home page stays far inside the 100 KB budget.

## Reference sites

Found through awwwards.com categories (agencies, portfolios, architecture, fashion, technology and others) and opened in a browser. Most were reviewed from their first screen, a few were also scrolled. Nothing was copied: these informed general patterns only.

| Site | Pattern noted |
|---|---|
| lamalama.com | Large statement text, work listed as full width rows |
| phantom.land | Dark gallery grid |
| metalab.com | One 3D object behind an oversized headline |
| fiddle.digital | Modular header blocks |
| leeroy.ca | Calm centred editorial type |
| madebynull.com | A single geometric object, local time in the corner |
| localstudio.fr | Object based loading moment |
| studioplato.co | Full screen imagery with quiet labels |
| unanimstudio.com | Giant wordmark on the edge of the screen, strict grid |
| studioloum.com | Dense, ordered project grid |
| weflash.studio | Huge stacked headline with a 3D object |
| becomes.co | One sentence hero with a layered shape |
| bambukstudio.com | Full screen organic motion |
| two26.studio | Strong single colour identity |
| torquestudio.es | Brand letter as a 3D hero object |
| fojcikdominik.com | Grid treatment over a portrait |
| elliott.mangham.dev | Dense information in small type |
| jesperlandberg.com | Curved project carousel |
| danielneath.com | Small details with character |
| prichard.hu | Dark developer portfolio with gradient type |
| noth.in | Wordmark loading sequence |
| santalarch.com | Full width wordmark, generous space |
| zzdp.nl | One bold colour with a giant logo |
| agrumeafarm.it | Floating products and playful rotation |
| wearebulletproof.com | Immersive full screen headline |
| preymaker.com | Monochrome 3D art direction |
| polpharmabiologics.com | Glass shapes, serif contrast, clear pill navigation |
| count.co | Direct headline with floating proof cards |
| deltacafes.com | Photo led storytelling |
| thebemagugu.com | Editorial full bleed imagery |
| spykercars.com | Restrained luxury pacing |
| huxleysaga.com | Wordmark as the layout |
| neuroformtech.com | Technical interface styling |
| caffe.design | Explorable 3D room |
| mayakhalil.com | Shader background with numbered sections |
| labs.noomoagency.com | Designed loading progress |
