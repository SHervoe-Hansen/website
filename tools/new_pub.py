#!/usr/bin/env python3
"""Create a publication page from its DOI.

    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781
    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781 --folder configurational_entropy \\
        --themes methods,solvation --tags "Molecular dynamics, Solvation free energy"
    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781 --dry-run      # print, write nothing
    python3 tools/new_pub.py <journal DOI> --update insulin_fibril_free_energies

Title, authors, journal, dates and abstract come from Crossref; cite.bib comes from doi.org.
Both go to content/publication/<folder>/. You are matched to "admin" in the author list by
your ORCID or your family name (both read from config/_default/params.yaml). For a preprint,
the server (ChemRxiv, bioRxiv, ...) takes the place of the journal.

--update brings a page that is already on the site up to date with a DOI, typically when a
preprint has come out in a journal: title, authors, date, DOI, journal and abstract are
replaced and cite.bib is rewritten, while tags, themes, links, images and any text below the
front matter are kept. The old DOI goes to tools/ignored_dois.txt so that find_new_pubs.py
does not report it again.

Read the result before publishing: Crossref sometimes has no abstract, journals are sometimes
listed under an old name, and tags and themes are left for you to choose. Add the graphical
abstract as featured.png in the folder and uncomment the image block.
"""
import argparse
import html
import os
import re
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitelib import (IGNORE_FILE, PUB_DIR, ROOT, crossref, date_parts, doi_base, doi_bibtex,  # noqa: E402
                     fold, front_matter)

TYPES = {'journal-article': '2', 'proceedings-article': '1', 'posted-content': '3', 'report': '4',
         'book': '5', 'monograph': '5', 'book-chapter': '6', 'dissertation': '7'}
# Preprint servers by DOI prefix, for records that do not name their server
PREPRINT_SERVERS = {'10.26434': 'ChemRxiv', '10.1101': 'bioRxiv', '10.21203': 'Research Square',
                    '10.20944': 'Preprints.org'}
# What --update takes from the new DOI; everything else on the page is kept
UPDATED_KEYS = ('title', 'authors', 'date', 'doi', 'publication_types', 'publication', 'publication_short',
                'abstract')


def site_author():
    params = open(os.path.join(ROOT, 'config', '_default', 'params.yaml'), encoding='utf-8').read()
    name = re.search(r"^author:\s*\n\s+name:\s*['\"]?([^'\"\n]+)", params, re.M).group(1).strip()
    orcid = re.search(r'orcid\.org/(\d{4}-\d{4}-\d{4}-\d{3}[\dX])', params)
    return name, orcid.group(1) if orcid else ''


def jats_to_html(text):
    """Crossref abstracts are JATS XML; keep paragraphs, italics, sub- and superscripts."""
    text = re.sub(r'<jats:title>.*?</jats:title>', '', text or '', flags=re.S)
    for tag, new in (('italic', 'i'), ('bold', 'b'), ('sub', 'sub'), ('sup', 'sup')):
        text = re.sub(rf'<(/?)jats:{tag}[^>]*>', rf'<\1{new}>', text)
    text = re.sub(r'</jats:p>\s*', '\n\n', text)
    text = re.sub(r'<(?!/?(?:i|b|sub|sup)>)[^>]+>', '', text)
    paragraphs = [' '.join(p.split()) for p in html.unescape(text).split('\n\n')]
    return '\n\n'.join(p for p in paragraphs if p)


def format_bibtex(bib, key):
    """One field per line, values on one line, in the style of the other cite.bib files."""
    m = re.match(r'\s*@(\w+)\s*\{\s*[^,]*,(.*)\}\s*$', bib, re.S)
    if not m:
        return bib
    kind, body = m.group(1), m.group(2)
    fields, i = [], 0
    while i < len(body):
        f = re.compile(r'\s*,?\s*(\w+)\s*=\s*').match(body, i)
        if not f or f.end() >= len(body):
            break
        name, i = f.group(1), f.end()
        if body[i] in '{"':
            close, depth, j = ('}' if body[i] == '{' else '"'), 0, i
            while j < len(body):
                c = body[j]
                if body[i] == '{':
                    depth += c == '{'
                    depth -= c == '}'
                    if depth == 0:
                        break
                elif j > i and c == '"':
                    break
                j += 1
            value, i = '{' + ' '.join(body[i + 1:j].split()) + '}', j + 1
        else:
            v = re.compile(r'[^,\s}]+').match(body, i)
            value, i = v.group(0), v.end()
            if name.lower() == 'month' and value.isalpha():
                value = value.lower()[:3]   # the BibTeX macros are jan, feb, ...; Crossref sometimes gives July
        fields.append(f'  {name} = {value}')
    return f'@{kind}{{{key},\n' + ',\n'.join(fields) + '\n}'


