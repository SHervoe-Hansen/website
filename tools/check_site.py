#!/usr/bin/env python3
"""Check a built copy of the site.

    hugo --gc --minify -d public && python3 tools/check_site.py public

  * every internal link and image (href/src) points to a file that exists,
  * every short link and redirect in _redirects points to a page that exists, and every
    short link has a QR code,
  * the start and end of every abstract appear on its page (catches YAML or Markdown that
    swallows part of an abstract),
  * every block of structured data (JSON-LD) is valid JSON.

Exit code 1 if anything is wrong. External links are not checked here (see lychee in
.github/workflows/site-checks.yml).
"""
import glob
import html
import json
import os
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitelib import ROOT, front_matter  # noqa: E402


def base_url():
    cfg = open(os.path.join(ROOT, 'config', '_default', 'config.yaml'), encoding='utf-8').read()
    return re.search(r"^baseURL:\s*['\"]?([^'\"\s]+)", cfg, re.M).group(1).rstrip('/')


def exists(build, url):
    path = os.path.join(build, unquote(url.split('#')[0].split('?')[0]).lstrip('/'))
    if url.split('#')[0].endswith('/') or os.path.isdir(path):
        path = os.path.join(path, 'index.html')
    return os.path.exists(path)


def check_links(build, base):
    missing, count = {}, 0
    for path in glob.glob(os.path.join(build, '**', '*.html'), recursive=True):
        page = open(path, encoding='utf-8').read()
        page = re.sub(r'<script[^>]*type="application/ld\+json".*?</script>', '', page, flags=re.S)
        here = '/' + os.path.relpath(os.path.dirname(path), build).replace(os.sep, '/').strip('./') + '/'
        for m in re.finditer(r'(?:href|src|poster)=(?:"([^"]*)"|([^\s>"]+))', page):
            url = html.unescape(m.group(1) if m.group(1) is not None else m.group(2))
            if url.startswith(base):
                url = url[len(base):] or '/'
            if not url or url.startswith(('#', 'http:', 'https:', 'mailto:', 'tel:', '//', 'data:', 'javascript:')):
                continue
            if not url.startswith('/'):
                url = here.replace('//', '/') + url
            count += 1
            if not exists(build, url):
                missing.setdefault(url, set()).add(os.path.relpath(path, build))
    problems = [f'missing {url}  <- {", ".join(sorted(pages))[:160]}' for url, pages in sorted(missing.items())]
    return f'{count} internal links and images', problems


def check_redirects(build, base):
    path = os.path.join(build, '_redirects')
    if not os.path.exists(path):
        return '_redirects', ['no _redirects file in the build']
    problems, count, seen = [], 0, {}
    for line in open(path, encoding='utf-8'):
        line = line.split('#', 1)[0].strip() if not line.lstrip().startswith('#') else ''
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            problems.append(f'cannot read the line "{line}"')
            continue
        source, target = parts[0], parts[1]
        count += 1
        if source in seen:
            problems.append(f'{source} is defined twice ({seen[source]} and {target})')
        seen[source] = target
        if target.startswith(base):
            target = target[len(base):] or '/'
        if target.startswith('/') and not exists(build, target):
            problems.append(f'{source} points to {target}, which does not exist')
    kit = os.path.join(build, 'kit', 'index.html')
    if os.path.exists(kit) and 'data-qr-missing' in open(kit, encoding='utf-8').read():
        problems.append('a short link has no QR code yet: run python3 tools/make_qr.py')
    return f'{count} redirects and short links', problems


def page_text(path):
    raw = open(path, encoding='utf-8').read()
    raw = re.sub(r'<script.*?</script>|<style.*?</style>|<annotation.*?</annotation>', ' ', raw, flags=re.S)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', raw)).split())


def plain_words(text):
    text = re.sub(r'\$\$.*?\$\$|\\\[.*?\\\]', ' ', text, flags=re.S)
    text = re.sub(r'\$[^$]*\$|\\\(.*?\\\)', ' ', text)
    text = re.sub(r'<[^>]+>|[*_`]', ' ', html.unescape(text))
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    return text.split()


def check_abstracts(build):
    pages = {}
    for path in glob.glob(os.path.join(build, '**', 'index.html'), recursive=True):
        m = re.search(r'<title>(.*?)</title>', open(path, encoding='utf-8').read(), re.S)
        if m:
            pages.setdefault(html.unescape(m.group(1)).split(' · ')[0].strip(), path)
    problems, count = [], 0
    for md in sorted(glob.glob(os.path.join(ROOT, 'content', '*', '*', 'index.md'))):
        fm, _ = front_matter(md)
        m = re.search(r'^abstract:[ \t]*(?:([>|])[-+]?[ \t]*\n)?(.*?)(?=^\S|\Z)', fm, re.M | re.S)
        if not m:
            continue
        body = m.group(2)
        if not m.group(1):
            body = body.strip().strip('\'"')
        words = plain_words(body)
        if not words:
            continue
        title = re.search(r'^title:\s*(.*)$', fm, re.M).group(1).strip().strip('\'"').replace("''", "'")
        built = pages.get(html.unescape(re.sub(r'[*_]', '', title)))
        name = os.path.relpath(os.path.dirname(md), os.path.join(ROOT, 'content'))
        if not built:
            problems.append(f'{name}: no built page with the title "{title}"')
            continue
        count += 1
        text = page_text(built)
        head, tail = ' '.join(words[:6]), ' '.join(words[-6:])
        if head not in text or tail not in text:
            problems.append(f'{name}: the abstract is cut short on the page '
                            f'(start found: {head in text}, end found: {tail in text})')
    return f'{count} abstracts', problems


def check_json_ld(build):
    problems, count = [], 0
    for path in glob.glob(os.path.join(build, '**', '*.html'), recursive=True):
        for block in re.findall(r'<script type="?application/ld\+json"?>(.*?)</script>',
                                open(path, encoding='utf-8').read(), re.S):
            count += 1
            try:
                json.loads(block)
            except ValueError as err:
                problems.append(f'{os.path.relpath(path, build)}: invalid JSON-LD ({err})')
    return f'{count} blocks of structured data', problems


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build, base = sys.argv[1], base_url()
    total = 0
    for what, problems in (check_links(build, base), check_redirects(build, base),
                           check_abstracts(build), check_json_ld(build)):
        print(f'{"ok" if not problems else "FAIL":4}  {what}')
        for p in problems:
            print(f'      {p}')
        total += len(problems)
    print(f'\n{total} problems')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
