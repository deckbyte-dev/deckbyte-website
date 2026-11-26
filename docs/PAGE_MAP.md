# Page map

Every page on the site, with its sections in order. Section files live in `content/<page>/sections/` and are sorted by filename. This file is generated from the content, so check the files themselves if they ever disagree.

## Home `/`

SEO title: Web Development Company in Thrissur, Kerala | Deckbyte

| File | Type | Heading | What it shows | Status |
|---|---|---|---|---|
| 01-hero | `hero` | We build websites for businesses in Kerala and across India | Page h1, short intro and two buttons | shown |
| 02-intro | `text` | A website should bring you customers | Heading and paragraphs | shown |
| 03-services | `services_grid` | What we do | Cards for every published service, from content/services/ | shown |
| 04-process | `steps` | How a project runs | Six project steps from data/process.yaml | shown |
| 05-why | `features` | What you can expect from us (5 items) | Heading and a short list of points | shown |
| 06-work | `work_preview` | Recent work | Latest case studies from content/work/ | hidden until data exists |
| 07-clients | `logos` | Businesses we have worked with | Client logos from data/clients.yaml | hidden until data exists |
| 08-faq | `faq` | Questions we hear often (7 items) | Questions and answers, also emits FAQPage structured data | shown |
| 09-cta | `cta` | Tell us what you are building | Closing call to action band | shown |

The home page has **9 sections**. Two of them (`06-work`, `07-clients`) stay hidden until real case studies exist and client permission is confirmed, so visitors see 7 at first.

## About `/about/`

| File | Type | Heading | What it shows | Status |
|---|---|---|---|---|
| 01-story | `text` | A small team that builds things properly | Heading and paragraphs | shown |
| 02-values | `features` | How we work (4 items) | Heading and a short list of points | shown |
| 03-team | `team` | The people behind Deckbyte | People from data/team.yaml | shown |
| 04-where | `text` | Where we are | Heading and paragraphs | shown |
| 05-cta | `cta` | Want to work with us? | Closing call to action band | shown |

## Contact `/contact/`

| File | Type | Heading | What it shows | Status |
|---|---|---|---|---|
| 01-intro | `hero` | Let us talk about your project | Page h1, short intro and two buttons | shown |
| 02-form | `contact_form` | Send us a message | The enquiry form | shown |
| 03-details | `contact_details` | Reach us directly | Phone, email and location | shown |
| 04-next | `text` | What happens after you write to us | Heading and paragraphs | shown |

The form posts to the provider set in `site.toml`. Fields and the service dropdown options are defined in `content/contact/sections/02-form.md`.

## Services `/services/`

The index page (`content/services/index.md`) has a heading, an intro paragraph, a guide to where to start and a short "not sure what you need" part. Then it lists the services below.

| Order | Slug | URL | Title |
|---|---|---|---|
| 1 | `web-development` | `/services/web-development/` | Website Development |
| 2 | `ecommerce-development` | `/services/ecommerce-development/` | E-commerce Development |
| 3 | `booking-systems` | `/services/booking-systems/` | Booking and Reservation Systems |
| 4 | `branding-design` | `/services/branding-design/` | Branding and Logo Design |
| 5 | `digital-marketing` | `/services/digital-marketing/` | Digital Marketing |
| 6 | `mobile-app-development` | `/services/mobile-app-development/` | Mobile App Development |
| 7 | `custom-software` | `/services/custom-software/` | Custom Software Development |
| 8 | `hosting-domains-email` | `/services/hosting-domains-email/` | Hosting, Domains and Email |

Each service page has the same parts: title and short line, body text with h2 sections, a "who this suits" list (`audience`), a "what is included" list (`includes`), an FAQ (`faq`), two or three related services (`related`) and a closing call to action.

## Work `/work/`

Not built until at least one real case study is published. Use `content/work/_template.md`. The menu item and footer link stay hidden until then.

## Blog `/blog/`

| Date | Slug | Title | Category |
|---|---|---|---|
| 2026-11-26 | `website-cost-kerala` | How Much Does a Business Website Cost in Kerala? | Websites |
| 2026-12-03 | `shopify-woocommerce-or-custom-store` | Shopify, WooCommerce or a Custom Store: Which One Suits Your Business? | E-commerce |
| 2026-12-10 | `hotel-homestay-booking-website` | What a Good Hotel or Homestay Booking Website Needs | Booking systems |
| 2026-12-17 | `website-launch-checklist` | A Checklist to Run Before Your Website Goes Live | Websites |
| 2026-12-24 | `choosing-a-domain-name` | How to Choose a Domain Name for Your Business | Domains and hosting |
| 2026-12-31 | `website-or-instagram-page` | Do You Need a Website If You Already Have an Instagram Page? | Marketing |

The blog index lists posts newest first with a thumbnail, date, category and summary, paginated into real pages (`/blog/page/2/`). Posts dated in the future stay hidden until their date.

## Other pages

| URL | Source | Notes |
|---|---|---|
| `/privacy-policy/` | `content/legal/privacy-policy.md` | Draft, needs review before launch |
| `/terms/` | `content/legal/terms.md` | Draft, needs review before launch |
| `/404.html` | `content/404/index.md` | Not indexed, links to home, services, blog and contact |
| `/contact/thanks/` | Generated | Thank you page after a form submission, not indexed |

## Shared parts on every page

* Header: logo, menu from `data/nav.yaml` (Home, Services with a dropdown of all services, Work when it exists, About, Blog) and a "Get a quote" button
* Footer: short blurb, services list, company links, legal links, social links, copyright
* Floating WhatsApp button on mobile
* Breadcrumbs on every inner page
