# Content model

Every content file is Markdown with YAML front matter between two `---` lines. YAML must be valid, so wrap values that contain a colon in quotes.

## Tokens in body text

Body text and front matter strings may use `{{ site.email }}`, `{{ site.phone_display }}`, `{{ site.phone_e164 }}`, `{{ site.whatsapp_url }}`, `{{ site.name }}`, `{{ site.legal_name }}`, `{{ site.url }}`. Replace them at build time with values from `site.toml`.

## Internal links

Use root relative links with a trailing slash, for example `/services/web-development/`. The build must verify that each link points to a real page.

## Common keys (all content types)

| Key | Required | Notes |
|---|---|---|
| `seo_title` | yes (not for section files) | 60 characters or fewer, includes the brand name only where it fits |
| `seo_description` | yes (not for section files) | 70 to 155 characters, reads like a human sentence |
| `updated` | yes | `YYYY-MM-DD`, used for sitemap `lastmod` and `dateModified` |
| `og_image` | no | Falls back to `build.default_og_image` |
| `noindex` | no | `true` keeps the page out of search and out of the sitemap |
| `published` | no | Default `true`. `false` skips the page entirely |

## Pages: home, about, contact, 404

```
content/<page>/index.md          SEO fields and page level settings
content/<page>/sections/NN-name.md   One file per section, sorted by filename
```

`index.md` front matter:

```yaml
---
seo_title: ...
seo_description: ...
updated: 2026-11-26
h1: Optional. If a hero section exists, its heading is the h1 and this is not needed.
schema: [Organization, WebSite]     # extra JSON-LD to emit for this page
---
```

Section front matter (all optional unless noted):

```yaml
---
type: hero                  # required: hero | text | services_grid | steps | features | faq | cta | team | logos | work_preview | contact_form | contact_details
show: true                  # false hides the section
eyebrow: Small label above the heading
heading: Section heading    # hero heading becomes the page h1
intro: One paragraph under the heading
items: []                   # list for features, faq, values and similar
primary_cta: { label: Text, href: /contact/ }
secondary_cta: { label: Text, href: /services/ }
---
Markdown body is the main text of the section.
```

Behaviour of special types:

* `services_grid`: renders every published service from `content/services/`, ordered by `order`. Ignore `items`.
* `steps`: renders `data/process.yaml`.
* `team`: renders `data/team.yaml`, skipping entries with `show: false`.
* `logos`: renders `data/clients.yaml`, only entries with `show: true`. Hide the whole section if none.
* `work_preview`: latest three published case studies. Hide the section if none.
* `faq`: renders `items` (each with `q` and `a`) and emits `FAQPage` JSON-LD. Answers are plain text or inline Markdown.
* `contact_form`: renders the form from the `fields`, `service_options` and message settings in the section file.

## Services: `content/services/<slug>.md`

```yaml
---
title: Website Development              # h1 and menu label
short: One line used on cards and in menus
order: 1                                # menu and grid order
icon: globe                             # name of an svg in static/images/icons/
seo_title: ...
seo_description: ...
updated: 2026-11-26
audience: [clinics, schools, travel agencies]   # shown as a "Who this suits" list
includes:                               # shown as a "What is included" list
  - ...
related: [ecommerce-development, branding-design]   # slugs, 2 or 3 of them
faq:                                    # emits FAQPage JSON-LD
  - q: ...
    a: ...
cta_heading: Optional override for the closing call to action
---
Markdown body. Use h2 for sections. Do not repeat the title as an h1.
```

Emit `Service` JSON-LD with `provider` set to the Organization, `areaServed` set to India and Kerala, and `breadcrumb`.

## Work (case studies): `content/work/<slug>.md`

See `content/work/_template.md`. Files that start with an underscore are never built. Required keys: `title`, `client`, `sector`, `services` (list of service slugs), `summary`, `date`, `thumbnail`, `seo_title`, `seo_description`, `updated`. Optional: `url`, `results` (list of strings, only real ones), `testimonial` (`quote`, `name`, `role`, only if the client approved it), `gallery`.

## Blog: `content/blog/<slug>.md`

```yaml
---
title: Post title (the h1)
seo_title: Optional, falls back to "<title> | Deckbyte" if it fits in 60 characters
seo_description: 70 to 155 characters
description: Short summary for cards and RSS, 1 or 2 sentences
date: 2026-11-26          # publish date. Future dates stay hidden unless build.publish_future_posts is true
updated: 2026-11-26
author: Mohammed Noufal   # must match a name in data/team.yaml, or the organisation name
category: Websites        # one category per post
tags: [website cost, kerala]
thumbnail: /static/blog-thumbnails/<slug>.webp
thumbnail_alt: Describe the image for screen readers
draft: false              # true hides the post
faq: []                   # optional, same shape as services
---
Markdown body. Start with the answer or the point. Use h2 and h3, never h1.
```

Compute reading time from word count at 200 words per minute. Show the author, date, updated date (only if different), reading time, and a table of contents when there are four or more h2 headings. End each post with a related posts block (same category or shared tags, newest first, max three) and the closing call to action.

`BlogPosting` JSON-LD needs `headline`, `description`, `image`, `datePublished`, `dateModified` (both with the `+05:30` offset), `author`, `publisher` (the Organization with logo) and `mainEntityOfPage`.

## Legal: `content/legal/<slug>.md`

Keys: `title`, `seo_title`, `seo_description`, `updated`, `review_needed` (boolean). While `review_needed` is true the build prints a warning. These pages are indexable but excluded from the main navigation and shown in the footer.

## Data files

* `data/nav.yaml`: header and footer menus
* `data/process.yaml`: the six project steps used on home and about
* `data/clients.yaml`: logos or names. Every entry needs `show: true` and a note that permission is confirmed
* `data/team.yaml`: people shown on the about page. `show: false` hides an entry

## Adding something new

| I want to add | Do this |
|---|---|
| A service | Add `content/services/<slug>.md` |
| A blog post | Add `content/blog/<slug>.md` and `static/blog-thumbnails/<slug>.webp` |
| A case study | Copy `content/work/_template.md` to `content/work/<slug>.md` |
| A section on a page | Add `sections/NN-name.md` to that page folder |
| A new top level page | Add `content/<page>/index.md` and register it in `data/nav.yaml` |
