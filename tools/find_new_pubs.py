#!/usr/bin/env python3
"""Look in Crossref for publications of yours that are not on the site yet, and for preprints on
the site that have come out in a journal.

    python3 tools/find_new_pubs.py              # exit code 1 if there is something to do
    python3 tools/find_new_pubs.py --verbose    # also list what was found and skipped

Crossref is searched twice: for works that carry your ORCID iD, and for works from the last
year with your family name among the authors, which catches papers whose publisher did not
record the iD. Both are read from config/_default/params.yaml.

The weekly run in .github/workflows/site-checks.yml fails when there is something to do, so
GitHub e-mails you:

  * A new paper or preprint: add it with tools/new_pub.py.
  * A preprint on the site whose journal version (or a newer version) is out: bring its page
    up to date with tools/new_pub.py --update, which keeps its tags, themes, links and images.
    The journal version is recognised when Crossref links the two or they have the same title;
    a new paper with a similar title is pointed out as a possible journal version.

To leave something off the site (a correction, a cover you have written a post about, an old
paper), add its DOI to tools/ignored_dois.txt. Ignoring one version of a preprint ignores them
all, and only the latest version of a preprint is reported. A preprint is skipped when Crossref
links it to a paper on the site or in the results, or when it has the same title as one.
"""
import argparse
import datetime
import difflib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_pubs import yaml_list, yaml_value  # noqa: E402
from new_pub import site_author  # noqa: E402
from sitelib import IGNORE_FILE, PUB_DIR, date_parts, doi_base, fetch, fold, front_matter, plain  # noqa: E402

NAME_SEARCH_DAYS = 365
SIMILAR_TITLE = 0.75   # how alike a new paper's title must be to a preprint's to be pointed out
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
    """DOI (lower case) -> folder, title as plain text and whether it is a preprint."""
    pubs = {}
    for name in sorted(os.listdir(PUB_DIR)):
        path = os.path.join(PUB_DIR, name, 'index.md')
        if os.path.exists(path):
            fm = front_matter(path)[0]
            if yaml_value(fm, 'doi'):
                pubs[yaml_value(fm, 'doi').lower()] = {
                    'folder': name, 'title': plain(yaml_value(fm, 'title')),
                    'preprint': '3' in yaml_list(fm, 'publication_types')}
    return pubs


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


