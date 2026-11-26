# Assets

## Already in the repo

Made from the owner's logo file (`Logo_Final.pdf`), see `docs/BRAND.md`.

| What | Where |
|---|---|
| Logo, icon, favicon set, app icons, web manifest | `static/images/brand/` |
| Service, interface and social icons (SVG) | `static/images/icons/` |
| Default social sharing image, 1200 x 630 | `static/images/og/default.png` |
| Social profile pictures, 1080 x 1080 | `static/images/social/` |
| Geist and Geist Mono, variable, WOFF2 and TTF | `static/fonts/geist/` |

## Still needed

### Blog thumbnails (1200 x 630, WebP)

Brand style illustrations that match each alt text are in place (`python scripts/make_thumbnails.py`). Replace any of them with a real photo using the same file name, and delete or remake the `-640.webp` copy beside it.

* `static/blog-thumbnails/website-cost-kerala.webp`
* `static/blog-thumbnails/shopify-woocommerce-or-custom-store.webp`
* `static/blog-thumbnails/hotel-homestay-booking-website.webp`
* `static/blog-thumbnails/website-launch-checklist.webp`
* `static/blog-thumbnails/choosing-a-domain-name.webp`
* `static/blog-thumbnails/website-or-instagram-page.webp`

### Page specific social images (optional, 1200 x 630)

The default image is used until these exist. Add `static/images/og/<page-or-service-slug>.png` and point `og_image` at it in the front matter.

### People

* `static/images/team/<slug>.webp`, square, at least 600 x 600, one per person shown on the about page

### Optional but valuable

* A real photo of the team or the workspace for the about page
* Screenshots of finished projects, once clients allow it, for `content/work/`

## Notes

* Geist has the rupee sign but no Malayalam glyphs. If Malayalam text is ever added, include a Malayalam font such as Noto Sans Malayalam as a fallback and declare `lang="ml"` on that text.
* Client logos (`static/images/clients/`) are not provided and must only be added with each client's permission.
