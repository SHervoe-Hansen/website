---
title: 'Short links and QR codes'
layout: 'kit'
noindex: true
sitemap:
  disable: true
lede: >-
  For posters, slides and business cards. Each code points to a short address on this site,
  which forwards to its target. If the target moves, only the forwarding changes, so printed
  codes keep working.
---

To add a short link, put `short: code` in the front matter of a page (or add an entry to
`data/shortlinks.yaml` for an address that is not a page), then run
`python3 tools/make_qr.py` to make its QR code. Use lower-case letters, digits and hyphens,
and never reuse or change a code once it has been printed. The short links work on the live
site only, not on a local preview.