def journal_abbreviations():
    """Journal name -> short name, from the publications already on the site."""
    out = {}
    for name in os.listdir(PUB_DIR):
        path = os.path.join(PUB_DIR, name, 'index.md')
        if os.path.exists(path):
            fm, _ = front_matter(path)
            full = re.search(r'^publication:\s*In \*(.+)\*\s*$', fm, re.M)
            short = re.search(r'^publication_short:\s*In \*(.+)\*\s*$', fm, re.M)
            if full and short:
                out[full.group(1)] = short.group(1)
    return out


def quote(text):
    return "'" + text.replace("'", "''") + "'"


def block(text, indent='  ', width=96):
    """A YAML literal block, wrapped, paragraphs kept."""
    out = []
    for para in text.split('\n\n'):
        out.append(textwrap.fill(para, width=width, initial_indent=indent, subsequent_indent=indent,
                                 break_long_words=False, break_on_hyphens=False))
    return ('\n' + indent.rstrip() + '\n').join(out)


def venue(rec, doi):
    """The journal, or for a preprint the server it was posted on."""
    name = ' '.join(html.unescape((rec.get('container-title') or [''])[0]).split())
    if name or rec.get('type') != 'posted-content':
        return name
    institution = ((rec.get('institution') or [{}])[0] or {}).get('name', '')
    return institution or PREPRINT_SERVERS.get(doi.split('/')[0], '') or rec.get('publisher', '')


def bib_key(family, year):
    """'Hervø-Hansen', '2026' -> 'HervoeHansen2026'."""
    for a, b in (('ø', 'oe'), ('Ø', 'Oe'), ('æ', 'ae'), ('Æ', 'Ae'), ('å', 'aa'), ('Å', 'Aa')):
        family = family.replace(a, b)
    return (''.join(fold(p).capitalize() for p in re.split(r'[-\s]+', family)) or 'Paper') + year


def unique_key(key, own=None):
    """The BibTeX key, with b, c, ... added when another cite.bib on the site (not own's) uses it."""
    taken = set()
    for name in os.listdir(PUB_DIR):
        path = os.path.join(PUB_DIR, name, 'cite.bib')
        if name != own and os.path.exists(path):
            m = re.match(r'\s*@\w+\s*\{\s*([^,\s]+)', open(path, encoding='utf-8').read())
            if m:
                taken.add(m.group(1))
    for suffix in [''] + list('bcdefghijklmnopqrstuvwxyz'):
        if key + suffix not in taken:
            return key + suffix
    return key


