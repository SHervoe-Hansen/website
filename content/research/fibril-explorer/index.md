---
title: 'Titrate an insulin fibril'
eyebrow: 'Research · Interactive'
heading: 'Titrate an insulin fibril'
lede: >-
  Move the pH and watch which glutamates of an insulin fibril lose their protons. The numbers come
  from our constant-pH simulations of fibril models one to seven layers long.
summary: 'An interactive view of how the glutamates of an insulin fibril titrate, layer by layer, from constant-pH simulations.'
layout: 'explorer'
short: fibril
---

## What you are looking at

Each row is one layer of the stack: the fibril-core part of one insulin molecule. The layers sit
4.7 Å apart along the fibril axis and are numbered from the middle. Each circle is a glutamate,
and its filled part is the fraction of the simulation, at the pH you have chosen, in which that
glutamate has lost its proton and carries a negative charge.

In a single insulin molecule the glutamates titrate more or less independently. In the fibril,
the glutamates of neighbouring layers sit close together along the axis and feel each other's
charge, so their titration becomes cooperative and goes in steps. The layers in the middle lose
their protons first, even though they are the least exposed to water, and the two end layers keep
theirs longest. Glu B13 shows this most clearly: in the middle layer of the seven-layer model it
is charged about three quarters of the time even at pH 0, while the same glutamate one layer up
or down is charged only a quarter to a third of the time.

The three glutamates do not all behave alike, and Glu B21 is the exception: its copy in the middle
layer is the last of the seven to lose its proton. The two ends of the stack are not equivalent
either, because every molecule points the same way along the axis, so layers +2 and −2, say, need
not agree.

Click a glutamate to plot its titration curve. The same glutamate in the other layers is drawn in
grey, and in the native, folded monomer as a dashed line. Insulin's fourth glutamate, A4, lies
outside the part of the chain that forms the fibril core, so it is in the monomer data of our
paper but not in the fibril models here.

## Where the numbers come from

We ran constant-pH molecular dynamics with replica exchange across pH in Amber: the dynamics in
explicit water, the protonation changes evaluated in implicit solvent. The pH windows run from 0
to 13.5 in steps of 0.5, and from pH 2 for the native monomer. The fibril models are cut from the
cryo-EM structure of an insulin fibril (PDB 8SBD); each layer holds residues A5–A20 and B5–B27 of
one molecule, with capped chain ends. The native monomer is PDB 3I40. The details are in
[our paper](/publication/insulin_characterization/) (*ACS Phys. Chem. Au* **6**, 1102–1114, 2026),
and the simulations and their analysis are on
[GitHub](https://github.com/SHervoe-Hansen/Insulin_CpHMD) and
[Zenodo](https://doi.org/10.5281/zenodo.19027365).
