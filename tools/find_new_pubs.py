#!/usr/bin/env python3
"""Look in Crossref for publications of yours that are not on the site yet.

    python3 tools/find_new_pubs.py              # exit code 1 if something new turns up
    python3 tools/find_new_pubs.py --verbose    # also list what was found and skipped

Crossref is searched twice: for works that carry your ORCID iD, and for works from the last
year with your family name among the authors, which catches papers whose publisher did not
record the iD. Both are read from config/_default/params.yaml.

The weekly run in .github/workflows/site-checks.yml fails when something new turns up, so GitHub
e-mails you. Add a paper with tools/new_pub.py. To leave something off the site (a correction,
a cover you have written a post about, an old paper), add its DOI to tools/ignored_dois.txt.
A preprint is skipped by itself when Crossref links it to a paper on the site or in the
results, or when it has the same title as one, and only the latest version of a preprint is
reported. Ignoring one version of a preprint ignores them all.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_pubs import yaml_value  # noqa: E402
from new_pub import site_author  # noqa: E402
from sitelib import PUB_DIR, ROOT, date_parts, fetch, fold, front_matter, plain  # noqa: E402

IGNORE_FILE = os.path.join(ROOT, 'tools', 'ignored_dois.txt')
NAME_SEARCH_DAYS = 365
# Crossref types that can be publications. Peer reviews, supplementary files ('component'),
# datasets and journal issues are left out.
KINDS = {'journal-article': 'journal article', 'proceedings-article': 'conference paper',
         'posted-content': 'preprint', 'book-chapter': 'book chapter', 'book': 'book',
         'monograph': 'book', 'edited-book': 'book', 'report': 'report', 'dissertation': 'thesis'}
FIELDS = ('DOI,title,type,container-title,author,relation,created,issued,'
          'published-online,published-print,posted')


def search(**params):
    """Crossref works matching the query parameters."""
    params.update({'select': FIELDS, 'rows': params.get('rows', '200')})
    url = 'https://api.crossref.org/works?' + urllib.parse.urlencode(params)
    return json.loads(fetch(url))['message']['items']


def site_publications():
    """DOI -> folder and title (as plain text) -> folder, for the publications on the site."""
    dois, titles = {}, {}
    for name in sorted(os.listdir(PUB_DIR)):
        path = os.path.join(PUB_DIR, name, 'index.md')
        if os.path.exists(path):
            fm = front_matter(path)[0]
            if yaml_value(fm, 'doi'):
                dois[yaml_value(fm, 'doi').lower()] = name
            if yaml_value(fm, 'title'):
                titles[plain(yaml_value(fm, 'title'))] = name
    return dois, titles


def base(doi):
    """The DOI without a version ending such as ChemRxiv's /v2."""
    return re.sub(r'/v\d+$', '', doi)


def version(doi):
    m = re.search(r'/v(\d+)$', doi)
    return int(m.group(1)) if m else 0


def ignored_dois():
    if not os.path.exists(IGNORE_FILE):
        return set()
    lines = open(IGNORE_FILE, encoding='utf-8').read().splitlines()
    return {line.split('#', 1)[0].strip().lower() for line in lines} - {''}


def name_variants(family):
    """The family name folded for comparison, also with ø, å, ä, ö, ü written as oe, aa, ae, oe, ue."""
    alt = family
    for a, b in (('ø', 'oe'), ('Ø', 'Oe'), ('å', 'aa'), ('Å', 'Aa'), ('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue')):
        alt = alt.replace(a, b)
    return {fold(family), fold(alt)}


def by_me(rec, families, initial):
    """Whether one of the authors has your family name (and, if given, your first initial)."""
    for a in rec.get('author', []):
        if fold(a.get('family', '')) in families:
            given = (a.get('given') or '').strip()
            if not given or given[0].upper() == initial:
                return True
    return False