def relations(rec, kind):
    """The DOIs a Crossref record links to, e.g. kind 'is-preprint-of' or 'has-preprint'."""
    return [r.get('id', '').lower() for r in (rec.get('relation') or {}).get(kind, [])]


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

    site = site_publications()
    site_bases = {doi_base(doi): p['folder'] for doi, p in site.items()}
    site_titles = {p['title']: p['folder'] for p in site.values()}
    site_preprints = {p['title']: p['folder'] for p in site.values() if p['preprint']}
    ignored = {doi_base(doi) for doi in ignored_dois()}
    latest = {}
    for doi in works:
        if version(doi) >= version(latest.get(doi_base(doi), '')):
            latest[doi_base(doi)] = doi
    papers = {doi: r for doi, r in works.items() if r.get('type') != 'posted-content'}
    paper_titles = {plain(describe(r)[0]): doi for doi, r in papers.items()}

    # Preprints on the site whose journal version, or a newer version, is out
    updates = {}   # DOI to update to -> (folder, DOI on the site, what it is)
    for doi, p in site.items():
        if not p['preprint']:
            continue
        journal = relations(works.get(doi, {}), 'is-preprint-of')
        journal += [d for d, r in papers.items() if plain(describe(r)[0]) == p['title']
                    or any(doi_base(h) == doi_base(doi) for h in relations(r, 'has-preprint'))]
        if journal:
            updates[journal[0]] = (p['folder'], doi, 'journal version')
        elif latest.get(doi_base(doi), doi) != doi:
            updates[latest[doi_base(doi)]] = (p['folder'], doi, 'newer version')

    new, skipped = [], []
    for doi, rec in works.items():
        title = plain(describe(rec)[0])
        linked = [p for p in relations(rec, 'is-preprint-of') if doi_base(p) in site_bases or p in works]
        preprint = rec.get('type') == 'posted-content'
        if doi in updates:
            reason = f'{updates[doi][2]} of content/publication/{updates[doi][0]}/ (reported)'
        elif doi_base(doi) in site_bases:
            reason = f'on the site: content/publication/{site_bases[doi_base(doi)]}/'
        elif doi_base(doi) in ignored:
            reason = 'in tools/ignored_dois.txt'
        elif rec.get('type') not in KINDS:
            reason = f"not a publication ({rec.get('type')})"
        elif latest[doi_base(doi)] != doi:
            reason = f'earlier version of {latest[doi_base(doi)]}'
        elif preprint and linked:
            reason = f'preprint of {linked[0]}'
        elif preprint and title in site_titles:
            reason = f'preprint of content/publication/{site_titles[title]}/ (same title)'
        elif preprint and title in paper_titles:
            reason = f'preprint of {paper_titles[title]} (same title)'
        else:
            new.append((doi, *describe(rec)))
            continue
        skipped.append((doi, reason))

    if args.verbose:
        for doi, reason in sorted(skipped, key=lambda s: s[1]):
            print(f'  {doi:45} {reason}')
        for doi, p in site.items():
            if doi not in works:
                print(f"  {doi:45} not found by the search: content/publication/{p['folder']}/")
        print()

    found = sum(1 for doi in site if doi in works)
    summary = (f'Crossref: {len(with_orcid)} works with your ORCID iD, and {len(named)} from the last year '
               f'with your name ({len(extra)} of them without the iD).\n'
               f'The search found {found} of the {len(site)} publications on the site.')
    if not new and not updates:
        print('No new publications, and no preprints to update.\n' + summary)
        return

    md = []   # lines for the summary of the GitHub run
    if updates:
        print(f'Preprints on the site to bring up to date ({len(updates)}):\n')
    for target, (folder, old, what) in updates.items():
        title, _, journal, date = describe(works[target]) if target in works else ('', '', '', '')
        if what == 'journal version' and doi_base(target) in site_bases:
            advice = (f'the journal version is on the site already, as content/publication/'
                      f'{site_bases[doi_base(target)]}/: remove this page and add {old} to tools/ignored_dois.txt')
        else:
            advice = f'python3 tools/new_pub.py {target} --update {folder}'
        print(f'  content/publication/{folder}/  ({old})\n      {what}: {target}')
        if title:
            print(f'      {date}  {title}' + (f'  ({journal})' if journal else ''))
        print(f'      {advice}\n')
        md.append(f'- `content/publication/{folder}/`: {what} [{target}](https://doi.org/{target}) · '
                  + (f'`{advice}`' if advice.startswith('python3') else advice))

    new.sort(key=lambda n: n[4], reverse=True)
    if new:
        print(f'New in Crossref and not on the site ({len(new)}):\n')
    for doi, title, kind, journal, date in new:
        print(f'  {date}  {doi}  ({kind})\n              {title}')
        if journal:
            print(f'              {journal}')
        if 'cover' in kind:
            print('              a cover: write a post about it in content/post/, like the other covers')
        elif 'correction' not in kind:
            ratios = {f: difflib.SequenceMatcher(None, t, plain(title)).ratio() for t, f in site_preprints.items()}
            folder = max(ratios, key=ratios.get) if ratios and 'preprint' not in kind else None
            if folder and ratios[folder] >= SIMILAR_TITLE:
                print(f'              this may be the journal version of content/publication/{folder}/; if so:\n'
                      f'              python3 tools/new_pub.py {doi} --update {folder}\n'
                      f'              and if not:')
            print(f'              python3 tools/new_pub.py {doi}')
        print()
        md.append(f'- {date} · [{title}](https://doi.org/{doi}) · {kind}' + (f' in *{journal}*' if journal else ''))
    if new:
        print('Add a publication with the command shown, or add its DOI to tools/ignored_dois.txt to leave it\n'
              'off the site.\n')
    print(summary)

    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write('### Publications to add or update\n\n' + '\n'.join(md) + '\n\nThe log of this step has the '
                    'commands. To leave something off the site, add its DOI to `tools/ignored_dois.txt`.\n')
    sys.exit(1)


if __name__ == '__main__':
    main()
