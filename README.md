# Stefan Hervø-Hansen · pH & Assembly Subgroup

Website of the pH & Assembly Subgroup (Matubayasi Laboratory, The University of Osaka),
built with [Hugo](https://gohugo.io) and a small custom theme that lives in this repository.
No Hugo modules or external themes are needed.

## Run it locally

```bash
hugo server
```

Then open <http://localhost:1313>. Netlify builds the site from `main` with Hugo 0.172.4
(see `netlify.toml`).

## Where things live

| What | Where |
| --- | --- |
| Name, group, contact details, social links, research themes | `config/_default/params.yaml` |
| Navigation menu | `config/_default/menus.yaml` |
| Home page text (hero, "why pH", theme cards, join banner) | `content/_index.md` |
| Research page | `content/research/_index.md` |
| People (leader, students, alumni, host lab) | `data/people.yaml` (photos in `assets/images/people/`) |
| CV highlights (experience, education, awards) | `data/cv.yaml` |
| Software, incl. the code window and whether the repository link is shown (`public`) | `data/software.yaml` |
| News items that are not papers or talks | `data/news.yaml` |
| Contact page ("Get in touch") | `content/contact/_index.md` |
| For students, and the Japanese page | `content/students/index.md`, `content/ja/index.md` |
| Working with experimentalists | `content/research/experiments/index.md` |
| CV (built from the data files and the publication and talk pages) | `content/cv/`, `layouts/_default/cv.html` |
| Short links and QR codes (unlisted page `/kit/`) | `data/shortlinks.yaml`, `short:` in front matter, `assets/qr/` |
| Fibril titration explorer | `content/research/fibril-explorer/`, `layouts/_default/explorer.html`, `assets/js/explorer.js` |
| Old URLs that redirect, and short links (Netlify `_redirects`) | `layouts/index.redirects` |
| Publications | `content/publication/<name>/index.md` |
| Talks and posters | `content/event/<name>/index.md` |
| Writing (blog posts) | `content/post/<name>/index.md` |
| Styles and scripts | `assets/css/main.css`, `assets/js/main.js` |
| Page templates | `layouts/` |

## Common tasks

**Add a publication.** Give the script the DOI; it fills in the page and `cite.bib` from Crossref
and doi.org:

```bash
python3 tools/new_pub.py 10.1021/acs.jctc.6c01781 --folder configurational_entropy --themes methods,solvation
```

Then read the page, choose tags, and add the graphical abstract as `featured.png`. Research
themes (`themes: [ph, assembly, methods, solvation]`) drive the publication filters and the
related-paper lists on the Research page. Your own name is `admin` in `authors`, so it is
highlighted; students listed in `data/people.yaml` get a † automatically. Without the script,
`hugo new content publication/<name>` starts from a template.

**Preprints** are added the same way, with their DOI (ChemRxiv, bioRxiv, ...). They are
labelled as preprints across the site and listed in their own section of the CV, apart from
the peer-reviewed articles. When one comes out in a journal, the weekly check (see Checks)
says so; bring the page up to date with the journal DOI, which keeps its tags, themes, links
and images:

```bash
python3 tools/new_pub.py <journal DOI> --update <folder>
```

**Add a talk or poster.** Run `hugo new content event/<name>` (or copy a folder in
`content/event/`). Give it a short link with `short: <code>` and run `python3 tools/make_qr.py`
for a QR code to put on the poster; both are listed on `/kit/`. Talks that have ended move from
"Upcoming" to "Past" by themselves, even before the site is rebuilt. The summary
`'Presenting the poster: <title>'` is shown as a poster with that title; set `presentation_kind:` and
`presentation_title:` to override. `url_pdf`, `url_slides`, `url_video` and `event_url` become
buttons; `url_pdf` may also be the file name of a PDF stored in the event's own folder.

**Add a student.** Add an entry under `members` in `data/people.yaml`. A photo is optional;
without one a monogram is shown. When a student leaves, move them to `alumni` and add the
thesis title. Their papers are found by name and listed on the Group page and the CV.

**Update the CV.** `/cv/` is built from `data/cv.yaml`, `data/people.yaml`, `data/software.yaml`
and the publication and talk pages, so it updates itself. Open it in a browser and use "Print or
save as PDF". Add your researchmap address to `researchmap:` in `config/_default/params.yaml`.

**Add news.** Papers, talks and posts appear in the home page's "Latest" list automatically.
Add anything else (new members, grants, awards) to `data/news.yaml`.

## Checks

`.github/workflows/site-checks.yml` builds the site on every push and runs the checks below.
Once a week it also compares the publications with Crossref, looks in Crossref for new
publications of yours, and looks for broken external links. GitHub e-mails you when a run
fails. To run the checks yourself:

```bash
hugo --gc --minify -d public && python3 tools/check_site.py public   # links, redirects, abstracts
python3 tools/check_pubs.py                                          # publications against Crossref
python3 tools/find_new_pubs.py                                       # new publications in Crossref
```

`check_pubs.py` reports, for example, a wrong journal or author, or a paper that has been given
its volume and pages since it went online. Set `CROSSREF_MAILTO` to your address to use
Crossref's faster pool. `find_new_pubs.py` lists works in Crossref that carry your ORCID iD or
your name and are not on the site yet: add one with `new_pub.py`, or add its DOI to
`tools/ignored_dois.txt` to leave it off the site. It also reports preprints on the site that
have come out in a journal or have a newer version, with the `new_pub.py --update` command to
run. The scripts need only Python 3.

## The fibril explorer

`/research/fibril-explorer/` shows the glutamate titration of the insulin fibrils, from the
published simulations in [Insulin_CpHMD](https://github.com/SHervoe-Hansen/Insulin_CpHMD). The
page reads one small file, `assets/data/insulin-glu.json` (about 20 KB), which is written by:

```bash
python3 tools/make_explorer_data.py /path/to/Insulin_CpHMD
```

That script reads only the small analysis files, so a sparse checkout is enough (the command is
in the script's own help). Re-run it after adding simulations; the drawing code is in
`assets/js/explorer.js` and needs no library.

## Figures and icon

The hero titration plot, the pH-REMD diagram and the ΔG(pH) figure are inline SVGs in
`layouts/partials/figures/`. They are schematic (Henderson–Hasselbalch sums, not data) and are
generated by `tools/make_figures.py`:

```bash
python3 tools/make_figures.py layouts/partials/figures
```

The PNG app icon (`assets/images/icon.png`) is drawn by `tools/make_icon.py`; the SVG favicon is
`static/favicon.svg`.

The PRIME animation on the Software page (`assets/media/prime/`) is copied from the
`Animations` folder of the PRIME repository. QR codes are made by `tools/make_qr.py` with a
small encoder in `tools/qrcode_min.py` (after Project Nayuki's library, MIT licence). From Hugo
0.141 on, Hugo's own `images.QR` could replace it.

## Licence

The code (theme, scripts, templates) is MIT; the content (text, figures, data) is
CC BY-NC-ND 4.0, with exceptions for publisher figures and co-authored material.
See [LICENSE.md](LICENSE.md).
