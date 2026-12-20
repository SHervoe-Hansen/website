---
title: ''
# The URL is /talk/<slug>/. Keep it short, e.g. icms-2026.
slug: '{{ .File.ContentBaseName | lower }}'

event: ''
event_url: ''

location: ''
address:
  city: ''
  country: ''
# The CV lists meetings in Japan as domestic. Set this for an international meeting held in Japan.
# international: true

# Talk, Poster, Talk & poster, Invited talk, Lecture ...
presentation_kind: 'Talk'
presentation_title: ''
summary: ''

# A short link for posters and slides: hervoe.dk/<short> leads to this page.
# Never reuse or change a short link once it is printed.
# short: ''

abstract: |-
  Paste the abstract here.

# Dates of the meeting (start and end); give the day of the talk in the text below.
date: '{{ now.Format "2006-01-02" }}'
date_end: '{{ now.Format "2006-01-02" }}'
all_day: true
publishDate: '{{ now.Format "2006-01-02" }}'

authors: []
tags: []
featured: false

# Featured image: add featured.jpg to this folder, then uncomment.
# image:
#   caption: ''
#   focal_point: Center

url_code: ''
# A PDF of the poster or slides in this folder, e.g. Poster_ICMS2026.pdf
url_pdf: ''
url_slides: ''
url_video: ''
---

One or two sentences about the talk: the day, the session, anything worth remembering.
