# Facts to confirm before launch

The copy was written from the old deckbyte.in page and from what the owner has shared. Anything below is either unknown or a promise the company has to be willing to keep. Edit the content once decided.

## Company details

- [x] **Company name.** The site uses "Deckbyte Technologies" (`legal_name` in `site.toml`), as the owner confirmed. Invoices have used "Deckbyte Digital Solutions". Keep the two consistent when the business registration is done.
- [ ] **Founders and roles.** `data/team.yaml` shows Muhammed Uvais (Managing Director) and Mohammed Noufal (Director, Product & Technology). Uvais is described as a mentalist, as the owner shared; confirm the bio wording. Still open: the name, role, bio and photo of any third founder before setting `show: true`.
- [ ] **Founding year.** Leave `founded_year` empty until confirmed.
- [ ] **Public address.** Is there a street address that can be shown publicly, or does the team work remotely? Set `show_full_address` and `street` in `site.toml`. For a Google Business Profile, an address is required, but it can be hidden for service area businesses.
- [ ] **Working hours.** Fill `contact.hours`.
- [ ] **Google Maps or Google Business Profile link.** Fill `address.map_url`.
- [ ] **Social handles.** Confirm the Instagram and X handles. The old Dribbble link was mistyped, so confirm or leave empty. Confirm the GitHub organisation name and that it is public.
- [ ] **GST.** Not mentioned anywhere in the copy. If GST registration happens, add a line to the footer and the terms.

## Services

- [ ] **Which services to publish.** Eight service pages are written: website development, e-commerce, booking systems, branding and design, digital marketing, mobile apps, custom software, hosting domains and email. Set `published: false` in the front matter of any the team cannot deliver yet.
- [ ] **Mobile apps and custom software.** The old site did not list them. Confirm the team is ready to take these on, and what kind of apps and software it has actually built.
- [ ] **Booking engines.** The old site said it integrates with eZee and Djubo. Confirm that is accurate.
- [ ] **Shopify.** The old site mentioned Shopify storefronts. Confirm which platforms the team really builds on (Shopify, WooCommerce, custom).
- [ ] **Hosting.** The old site claimed 99.9% uptime. That claim is not in the new copy. Only add an uptime figure if the hosting provider guarantees it in writing.

## Promises written into the copy

These are policies, not facts. Keep them only if Deckbyte will honour them.

- [ ] Domain, hosting account, code and content are registered in the client's name
- [ ] Fixed written quote after a short call, with a written scope
- [ ] The first conversation is free
- [ ] Typical timelines: simple business site 2 to 4 weeks, online store or booking system 6 to 10 weeks
- [ ] A short support period after launch, and optional monthly care plans (the copy does not give a length or a price)
- [ ] Clients can edit their own text and photos if they want to
- [ ] Sites are designed per client, not dropped into a purchased theme (web development page)
- [ ] The team builds Shopify stores and custom stores (e-commerce page and the Shopify post). WooCommerce is only discussed, not offered
- [ ] The custom software page lists the kinds of systems "we usually build". Trim the list to what the team has actually built or is ready to build
- [ ] Mobile app first version timeline of two to four months
- [ ] Ownership of source code passes to the client unless agreed otherwise (custom software page)
- [ ] Monitoring and backups are part of hosting (hosting page)
- [ ] Enquiry data is kept for up to two years and requests are answered within 30 days (privacy policy)
- [ ] Courts at Thrissur have jurisdiction (terms)

## Blog

- [ ] All six posts are credited to Mohammed Noufal. Change `author` if someone else will be the author, and add that person to `data/team.yaml`.
- [ ] The posts are dated one week apart, from 2026-11-26 to 2026-12-31, so they go live gradually if future posts are hidden at build time. Change the dates to match the real publishing plan.
- [ ] Read each post once and add anything from real project experience. Real examples make the posts stronger, but only add what actually happened.

## Clients and work

- [ ] **Client logos.** `data/clients.yaml` lists the nine names from the old page, all set to `show: false`. Show a logo only with written permission from that client. In particular, confirm the Verizon logo. Using a large company's logo without a real engagement can cause legal trouble. Several logo file names on the old page also did not match their labels.
- [ ] **Case studies.** None are written, and none are invented. Write the first one from a real project using `content/work/_template.md`. Until then the Work page and menu item stay hidden.
- [ ] **Testimonials.** None are included. Add only real, approved quotes.

## Legal pages

- [ ] Have a lawyer or a qualified adviser read `privacy-policy.md` and `terms.md` before launch. They are sensible drafts based on how this site works, not legal advice. Check the data protection wording against the Digital Personal Data Protection Act, 2023, the form provider chosen, and the jurisdiction clause.
- [ ] Set `review_needed: false` in both files when done.

## Tools and accounts

- [ ] Form provider account and endpoint (`[form]` in `site.toml`)
- [ ] Cloudflare Web Analytics token
- [ ] Google Search Console verification tag
- [ ] Who receives form emails and WhatsApp messages, and who replies within what time. The copy does not promise a reply time, so decide one before adding it.