def describe(rec):
    title = html.unescape(re.sub(r'<[^>]+>', '', (rec.get('title') or [''])[0]))
    title = ' '.join(title.split())
    kind = KINDS.get(rec.get('type', ''), rec.get('type', ''))
    if re.search(r'^((inside |outside )?(front |back )?cover\b|frontispiece\b)|\bcover (art|image|picture|feature)\b',
                 title, re.I):
        kind += ', cover'
    elif re.match(r'(addition/correction|correction|erratum|corrigendum|retraction)(\s+to\b|\s*:|\s+notice\b|\s*$)',
                  title, re.I):
        kind += ', correction'
    journal = ' '.join((rec.get('container-title') or [''])[0].split())
    date = date_parts(rec, 'published-online', 'published-print', 'posted', 'issued', 'created')
    return title, kind, journal, date


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--verbose', action='store_true', help='also list the works that were skipped')
    args = ap.parse_args()

    me_name, me_orcid = site_author()
    families, initial = name_variants(me_name.split()[-1]), me_name[0].upper()
    since = (datetime.date.today() - datetime.timedelta(days=NAME_SEARCH_DAYS)).isoformat()
    try:
        with_orcid = search(filter=f'orcid:{me_orcid}', rows='1000') if me_orcid else []
        with_name = search(**{'query.author': me_name.split()[-1], 'filter': f'from-created-date:{since}'})
    except (urllib.error.URLError, OSError, ValueError, KeyError) as err:
        sys.exit(f'Could not search Crossref: {err}')

    works = {r['DOI'].lower(): r for r in with_orcid}
    named = {r['DOI'].lower(): r for r in with_name if by_me(r, families, initial)}
    extra = {doi: r for doi, r in named.items() if doi not in works}
    works.update(extra)

    on_site, site_titles = site_publications()
    site_bases = {base(doi): folder for doi, folder in on_site.items()}
    ignored = {base(doi) for doi in ignored_dois()}
    latest = {}
    for doi in works:
        if version(doi) >= version(latest.get(base(doi), '')):
            latest[base(doi)] = doi
    paper_titles = {plain(describe(r)[0]): doi for doi, r in works.items() if r.get('type') != 'posted-content'}

    new, skipped = [], []
    for doi, rec in works.items():
        title = plain(describe(rec)[0])
        linked = [r.get('id', '').lower() for r in (rec.get('relation') or {}).get('is-preprint-of', [])]
        linked = [p for p in linked if base(p) in site_bases or p in works]
        if base(doi) in site_bases:
            reason = f'on the site: content/publication/{site_bases[base(doi)]}/'
        elif base(doi) in ignored:
            reason = 'in tools/ignored_dois.txt'
        elif rec.get('type') not in KINDS:
            reason = f"not a publication ({rec.get('type')})"
        elif latest[base(doi)] != doi:
            reason = f'earlier version of {latest[base(doi)]}'
        elif rec.get('type') == 'posted-content' and linked:
            reason = f'preprint of {linked[0]}'
        elif rec.get('type') == 'posted-content' and title in site_titles:
            reason = f'preprint of content/publication/{site_titles[title]}/ (same title)'
        elif rec.get('type') == 'posted-content' and title in paper_titles:
            reason = f'preprint of {paper_titles[title]} (same title)'
        else:
            new.append((doi, *describe(rec)))
            continue
        skipped.append((doi, reason))

    if args.verbose:
        for doi, reason in sorted(skipped, key=lambda s: s[1]):
            print(f'  {doi:45} {reason}')
        for doi, folder in on_site.items():
            if doi not in works:
                print(f'  {doi:45} not found by the search: content/publication/{folder}/')
        print()

    found = sum(1 for doi in on_site if doi in works)
    summary = (f'Crossref: {len(with_orcid)} works with your ORCID iD, and {len(named)} from the last year '
               f'with your name ({len(extra)} of them without the iD).\n'
               f'The search found {found} of the {len(on_site)} publications on the site.')
    if not new:
        print('No new publications.\n' + summary)
        return

    new.sort(key=lambda n: n[4], reverse=True)
    print(f'New in Crossref and not on the site ({len(new)}):\n')
    for doi, title, kind, journal, date in new:
        print(f'  {date}  {doi}  ({kind})\n              {title}')
        if journal:
            print(f'              {journal}')
        if 'cover' in kind:
            print('              a cover: write a post about it in content/post/, like the other covers')
        elif 'correction' not in kind:
            print(f'              python3 tools/new_pub.py {doi}')
        print()
    print('Add a publication with the command shown, or add its DOI to tools/ignored_dois.txt to leave it\n'
          'off the site.\n\n' + summary)

    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write('### New publications in Crossref\n\n')
            for doi, title, kind, journal, date in new:
                f.write(f'- {date} · [{title}](https://doi.org/{doi}) · {kind}' + (f' in *{journal}*' if journal else '') + '\n')
            f.write('\nAdd a publication with `python3 tools/new_pub.py <DOI>`, or add its DOI to '
                    '`tools/ignored_dois.txt` to leave it off the site.\n')
    sys.exit(1)


if __name__ == '__main__':
    main()