def make_page(doi, rec, themes=(), tags=(), own=None):
    """index.md and cite.bib for a DOI, from its Crossref record, and a folder name for them.
    own is the folder of the page being updated, whose BibTeX key may be reused."""
    me_name, me_orcid = site_author()
    me_family = fold(me_name.split()[-1])

    authors = []
    for a in rec.get('author', []):
        orcid = (a.get('ORCID') or '').rsplit('/', 1)[-1]
        family, given = a.get('family', ''), a.get('given', '')
        if (me_orcid and orcid == me_orcid) or (family and fold(family) == me_family):
            authors.append('admin')
        else:
            authors.append(' '.join(x for x in (given, family) if x) or a.get('name', ''))
    if 'admin' not in authors:
        print(f'Note: {me_name} was not found among the authors.', file=sys.stderr)

    title = ' '.join(html.unescape((rec.get('title') or [''])[0]).split())
    journal = venue(rec, doi)
    short = ' '.join(html.unescape((rec.get('short-container-title') or [''])[0]).split())
    short = short or journal_abbreviations().get(journal, journal)
    online = date_parts(rec, 'published-online', 'published-print', 'posted', 'issued')
    year = online[:4]
    abstract = jats_to_html(rec.get('abstract', ''))
    pub_type = TYPES.get(rec.get('type', ''), '0')

    first = (rec.get('author') or [{}])[0]
    folder = f"{fold(first.get('family', '') or 'paper')}_{year}"
    bib = format_bibtex(doi_bibtex(doi), unique_key(bib_key(first.get('family', ''), year), own))
    if pub_type == '3' and journal and not re.search(r'^\s*journal\s*=', bib, re.M):
        # Crossref gives a preprint no journal; name the server, as citations of preprints do
        bib = re.sub(r'^(\s*title\s*=.*,)$', lambda m: f'{m.group(1)}\n  journal = {{{journal}}},', bib,
                     count=1, flags=re.M)

    lines = ['---', f'title: {quote(title)}', '',
             '# Authors. "admin" is the site owner and is highlighted in author lists.', 'authors:']
    lines += [f'  - {a}' for a in authors]
    lines += ['', f"date: '{online}'", f"doi: '{doi}'", '',
              '# Schedule page publish date (NOT publication\'s date).', f"publishDate: '{online}'", '',
              '# Publication type.',
              '# Legend: 0 = Uncategorized; 1 = Conference paper; 2 = Journal article;',
              '# 3 = Preprint / Working Paper; 4 = Report; 5 = Book; 6 = Book section;',
              '# 7 = Thesis; 8 = Patent', f"publication_types: ['{pub_type}']", '',
              '# Publication name and optional abbreviated publication name.',
              f'publication: In *{journal}*', f'publication_short: In *{short}*', '']
    if abstract:
        lines += ['abstract: |-', block(abstract), '']
    else:
        lines += ["# Crossref has no abstract for this paper: paste it here.", "abstract: ''", '']
    lines += [f"tags: [{', '.join(tags)}]",
              '# Research themes (see `themes` in config/_default/params.yaml)',
              f"themes: [{', '.join(themes)}]", '', 'featured: false', '']
    lines += [f"{k}: ''" for k in ('url_pdf', 'url_code', 'url_dataset', 'url_poster', 'url_project',
                                    'url_slides', 'url_source', 'url_video')]
    lines += ['', '# Featured image: add the graphical abstract as featured.png in this folder, then uncomment.',
              '# image:', f"#   caption: 'Image credit: [**{short}**](https://doi.org/{doi})'",
              "#   focal_point: ''", '#   preview_only: false', '---', '']
    return folder, '\n'.join(lines), bib


def key_spans(fm):
    """Where each top-level key of YAML front matter starts and ends, its value included."""
    spans, key, start, pos = {}, None, 0, 0
    for line in fm.splitlines(keepends=True):
        if line.strip() and not line[0].isspace():
            if key:
                spans[key] = (start, pos)
            m = re.match(r'([A-Za-z_][\w-]*):', line)
            key, start = (m.group(1) if m else None), pos
        pos += len(line)
    if key:
        spans[key] = (start, pos)
    return spans


def add_ignored(doi, note):
    text = open(IGNORE_FILE, encoding='utf-8').read() if os.path.exists(IGNORE_FILE) else ''
    if text and not text.endswith('\n'):
        text += '\n'
    open(IGNORE_FILE, 'w', encoding='utf-8').write(f'{text}{doi}  # {note}\n')


