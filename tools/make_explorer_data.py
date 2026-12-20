#!/usr/bin/env python3
"""Export the glutamate titration data shown on the fibril explorer page.

    python3 tools/make_explorer_data.py /path/to/Insulin_CpHMD

The input is a copy of https://github.com/SHervoe-Hansen/Insulin_CpHMD, the data behind
Hervø-Hansen & Matubayasi, ACS Phys. Chem. Au 6, 1102-1114 (2026). Only small files are read:

    monomer/0_preparation/insulin.cpin and the PDB it was built from
    fibril_N/0_preparation/insulin_fibril.cpin and fibril_A_capped_reordered.pdb
    */5_analysis/pH*_calcpka.dat            (cphstats output: fraction protonated per site)

A sparse checkout is enough:

    git clone --depth 1 --filter=blob:none --sparse https://github.com/SHervoe-Hansen/Insulin_CpHMD.git
    cd Insulin_CpHMD
    git sparse-checkout set --no-cone '/*/0_preparation/*.cpin' '/*/0_preparation/*.pdb' '/*/5_analysis/*_calcpka.dat'

Writes assets/data/insulin-glu.json: the deprotonated (charged) fraction of every glutamate at
every simulated pH, for the native monomer and for fibrils of 1 to 7 layers, plus the backbone
trace of the seven-layer model for the 3D view. Layers are numbered
from the centre of the fibril along its axis, as in the paper (-3 to +3 for seven layers).
"""
import glob
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'data', 'insulin-glu.json')
LAYERS = range(1, 8)          # fibril_8 was simulated over part of the pH range only
SPACING = 4.7                 # distance between layers along the fibril axis (Å)


def residues(pdb):
    """Residues in file order: (chain, number, name), with the CA position when there is one."""
    out, ca = [], {}
    for line in open(pdb, encoding='utf-8'):
        if not line.startswith(('ATOM', 'HETATM')):
            continue
        key = (line[21], int(line[22:26]), line[17:20].strip())
        if not out or out[-1] != key:
            out.append(key)
        if line[12:16].strip() == 'CA':
            ca.setdefault(key[0], []).append(tuple(float(line[i:i + 8]) for i in (30, 38, 46)))
    return out, ca


def atoms(pdb, names):
    """Positions of the named atoms: (chain, residue number) -> {atom name: (x, y, z)}."""
    out = {}
    for line in open(pdb, encoding='utf-8'):
        if line.startswith(('ATOM', 'HETATM')) and line[12:16].strip() in names:
            out.setdefault((line[21], int(line[22:26])), {})[line[12:16].strip()] = \
                tuple(float(line[i:i + 8]) for i in (30, 38, 46))
    return out


def frame(ca, axis):
    """An orthonormal frame with the fibril axis as y, from the spread of the structure as x."""
    pts = [p for chain in ca.values() for p in chain]
    mid = centroid(pts)
    # x: the direction, perpendicular to the axis, in which the structure spreads most
    best, bx = -1.0, (1.0, 0.0, 0.0)
    for p in pts:
        v = tuple(a - b for a, b in zip(p, mid))
        along = sum(a * b for a, b in zip(v, axis))
        v = tuple(a - along * b for a, b in zip(v, axis))
        n = math.sqrt(sum(a * a for a in v))
        if n > best:
            best, bx = n, tuple(a / n for a in v)
    bz = (axis[1] * bx[2] - axis[2] * bx[1], axis[2] * bx[0] - axis[0] * bx[2], axis[0] * bx[1] - axis[1] * bx[0])
    return mid, bx, axis, bz


def project(point, mid, basis):
    """A point in the frame's coordinates, rounded to 0.1 Å."""
    v = tuple(a - b for a, b in zip(point, mid))
    return [round(sum(a * b for a, b in zip(v, e)), 1) for e in basis]


def sites(cpin):
    """Titratable sites of a cpin file, as (residue name, 1-based residue index)."""
    text = open(cpin, encoding='utf-8').read()
    return [(name, int(idx)) for name, idx in re.findall(r"'Residue: (\w+) (\d+)'", text)]


def deprotonated(path):
    """Residue index -> deprotonated fraction, from a cphstats calcpka file."""
    out = {}
    for line in open(path, encoding='utf-8'):
        m = re.match(r'\s*(\w+)\s+(\d+)\s*:.*Frac Prot\s+([\d.]+)', line)
        if m:
            out[int(m.group(2))] = round(1.0 - float(m.group(3)), 3)
    return out


def windows(analysis_dir):
    """pH -> calcpka file of one system."""
    out = {}
    for path in glob.glob(os.path.join(analysis_dir, 'pH*_calcpka.dat')):
        out[float(re.search(r'pH([\d.]+)_calcpka', path).group(1))] = path
    return out


def label(chain, number):
    """Fibril models keep insulin's numbering; upper-case chain ids are A-chain fragments."""
    return f"{'A' if chain.isupper() else 'B'}{number}"


