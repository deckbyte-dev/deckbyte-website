---
type: contact_form
heading: Send us a message
submit_label: Send message
fields:
  - { name: name, label: Your name, type: text, required: true, autocomplete: name }
  - { name: email, label: Email address, type: email, required: true, autocomplete: email }
  - { name: phone, label: Phone or WhatsApp number, type: tel, required: false, autocomplete: tel, help: "Optional, but it helps if you prefer a call" }
  - { name: business, label: Business name, type: text, required: false, autocomplete: organization }
  - { name: service, label: What do you need, type: select, required: true }
  - { name: message, label: Tell us about your project, type: textarea, required: true, rows: 6, help: "What does the business do, and what should the website or app help you achieve" }
service_options:
  - Website development
  - E-commerce website or online store
  - Booking or reservation system
  - Branding and logo design
  - Digital marketing
  - Mobile app
  - Custom software
  - Hosting, domain or email
  - Something else
consent_label: I agree to be contacted about this enquiry. Details are in the privacy policy.
consent_link: /privacy-policy/
success_heading: Thank you, we have your message
success_message: We will read it and reply by email or phone. If it is urgent, message us on WhatsApp.
error_message: Something went wrong and your message was not sent. Please try again, or message us on WhatsApp.
---
