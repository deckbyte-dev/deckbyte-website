# SEO requirements

Technical SEO that must ship with the first release. The copy already follows the on page rules.

## Search targets

| Page | Main phrase | Support phrases |
|---|---|---|
| Home | web development company Thrissur | web design Kerala, website developers Kodungallur |
| Website development | website development Thrissur | business website Kerala, website design Kochi |
| E-commerce | e-commerce website development Kerala | online store for small business India, Shopify developer Kerala |
| Booking systems | hotel booking website Kerala | homestay booking website, booking engine integration |
| Branding and design | logo design Thrissur | brand identity Kerala, graphic design company Thrissur |
| Digital marketing | digital marketing Thrissur | local SEO Kerala, Google Business Profile setup |
| Mobile apps | mobile app development Kerala | Android and iOS app developers Thrissur |
| Custom software | custom software development Kerala | business software, management system development |
| Hosting, domains, email | website hosting Kerala | domain registration India, business email setup |

Confirm these with a keyword tool before launch and adjust the copy if a phrase has no search volume.

## Head of every page

* `<title>` from `seo_title`
* `<meta name="description">`
* `<link rel="canonical">` with the absolute URL, trailing slash
* `<meta name="robots">` only when `noindex` is set
* Open Graph: `og:title`, `og:description`, `og:url`, `og:type`, `og:site_name`, `og:image`, `og:image:width`, `og:image:height`, `og:locale` (`en_IN`)
* Twitter card: `summary_large_image`
* `<html lang="en-IN">`
* Favicon set, all already in `static/images/brand/`: `icon.svg` as the SVG favicon, `favicon.ico`, `favicon-32x32.png`, `favicon-16x16.png`, `apple-touch-icon.png`, and `site.webmanifest`
* `<meta name="theme-color">`
* Search Console verification tag when set in `site.toml`

## Structured data (generated in `build/seo.py`)

| Page | Types |
|---|---|
| Every page | `Organization` (name, url, logo, sameAs, contactPoint) and `WebSite` on the home page, `BreadcrumbList` on every inner page |
| Home | `LocalBusiness` (use `ProfessionalService`) with `address` (locality, district, region, postal code, country), `telephone`, `email`, `areaServed`, `sameAs`. Add `geo` and `openingHours` only when confirmed |
| Service | `Service` with `provider`, `areaServed`, `serviceType`, plus `FAQPage` when `faq` exists |
| Blog post | `BlogPosting` plus `FAQPage` when `faq` exists |
| Blog index | `Blog` |
| Contact | `ContactPage` |
| About | `AboutPage` |

Validate with the Schema.org validator and Google's Rich Results Test. Do not mark up content that is not visible on the page.

## Crawling and indexing

* `sitemap.xml`: every indexable page, `lastmod` from `updated` (never the build date), no `priority` or `changefreq` needed
* `robots.txt`: allow all, link to the sitemap, disallow `/contact/thanks/`
* `404.html` with `noindex`, useful links and the search phrases people may have wanted
* Redirect `www` to the apex domain with a 301
* Trailing slash everywhere, no duplicate URLs
* Blog pagination pages are real HTML pages with `rel="prev"` and `rel="next"` and self referencing canonicals. Do not paginate with JavaScript only
* Tag and category pages: include in the sitemap only when they list at least two posts

## Internal linking

* Every service page links to two or three related services and to at least one relevant blog post
* Every blog post links to the most relevant service page in the body text, once, with a descriptive anchor
* Breadcrumbs on every inner page
* Footer lists all services, which keeps them within two clicks of any page

## Images

* Always `width`, `height` and `alt`. Decorative images get `alt=""`
* WebP or AVIF for photos, SVG for logos and icons
* Hero image is not lazy loaded and is preloaded if it is an image
* Provide `srcset` for any image wider than 800 px

## Performance

* No render blocking third party CSS or fonts
* Fonts are self hosted already (`static/fonts/geist/`, variable WOFF2). Use `font-display: swap`, preload the Geist sans file, and load Geist Mono only on pages that show code
* Inline critical CSS only if it measurably helps. Otherwise one small stylesheet
* JavaScript is deferred and under 10 KB per page
* Core Web Vitals targets on mobile: LCP under 2.0 s, INP under 200 ms, CLS under 0.05

## After launch

* Add the site to Google Search Console and Bing Webmaster Tools, submit the sitemap
* Create and verify a Google Business Profile for Deckbyte. Use the same name, address and phone as the site (NAP consistency)
* Enable Cloudflare Web Analytics (cookie free, so no consent banner is needed for it)
* Track form submissions and WhatsApp clicks as events
* Review Search Console monthly: queries, pages, indexing problems