def centroid(points):
    return tuple(sum(p[i] for p in points) / len(points) for i in range(3))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.argv[1]

    # The fibril axis, pointing from the first layer of the seven-layer model to its last. All
    # fibril models are cut from the same structure (PDB 8SBD) in one coordinate frame, so the
    # same direction numbers the layers of every model the same way as the paper.
    _, ca7 = residues(os.path.join(src, 'fibril_7', '0_preparation', 'fibril_A_capped_reordered.pdb'))
    first, last = centroid(ca7['A'] + ca7['a']), centroid(ca7['M'] + ca7['m'])
    axis = tuple(b - a for a, b in zip(first, last))
    norm = math.sqrt(sum(x * x for x in axis))
    axis = tuple(x / norm for x in axis)

    all_pH = set()
    data = {'residues': ['A17', 'B13', 'B21'], 'fibrils': {}}

    for n in LAYERS:
        base = os.path.join(src, f'fibril_{n}')
        res, ca = residues(os.path.join(base, '0_preparation', 'fibril_A_capped_reordered.pdb'))
        # A layer is an A-chain fragment (upper-case chain id) and the B-chain fragment after it.
        units, chain_unit = [], {}
        for chain in dict.fromkeys(r[0] for r in res):
            if chain.isupper():
                units.append([chain])
            else:
                units[-1].append(chain)
            chain_unit[chain] = len(units) - 1
        proj = [sum(c * a for c, a in zip(centroid([p for ch in u for p in ca[ch]]), axis)) for u in units]
        mid = sum(proj) / len(proj)
        rel = [(p - mid) / SPACING for p in proj]
        if n % 2:
            layer_of = [int(round(r)) for r in rel]
        else:  # no central layer: ..., -2, -1, +1, +2, ...
            layer_of = [int(math.copysign(math.ceil(abs(r) - 1e-6), r)) for r in rel]
        assert len(set(layer_of)) == n, (n, rel)

        cpin_sites = sites(os.path.join(base, '0_preparation', 'insulin_fibril.cpin'))
        glu = []
        for name, idx in cpin_sites:
            chain, number, resname = res[idx - 1]
            assert resname == name, (n, idx, resname, name)
            if name == 'GL4':
                glu.append((idx, label(chain, number), layer_of[chain_unit[chain]]))

        win = windows(os.path.join(base, '5_analysis'))
        all_pH.update(win)
        values = {}
        for pH in sorted(win):
            frac = deprotonated(win[pH])
            for idx, lab, layer in glu:
                values.setdefault(lab, {}).setdefault(layer, {})[pH] = frac[idx]
        layers = sorted(layer_of)
        data['fibrils'][str(n)] = {'layers': layers, 'values': values}

        if n == 7:
            # Coordinates for the 3D view, in a frame with the fibril axis vertical.
            mid, *basis = frame(ca, axis)
            side = atoms(os.path.join(base, '0_preparation', 'fibril_A_capped_reordered.pdb'), {'CD'})
            trace, glu_xyz = [], []
            for u, unit in enumerate(units):
                for chain in unit:
                    trace.append({'layer': layer_of[u], 'chain': 'A' if chain.isupper() else 'B',
                                  'ca': [project(p, mid, basis) for p in ca[chain]]})
            for idx, lab, layer in glu:
                chain, number, _ = res[idx - 1]
                pos = side.get((chain, number), {}).get('CD')
                glu_xyz.append({'res': lab, 'layer': layer, 'xyz': project(pos, mid, basis)})
            data['structure'] = {'trace': trace, 'glu': glu_xyz,
                                 'note': 'CA trace and glutamate carboxyl carbons of the seven-layer '
                                         'model (PDB 8SBD), in angstrom, fibril axis vertical'}

    # The native monomer (full insulin, PDB 3I40): built from insulin.pdb by tleap. Its residues
    # are numbered on through both chains (B1 is 22), so count within each chain instead.
    base = os.path.join(src, 'monomer')
    res, _ = residues(os.path.join(base, '0_preparation', 'insulin.pdb'))
    chain_start = {}
    for chain, number, _ in res:
        chain_start.setdefault(chain, number)
    glu = []
    for name, idx in sites(os.path.join(base, '0_preparation', 'insulin.cpin')):
        chain, number, resname = res[idx - 1]
        assert resname == name, ('monomer', idx, resname, name)
        if name == 'GL4':
            glu.append((idx, f'{chain}{number - chain_start[chain] + 1}'))
    win = windows(os.path.join(base, '5_analysis'))
    all_pH.update(win)
    mono = {}
    for pH in sorted(win):
        frac = deprotonated(win[pH])
        for idx, lab in glu:
            mono.setdefault(lab, {})[pH] = frac[idx]

    grid = sorted(all_pH)
    data['pH'] = grid

    def series(by_pH):
        return [by_pH.get(pH) for pH in grid]

    for n, sysdata in data['fibrils'].items():
        sysdata['values'] = {lab: [series(by_layer[layer]) for layer in sysdata['layers']]
                             for lab, by_layer in sorted(sysdata['values'].items())}
    data['monomer'] = {lab: series(v) for lab, v in sorted(mono.items())}
    data['source'] = {
        'data': 'https://github.com/SHervoe-Hansen/Insulin_CpHMD',
        'doi': '10.5281/zenodo.19027365',
        'paper': '10.1021/acsphyschemau.6c00045',
        'quantity': 'deprotonated fraction of each glutamate (cphstats), per pH window',
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, separators=(',', ':'))
    print(f'Wrote {os.path.relpath(OUT, ROOT)} ({os.path.getsize(OUT) / 1024:.1f} KB): '
          f'{len(grid)} pH values, monomer {sorted(mono)}, fibrils of {", ".join(data["fibrils"])} layers')


if __name__ == '__main__':
    main()
