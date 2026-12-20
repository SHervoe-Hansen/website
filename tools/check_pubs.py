#!/usr/bin/env python3
"""Compare every publication page with its Crossref record.

    python3 tools/check_pubs.py                  # all publications
    python3 tools/check_pubs.py excluded_volume  # one folder

Errors (exit code 1): the DOI is unknown, or the title, journal, authors, volume, issue or pages
differ from Crossref. Warnings: dates that differ, and details Crossref has that cite.bib lacks,
e.g. the volume and pages of a paper that was online first and now has its issue.
"""
import os
import re
import sys
import time
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitelib import PUB_DIR, bib_fields, crossref, date_parts, fold, front_matter, plain  # noqa: E402


def yaml_value(fm, key):
    m = re.search(rf"^{key}:\s*(.*)$", fm, re.M)
    if not m:
        return ''
    v = m.group(1).strip()
    if len(v) > 1 and v[0] == v[-1] and v[0] in '\'"':
        v = v[1:-1].replace("''", "'") if v[0] == "'" else v[1:-1]
    return v


def yaml_list(fm, key):
    m = re.search(rf"^{key}:\s*\n((?:[ \t]+-.*\n?)+)", fm, re.M)
    if m:
        return [re.sub(r'^\s*-\s*', '', l).strip().strip('\'"') for l in m.group(1).splitlines() if l.strip()]
    inline = yaml_value(fm, key)
    if inline.startswith('['):
        return [x.strip().strip('\'"') for x in inline.strip('[]').split(',') if x.strip()]
    return []


def check(folder, me):
    path = os.path.join(PUB_DIR, folder, 'index.md')
    fm, _ = front_matter(path)
    errors, warnings = [], []
    doi = yaml_value(fm, 'doi')
    if not doi:
        return errors, ['no DOI in the front matter, nothing to compare']
    try:
        rec = crossref(doi)
    except urllib.error.HTTPError as err:
        return [f'Crossref does not know the DOI {doi} (HTTP {err.code})'], warnings

    # Title
    title = yaml_value(fm, 'title')
    cr_title = ' '.join((rec.get('title') or [''])[0].split())
    if plain(title) != plain(cr_title):
        errors.append(f'title differs\n      site:     {title}\n      Crossref: {cr_title}')

    # Journal
    journal = re.sub(r'^In\s+', '', yaml_value(fm, 'publication')).strip('*')
    cr_journal = ' '.join((rec.get('container-title') or [''])[0].split())
    if cr_journal and plain(journal) != plain(cr_journal):
        errors.append(f'journal differs: site "{journal}", Crossref "{cr_journal}"')

    # Authors, compared by family name in order
    authors = [me if a == 'admin' else a for a in yaml_list(fm, 'authors')]
    cr_authors = rec.get('author', [])
    if len(authors) != len(cr_authors):
        errors.append(f'{len(authors)} authors on the site, {len(cr_authors)} on Crossref')
    for i, (a, c) in enumerate(zip(authors, cr_authors)):
        family = fold(c.get('family', '') or c.get('name', ''))
        if family and not fold(a).endswith(family):
            cr_name = ' '.join(x for x in (c.get('given', ''), c.get('family', '')) if x)
            errors.append(f'author {i + 1}: site "{a}", Crossref "{cr_name}"')

    # Dates: only when Crossref knows the day (RSC, for one, often gives only the year or month)
    date = yaml_value(fm, 'date')[:10]
    for key in ('published-online', 'published-print'):
        parts = ((rec.get(key) or {}).get('date-parts') or [[]])[0]
        if len(parts) == 3:
            online = '%04d-%02d-%02d' % tuple(parts)
            if date and date != online:
                warnings.append(f'date {date} on the site, {key} {online} according to Crossref')
            break

    # cite.bib against Crossref
    bib_path = os.path.join(PUB_DIR, folder, 'cite.bib')
    if os.path.exists(bib_path):
        bib = bib_fields(open(bib_path, encoding='utf-8').read())
        page = rec.get('page', '').replace('--', '-')
        bib_page = re.sub(r'\s*(–|—|--|-)\s*', '-', bib.get('pages', ''))
        for name, site_value, cr_value in (('volume', bib.get('volume', ''), rec.get('volume', '')),
                                           ('issue', bib.get('number', ''), rec.get('issue', '')),
                                           ('pages', bib_page, page)):
            if cr_value and not site_value:
                warnings.append(f'cite.bib has no {name}; Crossref has {cr_value}')
            elif cr_value and site_value and site_value != cr_value:
                errors.append(f'cite.bib {name} "{site_value}", Crossref "{cr_value}"')
        issued = date_parts(rec, 'issued', 'published-print', 'published-online')[:4]
        if bib.get('year') and issued and bib['year'] != issued:
            warnings.append(f'cite.bib year {bib["year"]}, Crossref {issued}')
    else:
        warnings.append('no cite.bib')
    return errors, warnings


def main():
    params = open(os.path.join(PUB_DIR, '..', '..', 'config', '_default', 'params.yaml'), encoding='utf-8').read()
    me = re.search(r"^author:\s*\n\s+name:\s*['\"]?([^'\"\n]+)", params, re.M).group(1).strip()
    folders = sys.argv[1:] or sorted(d for d in os.listdir(PUB_DIR)
                                     if os.path.exists(os.path.join(PUB_DIR, d, 'index.md')))
    n_err = n_warn = 0
    for folder in folders:
        errors, warnings = check(folder, me)
        n_err += len(errors)
        n_warn += len(warnings)
        status = 'ERROR' if errors else ('warn' if warnings else 'ok')
        print(f'{status:5}  {folder}')
        for e in errors:
            print(f'   error: {e}')
        for w in warnings:
            print(f'   warning: {w}')
        time.sleep(0.3)
    print(f'\n{len(folders)} publications, {n_err} errors, {n_warn} warnings')
    sys.exit(1 if n_err else 0)


if __name__ == '__main__':
    main()
