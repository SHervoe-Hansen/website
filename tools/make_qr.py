#!/usr/bin/env python3
"""Make a QR code for every short link of the site.

    python3 tools/make_qr.py

Short links come from `short:` in the front matter of pages and from data/shortlinks.yaml.
Each code encodes <baseURL>/<short> (e.g. https://hervoe.dk/mssj26) and is written to
assets/qr/<short>.svg, where the page /kit/ shows it with a download link. Run this after
adding a short link. Existing codes are left alone, since they may already be printed.

Error correction is level Q (a quarter of the code can be damaged or covered), more if it
fits in the same size.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qrcode_min import encode, to_svg  # noqa: E402
from sitelib import ROOT, front_matter  # noqa: E402

CODE = re.compile(r'^[a-z0-9][a-z0-9-]*$')


def short_links():
    links = {}
    for md in glob.glob(os.path.join(ROOT, 'content', '**', '*.md'), recursive=True):
        fm, _ = front_matter(md)
        m = re.search(r"^short:\s*['\"]?([^'\"\s#]+)", fm, re.M)
        if m:
            links.setdefault(m.group(1), []).append(os.path.relpath(md, ROOT))
    data = os.path.join(ROOT, 'data', 'shortlinks.yaml')
    if os.path.exists(data):
        for m in re.finditer(r"^\s*-?\s*short:\s*['\"]?([^'\"\s#]+)", open(data, encoding='utf-8').read(), re.M):
            links.setdefault(m.group(1), []).append('data/shortlinks.yaml')
    return links


def main():
    cfg = open(os.path.join(ROOT, 'config', '_default', 'config.yaml'), encoding='utf-8').read()
    base = re.search(r"^baseURL:\s*['\"]?([^'\"\s]+)", cfg, re.M).group(1).rstrip('/')
    out_dir = os.path.join(ROOT, 'assets', 'qr')
    os.makedirs(out_dir, exist_ok=True)

    links, problems = short_links(), 0
    for code, sources in sorted(links.items()):
        if len(sources) > 1:
            print(f'error: "{code}" is used more than once: {", ".join(sources)}')
            problems += 1
        if not CODE.match(code):
            print(f'error: "{code}" ({sources[0]}): use lower-case letters, digits and hyphens only')
            problems += 1
            continue
        path = os.path.join(out_dir, f'{code}.svg')
        url = f'{base}/{code}'
        if os.path.exists(path) and url in open(path, encoding='utf-8').read():
            print(f'kept     {url}')
            continue
        open(path, 'w', encoding='utf-8').write(to_svg(encode(url, ecl='Q'), border=4, title=url))
        print(f'made     {url}  ->  assets/qr/{code}.svg')
    for path in sorted(glob.glob(os.path.join(out_dir, '*.svg'))):
        if os.path.basename(path)[:-4] not in links:
            print(f'unused   assets/qr/{os.path.basename(path)} (no short link uses it any more)')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
