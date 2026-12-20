"""Generate the inline SVG figures used by the redesigned site.

Outputs Hugo partials into layouts/partials/figures/.
All curves are schematic (Henderson-Hasselbalch sums), not data.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

LN10 = math.log(10)


def n_bound(ph, pkas):
    ph = np.asarray(ph, dtype=float)
    return sum(1.0 / (1.0 + 10 ** (ph - pk)) for pk in pkas)


# Schematic pKa sets (per insulin monomer; acidic groups, His, N-termini)
NATIVE = [3.4, 3.6, 4.1, 4.3, 4.4, 4.6, 6.2, 6.5, 7.7, 8.0]
FIBRIL = [3.6, 3.9, 4.6, 5.1, 5.8, 6.4, 6.3, 6.6, 7.7, 8.0]


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def polyline(xs, ys):
    pts = [f"{fmt(x)} {fmt(y)}" for x, y in zip(xs, ys)]
    return "M" + " L".join(pts)


# ---------------------------------------------------------------- hero
def hero():
    W, H = 560, 392
    X0, X1 = 58, 532
    Y0, Y1 = 40, 322  # top, bottom
    PH0, PH1 = 1.0, 9.0
    NMAX = 10.6

    def X(ph):
        return X0 + (ph - PH0) / (PH1 - PH0) * (X1 - X0)

    def Y(n):
        return Y1 - n / NMAX * (Y1 - Y0)

    ph = np.arange(PH0, PH1 + 1e-9, 0.05)
    nn = n_bound(ph, NATIVE)
    nf = n_bound(ph, FIBRIL)
    d = nf - nn

    native_path = polyline(X(ph), Y(nn))
    fibril_path = polyline(X(ph), Y(nf))

    # shaded region where fibril retains protons (d > 0.03)
    mask = d > 0.03
    idx = np.where(mask)[0]
    lo, hi = idx[0], idx[-1]
    fx = X(ph[lo:hi + 1]); fy = Y(nf[lo:hi + 1])
    nx = X(ph[lo:hi + 1])[::-1]; ny = Y(nn[lo:hi + 1])[::-1]
    area = polyline(np.concatenate([fx, nx]), np.concatenate([fy, ny])) + " Z"

    k = int(np.argmax(d))
    pk = ph[k]
    ax = X(pk)
    ay_top = Y(nf[k]); ay_bot = Y(nn[k])
    # The Delta<N_H> label sits just above the upper arrowhead and starts at the arrow. Both
    # curves fall away to the right there, so that corner is clear; beside the arrow, or to its
    # left, the label would cross the fibril or the monomer curve.

    # replica points (pH 2..8)
    reps = np.arange(2, 9)
    dots_f = "".join(
        f'<circle class="fig-dot" cx="{fmt(X(p))}" cy="{fmt(Y(n_bound(p, FIBRIL)))}" r="4.2"/>'
        for p in reps
    )
    dots_n = "".join(
        f'<circle class="fig-dot-muted" cx="{fmt(X(p))}" cy="{fmt(Y(n_bound(p, NATIVE)))}" r="3.2"/>'
        for p in reps
    )

    ticks = ""
    for p in [2, 4, 6, 8]:
        ticks += (
            f'<line class="fig-tick" x1="{fmt(X(p))}" x2="{fmt(X(p))}" y1="{Y1}" y2="{Y1 + 6}"/>'
            f'<text class="fig-label" x="{fmt(X(p))}" y="{Y1 + 24}" text-anchor="middle">{p}</text>'
        )
    # light horizontal grid
    grid = "".join(
        f'<line class="fig-grid" x1="{X0}" x2="{X1}" y1="{fmt(Y(n))}" y2="{fmt(Y(n))}"/>'
        for n in [2.5, 5, 7.5, 10]
    )

    # label anchors
    lf_ph = 6.4
    lf_x = X(lf_ph) + 10
    lf_y = Y(n_bound(lf_ph, FIBRIL)) - 10
    ln_ph = 4.05
    ln_x = X(ln_ph) - 8
    ln_y = Y(n_bound(ln_ph, NATIVE)) + 22

    svg = f'''<svg class="fig fig-hero" viewBox="0 0 {W} {H}" role="img" aria-labelledby="hero-fig-title hero-fig-desc">
  <title id="hero-fig-title">Schematic titration curves of insulin monomer and fibril</title>
  <desc id="hero-fig-desc">Average number of bound protons versus pH. The fibril curve lies above the monomer curve between about pH 3.5 and 7, showing that the fibril retains protons; the shaded difference sets the pH dependence of the fibrillation free energy.</desc>
  <defs>
    <linearGradient id="hero-grad" gradientUnits="userSpaceOnUse" x1="{X0}" y1="0" x2="{X1}" y2="0">
      <stop offset="0" style="stop-color:var(--teal)"/>
      <stop offset="1" style="stop-color:var(--magenta)"/>
    </linearGradient>
  </defs>
  {grid}
  <line class="fig-axis" x1="{X0}" x2="{X1}" y1="{Y1}" y2="{Y1}"/>
  <line class="fig-axis" x1="{X0}" x2="{X0}" y1="{Y0 - 6}" y2="{Y1}"/>
  {ticks}
  <text class="fig-label fig-label-strong" x="{X1}" y="{Y1 + 48}" text-anchor="end">pH</text>
  <text class="fig-label fig-label-strong" x="{X0 - 6}" y="{Y0 - 20}">⟨N<tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩</tspan></text>
  <path class="fig-area" d="{area}" fill="url(#hero-grad)"/>
  <path class="fig-line-muted" d="{native_path}"/>
  <path class="fig-line fig-draw" d="{fibril_path}" stroke="url(#hero-grad)" pathLength="1"/>
  {dots_n}
  <g class="fig-dots-f">{dots_f}</g>
  <line class="fig-arrow" x1="{fmt(ax)}" x2="{fmt(ax)}" y1="{fmt(ay_top + 7)}" y2="{fmt(ay_bot - 7)}"/>
  <path class="fig-arrowhead" d="M{fmt(ax - 4)} {fmt(ay_top + 9)} L{fmt(ax)} {fmt(ay_top + 3)} L{fmt(ax + 4)} {fmt(ay_top + 9)}"/>
  <path class="fig-arrowhead" d="M{fmt(ax - 4)} {fmt(ay_bot - 9)} L{fmt(ax)} {fmt(ay_bot - 3)} L{fmt(ax + 4)} {fmt(ay_bot - 9)}"/>
  <text class="fig-label fig-label-accent" x="{fmt(ax + 3)}" y="{fmt(ay_top - 18)}">Δ⟨N<tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩</tspan></text>
  <text class="fig-label fig-label-accent" x="{fmt(lf_x)}" y="{fmt(lf_y)}">fibril</text>
  <text class="fig-label" x="{fmt(ln_x)}" y="{fmt(ln_y)}" text-anchor="end">monomer</text>
</svg>'''
    (OUT / "titration-hero.html").write_text(svg + "\n")
    print("hero: max Δ<N> = %.2f at pH %.2f" % (d[k], pk))


# ---------------------------------------------------------------- ΔG(pH)
def free_energy():
    W, H = 560, 420
    X0, X1 = 62, 532
    PH0, PH1 = 2.0, 8.0
    # panel A: Δ<N>(pH)
    A0, A1 = 30, 150
    # panel B: ΔG(pH)/RT relative to pH 2
    B0, B1 = 210, 360

    ph = np.arange(PH0, PH1 + 1e-9, 0.05)
    d = n_bound(ph, FIBRIL) - n_bound(ph, NATIVE)
    g = np.concatenate([[0.0], np.cumsum(0.5 * (d[1:] + d[:-1]) * np.diff(ph))]) * LN10
    dmax = float(d.max()) * 1.15
    gmax = float(g.max()) * 1.1

    def X(p):
        return X0 + (p - PH0) / (PH1 - PH0) * (X1 - X0)

    def YA(v):
        return A1 - v / dmax * (A1 - A0)

    def YB(v):
        return B1 - v / gmax * (B1 - B0)

    a_line = polyline(X(ph), YA(d))
    a_area = a_line + f" L{fmt(X(PH1))} {A1} L{fmt(X(PH0))} {A1} Z"
    b_line = polyline(X(ph), YB(g))

    ticks = ""
    for p in [2, 3, 4, 5, 6, 7, 8]:
        ticks += (
            f'<line class="fig-tick" x1="{fmt(X(p))}" x2="{fmt(X(p))}" y1="{B1}" y2="{B1 + 6}"/>'
            f'<text class="fig-label" x="{fmt(X(p))}" y="{B1 + 24}" text-anchor="middle">{p}</text>'
        )
    # tangent at steepest point of ΔG (max Δ<N>)
    k = int(np.argmax(d))
    tx, ty = X(ph[k]), YB(g[k])
    slope_px = -(d[k] * LN10 / gmax * (B1 - B0)) / ((X1 - X0) / (PH1 - PH0))
    L = 62
    t1 = (tx - L, ty - slope_px * L)
    t2 = (tx + L, ty + slope_px * L)
    guide = f'<line class="fig-guide" x1="{fmt(tx)}" x2="{fmt(tx)}" y1="{fmt(YA(d[k]))}" y2="{fmt(ty)}"/>'

    svg = f'''<svg class="fig fig-dg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="dg-fig-title dg-fig-desc">
  <title id="dg-fig-title">From proton uptake to a pH-dependent free energy</title>
  <desc id="dg-fig-desc">Top: the difference in bound protons between fibril and monomer as a function of pH. Bottom: the fibrillation free energy relative to pH 2, which rises most steeply where the proton difference is largest.</desc>
  <defs>
    <linearGradient id="dg-grad" gradientUnits="userSpaceOnUse" x1="{X0}" y1="0" x2="{X1}" y2="0">
      <stop offset="0" style="stop-color:var(--teal)"/>
      <stop offset="1" style="stop-color:var(--magenta)"/>
    </linearGradient>
  </defs>
  <line class="fig-axis" x1="{X0}" x2="{X1}" y1="{A1}" y2="{A1}"/>
  <line class="fig-axis" x1="{X0}" x2="{X0}" y1="{A0 - 6}" y2="{A1}"/>
  <path class="fig-area fig-area-strong" d="{a_area}" fill="url(#dg-grad)"/>
  <path class="fig-line" d="{a_line}" stroke="url(#dg-grad)"/>
  <text class="fig-label fig-label-strong" x="{X0 + 10}" y="{A0 + 4}">Δ⟨N<tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩ = ⟨N</tspan><tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩</tspan><tspan class="fig-sub" dy="4">fibril</tspan><tspan dy="-4"> − ⟨N</tspan><tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩</tspan><tspan class="fig-sub" dy="4">monomer</tspan></text>
  {guide}
  <line class="fig-axis" x1="{X0}" x2="{X1}" y1="{B1}" y2="{B1}"/>
  <line class="fig-axis" x1="{X0}" x2="{X0}" y1="{B0 - 6}" y2="{B1}"/>
  <path class="fig-line" d="{b_line}" stroke="url(#dg-grad)"/>
  <line class="fig-tangent" x1="{fmt(t1[0])}" y1="{fmt(t1[1])}" x2="{fmt(t2[0])}" y2="{fmt(t2[1])}"/>
  <circle class="fig-dot" cx="{fmt(tx)}" cy="{fmt(ty)}" r="4.2"/>
  <text class="fig-label fig-label-accent" x="{fmt(tx + 14)}" y="{fmt(ty + 22)}">slope = ln 10 · RT · Δ⟨N<tspan class="fig-sub" dy="4">H</tspan><tspan dy="-4">⟩</tspan></text>
  <text class="fig-label fig-label-strong" x="{X0 + 10}" y="{B0 + 4}">ΔG<tspan class="fig-sub" dy="4">fib</tspan><tspan dy="-4">(pH) − ΔG</tspan><tspan class="fig-sub" dy="4">fib</tspan><tspan dy="-4">(2)</tspan></text>
  {ticks}
  <text class="fig-label fig-label-strong" x="{X1}" y="{B1 + 48}" text-anchor="end">pH</text>
</svg>'''
    (OUT / "free-energy.html").write_text(svg + "\n")
    print("ΔG: total rise %.2f RT" % g.max())


# ---------------------------------------------------------------- pH-REMD
def remd():
    W, H = 560, 400
    lanes = [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    LX0, LX1 = 92, 540
    top = 40
    step = 50
    site_pkas = [3.4, 4.1, 4.5, 4.9, 5.6, 6.4]
    checkpoints = [190, 330, 470]
    rng = random.Random(7)

    parts = []
    for i, p in enumerate(lanes):
        y = top + i * step
        xs = np.arange(LX0, LX1 + 1, 4.0)
        ys = y + 3.2 * np.sin(xs / 17.0 + i * 1.3) + 1.6 * np.sin(xs / 7.0 + i)
        parts.append(f'<path class="fig-lane" d="{polyline(xs, ys)}"/>')
        parts.append(f'<text class="fig-label" x="20" y="{y + 4}">pH {p:.0f}</text>')
        for cx in checkpoints:
            # backing card
            parts.append(f'<rect class="fig-chip" x="{cx - 24}" y="{y - 15}" width="48" height="30" rx="8"/>')
            for j, pk in enumerate(site_pkas):
                prob = 1.0 / (1.0 + 10 ** (p - pk))
                prot = rng.random() < prob
                sx = cx - 15 + (j % 3) * 15
                sy = y - 6 + (j // 3) * 12
                cls = "fig-site-on" if prot else "fig-site-off"
                parts.append(f'<circle class="{cls}" cx="{sx}" cy="{sy}" r="4"/>')
    # exchange arrows between neighbouring lanes
    for i in range(len(lanes) - 1):
        x = 260 if i % 2 == 0 else 400
        y1 = top + i * step + 9
        y2 = top + (i + 1) * step - 9
        parts.append(f'<line class="fig-exchange" x1="{x}" x2="{x}" y1="{y1 + 4}" y2="{y2 - 4}"/>')
        parts.append(f'<path class="fig-exchange-head" d="M{x - 4} {y1 + 6} L{x} {y1} L{x + 4} {y1 + 6}"/>')
        parts.append(f'<path class="fig-exchange-head" d="M{x - 4} {y2 - 6} L{x} {y2} L{x + 4} {y2 - 6}"/>')

    ly = top + len(lanes) * step + 6
    legend = f'''
  <g class="fig-legend" transform="translate(20 {ly})">
    <path class="fig-lane" d="M0 4 C 8 -2, 16 10, 24 4 S 40 -2, 48 4"/>
    <text class="fig-label" x="58" y="8">MD: protein &amp; solvent coordinates</text>
    <circle class="fig-site-on" cx="4" cy="30" r="4"/>
    <circle class="fig-site-off" cx="18" cy="30" r="4"/>
    <text class="fig-label" x="32" y="34">protonated / deprotonated (Monte Carlo)</text>
    <line class="fig-exchange" x1="330" x2="330" y1="-2" y2="10"/>
    <path class="fig-exchange-head" d="M326 0 L330 -6 L334 0"/>
    <path class="fig-exchange-head" d="M326 8 L330 14 L334 8"/>
    <text class="fig-label" x="344" y="8">replica exchange</text>
  </g>'''

    svg = f'''<svg class="fig fig-remd" viewBox="0 0 {W} {H}" role="img" aria-labelledby="remd-fig-title remd-fig-desc">
  <title id="remd-fig-title">pH-replica-exchange molecular dynamics</title>
  <desc id="remd-fig-desc">Six replicas at pH 2 to 7. Each runs molecular dynamics of protein and solvent, interrupted by Monte Carlo moves on the protonation states of titratable sites; sites become deprotonated as pH rises. Neighbouring replicas periodically exchange.</desc>
  {"".join(parts)}
  {legend}
</svg>'''
    (OUT / "ph-remd.html").write_text(svg + "\n")


hero()
free_energy()
remd()
print("written to", OUT)
