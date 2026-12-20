# Licence

This repository holds both the code of the website and its content. They are licensed
separately.

- **Code** — the theme in `layouts/` and `assets/` (CSS, JavaScript), the scripts in `tools/`,
  the page templates in `archetypes/`, and the configuration: MIT licence, below.
- **Content** — the text, figures and data under `content/`, `data/` and `assets/data/`, and
  the images in `assets/images/` and `assets/media/`:
  [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), except where noted
  below or on the page itself.

## MIT licence (code)

Copyright (c) 2026 Stefan Hervø-Hansen

Permission is hereby granted, free of charge, to any person obtaining a copy of this software
and associated documentation files (the "Software"), to deal in the Software without
restriction, including without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING
BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Content

Content © 2017–2026 Stefan Hervø-Hansen, licensed
[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/), with these exceptions:

- **Figures from published papers.** The graphical abstracts and journal covers on the
  publication and writing pages belong to their publishers, as each page's image credit says.
  They are reproduced here under the terms those publishers grant to authors.
- **Co-authored material.** Posters, slides and figures made with co-authors remain the work of
  everyone named on them.
- **Simulation data.** `assets/data/insulin-glu.json` is derived from the deposited data of
  Hervø-Hansen & Matubayasi, *ACS Phys. Chem. Au* **6**, 1102–1114 (2026)
  ([github.com/SHervoe-Hansen/Insulin_CpHMD](https://github.com/SHervoe-Hansen/Insulin_CpHMD),
  BSD 3-Clause, doi:10.5281/zenodo.19027365).

## Third-party code

- **`tools/qrcode_min.py`** follows Project Nayuki's QR Code generator library
  (<https://www.nayuki.io/page/qr-code-generator-library>), © Project Nayuki, MIT licence. The
  full notice is in the file's own docstring.

The site also loads [KaTeX](https://katex.org), [reveal.js](https://revealjs.com) and the
Fraunces, Inter and JetBrains Mono typefaces from public CDNs at run time. None of them is
copied into this repository, and each stays under its own licence.
