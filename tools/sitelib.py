"""Small helpers shared by the scripts in this folder (no third-party packages)."""
import html
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB_DIR = os.path.join(ROOT, 'content', 'publication')
# DOIs that find_new_pubs.py does not report (see the file)
IGNORE_FILE = os.path.join(ROOT, 'tools', 'ignored_dois.txt')

# Crossref asks automated clients to identify themselves. Set CROSSREF_MAILTO to your address
# to be served from its faster "polite" pool.
_MAILTO = os.environ.get('CROSSREF_MAILTO', '').strip()
USER_AGENT = 'site-tools/1.0 (publication metadata checks' + (f'; mailto:{_MAILTO}' if _MAILTO else '') + ')'


def fetch(url, accept='application/json', retries=3):
    """GET a URL and return the body as text."""
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': accept})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode('utf-8')
        except urllib.error.HTTPError as err:
            if err.code == 404 or attempt == retries - 1:
                raise
        except urllib.error.URLError:
            if attempt == retries - 1:
                raise
        time.sleep(2 * (attempt + 1))


def crossref(doi):
    """The Crossref record of a DOI (the 'message' part)."""
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/()')
    return json.loads(fetch(url))['message']


def doi_base(doi):
    """The DOI without a version ending such as ChemRxiv's /v2."""
    return re.sub(r'/v\d+$', '', doi)


def doi_bibtex(doi):
    """BibTeX for a DOI, from doi.org content negotiation."""
    return fetch('https://doi.org/' + urllib.parse.quote(doi, safe='/()'),
                 accept='application/x-bibtex; charset=utf-8').strip()


def front_matter(path):
    """The YAML front matter of a Markdown file as text, and the body."""
    text = open(path, encoding='utf-8').read()
    m = re.match(r'---\s*\n(.*?)\n---\s*\n?(.*)', text, re.S)
    return (m.group(1), m.group(2)) if m else ('', text)


def fold(name):
    """Lower-case letters only, without accents, for comparing names."""
    name = name.replace('ø', 'o').replace('Ø', 'O').replace('æ', 'ae').replace('Æ', 'Ae')
    name = name.replace('ß', 'ss').replace('đ', 'd').replace('ł', 'l').replace('Ł', 'L')
    name = unicodedata.normalize('NFKD', name)
    return ''.join(c for c in name if c.isascii() and c.isalpha()).lower()


def plain(text):
    """Text without markup, quotes and dashes unified, for comparing titles."""
    text = html.unescape(re.sub(r'<[^>]+>', '', text or ''))
    text = re.sub(r'[*_`]', '', text)
    text = unicodedata.normalize('NFKC', text)
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('‐', '-'), ('−', '-')):
        text = text.replace(a, b)
    return ' '.join(text.split()).rstrip('.').casefold()


def date_parts(record, *keys):
    """The first date found under the given Crossref keys, as 'YYYY-MM-DD' (missing parts are 01)."""
    for key in keys:
        parts = (record.get(key) or {}).get('date-parts') or [[]]
        parts = [p for p in parts[0] if p]
        if parts:
            y, m, d = (parts + [1, 1])[:3]
            return f'{y:04d}-{m:02d}-{d:02d}'
    return ''


def bib_fields(bib):
    """Simple one-line fields of a BibTeX entry, keys in lower case."""
    out = {}
    for m in re.finditer(r'^\s*(\w+)\s*=\s*(?:\{(.*)\}|"(.*)"|(\w+))\s*,?\s*$', bib, re.M):
        out[m.group(1).lower()] = (m.group(2) or m.group(3) or m.group(4) or '').strip()
    return out