def update_page(doi, rec, folder, dry_run):
    """Bring a page that is on the site up to date with a DOI (see --update)."""
    path = os.path.join(PUB_DIR, folder, 'index.md')
    if not os.path.exists(path):
        sys.exit(f'content/publication/{folder}/index.md does not exist')
    fm, body = front_matter(path)
    old_fm = fm
    m = re.search(r"^doi:\s*['\"]?([^'\"\s]+)", fm, re.M)
    old_doi = m.group(1) if m else ''

    _, index, bib = make_page(doi, rec, own=folder)
    fresh = re.match(r'---\s*\n(.*?)\n---', index, re.S).group(1)
    old, new = key_spans(fm), key_spans(fresh)
    # Keep the abstract on the page when Crossref has none
    keys = [k for k in UPDATED_KEYS if k in new and (k != 'abstract' or rec.get('abstract'))]
    changed, authors = [], None
    for key in sorted((k for k in keys if k in old), key=lambda k: old[k][0], reverse=True):
        (s, e), (ns, ne) = old[key], new[key]
        before = fm[s:e]
        after = fresh[ns:ne].rstrip() + before[len(before.rstrip()):]
        if after != before:
            fm = fm[:s] + after + fm[e:]
            changed.insert(0, key)
            if key == 'authors':
                authors = [re.findall(r'^\s+-\s*(.+?)\s*$', t, re.M) for t in (before, after)]
    # The image caption this script writes credits the journal: point it at the new one
    image = key_spans(fm).get('image')
    if image and old_doi:
        shorts = [re.search(r'^publication_short:\s*In \*(.+)\*\s*$', t, re.M) for t in (old_fm, fresh)]
        caption = fm[image[0]:image[1]].replace(f'(https://doi.org/{old_doi})', f'(https://doi.org/{doi})')
        if all(shorts):
            caption = caption.replace(f'[**{shorts[0].group(1)}**]', f'[**{shorts[1].group(1)}**]')
        fm = fm[:image[0]] + caption + fm[image[1]:]
    text = f'---\n{fm}\n---\n{body}'

    if dry_run:
        print(f'# content/publication/{folder}/index.md\n{text}\n# content/publication/{folder}/cite.bib\n{bib}')
        return
    open(path, 'w', encoding='utf-8').write(text)
    open(os.path.join(PUB_DIR, folder, 'cite.bib'), 'w', encoding='utf-8').write(bib + '\n')
    print(f"Updated content/publication/{folder}/ to {doi}: {', '.join(changed) or 'no changes'}, and cite.bib.")
    for key in keys:
        if key not in old:
            print(f'Note: the page has no {key}: field; add it by hand.')
    if authors:
        print(f"The authors changed; check student names and author notes.\n  before: {', '.join(authors[0])}"
              f"\n  after:  {', '.join(authors[1])}")
    if old_doi and doi_base(old_doi.lower()) != doi_base(doi.lower()):
        add_ignored(old_doi, f'replaced by {doi} on content/publication/{folder}/')
        print(f'{old_doi} is now in tools/ignored_dois.txt, so it is not reported as new.')
    print('Check that the rest of the page still fits: tags, links and any text below the front matter.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('doi')
    ap.add_argument('--folder', help='folder name in content/publication (default: firstauthor_year)')
    ap.add_argument('--themes', default='', help='comma-separated theme ids, e.g. ph,assembly')
    ap.add_argument('--tags', default='', help='comma-separated tags')
    ap.add_argument('--update', metavar='FOLDER',
                    help='bring the page in content/publication/FOLDER/ up to date with this DOI instead of '
                         'making a new page, e.g. when a preprint has come out in a journal')
    ap.add_argument('--dry-run', action='store_true', help='print the files instead of writing them')
    args = ap.parse_args()

    doi = re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', args.doi.strip(), flags=re.I)

    # Already on the site (on another page than the one being updated)?
    for name in sorted(os.listdir(PUB_DIR)):
        path = os.path.join(PUB_DIR, name, 'index.md')
        if os.path.exists(path) and name != args.update:
            fm, _ = front_matter(path)
            m = re.search(r"^doi:\s*['\"]?([^'\"\s]+)", fm, re.M)
            if m and m.group(1).lower() == doi.lower():
                message = f'{doi} is already on the site: content/publication/{name}/'
                if not args.dry_run:
                    sys.exit(message)
                print('Note: ' + message, file=sys.stderr)

    rec = crossref(doi)
    if args.update:
        update_page(doi, rec, args.update, args.dry_run)
        return

    themes = [t.strip() for t in args.themes.split(',') if t.strip()]
    tags = [t.strip() for t in args.tags.split(',') if t.strip()]
    folder, index, bib = make_page(doi, rec, themes, tags)
    folder = args.folder or folder
    target = os.path.join(PUB_DIR, folder)
    if os.path.exists(target) and not args.dry_run:
        sys.exit(f'content/publication/{folder}/ exists already; choose another --folder')

    if args.dry_run:
        print(f'# content/publication/{folder}/index.md\n{index}\n# content/publication/{folder}/cite.bib\n{bib}')
        return
    os.makedirs(target)
    open(os.path.join(target, 'index.md'), 'w', encoding='utf-8').write(index)
    open(os.path.join(target, 'cite.bib'), 'w', encoding='utf-8').write(bib + '\n')
    print(f'Wrote content/publication/{folder}/ (index.md, cite.bib).')
    print('Next: check the abstract and journal name, choose tags and themes, and add featured.png.')


if __name__ == '__main__':
    main()
