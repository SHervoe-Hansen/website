#!/usr/bin/env python3
"""Create a publication page from its DOI.

    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781
    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781 --folder configurational_entropy \\
        --themes methods,solvation --tags "Molecular dynamics, Solvation free energy"
    python3 tools/new_pub.py 10.1021/acs.jctc.6c01781 --dry-run      # print, write nothing

Title, authors, journal, dates and abstract come from Crossref; cite.bib comes from doi.org.
Both go to content/publication/<folder>/. You are matched to "admin" in the author list by
your ORCID or your family name (both read from config/_default/params.yaml).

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
from sitelib import PUB_DIR, ROOT, crossref, date_parts, doi_bibtex, fold, front_matter  # noqa: E402

TYPES = {'journal-article': '2', 'proceedings-article': '1', 'posted-content': '3', 'report': '4',
         'book': '5', 'monograph': '5', 'book-chapter': '6', 'dissertation': '7'}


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
            if name.lower() == 'month':
                value = value.lower()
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('doi')
    ap.add_argument('--folder', help='folder name in content/publication (default: firstauthor_year)')
    ap.add_argument('--themes', default='', help='comma-separated theme ids, e.g. ph,assembly')
    ap.add_argument('--tags', default='', help='comma-separated tags')
    ap.add_argument('--dry-run', action='store_true', help='print the files instead of writing them')
    args = ap.parse_args()

    doi = re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', args.doi.strip(), flags=re.I)

    # Already on the site?
    for name in sorted(os.listdir(PUB_DIR)):
        path = os.path.join(PUB_DIR, name, 'index.md')
        if os.path.exists(path):
            fm, _ = front_matter(path)
            m = re.search(r"^doi:\s*['\"]?([^'\"\s]+)", fm, re.M)
            if m and m.group(1).lower() == doi.lower():
                message = f'{doi} is already on the site: content/publication/{name}/'
                if not args.dry_run:
                    sys.exit(message)
                print('Note: ' + message, file=sys.stderr)

    rec = crossref(doi)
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
    journal = ' '.join(html.unescape((rec.get('container-title') or [''])[0]).split())
    short = ' '.join(html.unescape((rec.get('short-container-title') or [''])[0]).split())
    short = short or journal_abbreviations().get(journal, journal)
    online = date_parts(rec, 'published-online', 'published-print', 'issued')
    year = online[:4]
    abstract = jats_to_html(rec.get('abstract', ''))
    pub_type = TYPES.get(rec.get('type', ''), '0')

    folder = args.folder
    if not folder:
        first = rec.get('author', [{}])[0]
        folder = f"{fold(first.get('family', '') or 'paper')}_{year}"
    target = os.path.join(PUB_DIR, folder)
    if os.path.exists(target) and not args.dry_run:
        sys.exit(f'content/publication/{folder}/ exists already; choose another --folder')

    first_family = fold((rec.get('author') or [{}])[0].get('family', '')).capitalize() or 'Paper'
    bib = format_bibtex(doi_bibtex(doi), f'{first_family}{year}')

    themes = [t.strip() for t in args.themes.split(',') if t.strip()]
    tags = [t.strip() for t in args.tags.split(',') if t.strip()]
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
    index = '\n'.join(lines)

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
