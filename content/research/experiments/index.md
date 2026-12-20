---
title: 'Working with experimentalists'
eyebrow: 'Research'
heading: 'What we compute, and how it can be measured'
lede: >-
  Our simulations predict quantities that can be measured in the laboratory. This page lists them
  next to the experiments that test them, for experimental groups thinking about working with us.
summary: 'The quantities our constant-pH simulations predict, the experiments that measure them, and what we need to compare the two.'
layout: 'prose'
math: true
---

A constant-pH simulation follows the protonation state of every titratable site at every pH we
simulate. From that record we get the pK<sub>a</sub> of each site, titration curves, and free
energies as a function of pH. Each of these has an experimental counterpart.

## Protons and free energy

When a protein folds, binds a partner or joins a fibril, it often takes up or releases protons.
The linkage relation connects the pH dependence of ΔG to Δ⟨N<sub>H</sub>⟩, the protons bound in
the final state minus those bound in the initial state:

$$\frac{\partial \Delta G}{\partial\, \mathrm{pH}} = \ln 10 \; RT \; \Delta\langle N_{\mathrm{H}} \rangle$$

If you measure an equilibrium constant or a free energy at several pH values, the slope of ΔG
(or log K) against pH tells you how many protons are taken up or released. That number is what we compute, and we can say
which residues they come from. At 25 °C, one proton more or less changes ΔG by about
5.7 kJ mol<sup>−1</sup> per pH unit.

## What we compute, and what measures it

| From the simulation | Measured by |
|---|---|
| pK<sub>a</sub> values of single residues, and how they shift in the folded protein or the fibril | NMR titrations (solid-state NMR for fibrils); infrared spectra give the protonated fraction of all carboxyl groups together, since COOH and COO<sup>−</sup> absorb at different frequencies |
| Titration curve and net charge of the whole protein | Potentiometric (acid–base) titration |
| Protons taken up or released on binding or assembly, Δ⟨N<sub>H</sub>⟩ | ITC in buffers with different heats of ionization, or the pH dependence of the binding constant through the linkage relation |
| How the free energy of assembly changes with pH, ΔG(pH) − ΔG(pH<sub>ref</sub>) | Solubility or critical concentration against pH; stability from thermal or chemical denaturation at several pH values |
| The residues behind the pH dependence | Mutants that remove a titratable group, for example Glu → Gln, and how the pH dependence changes |
| Which contacts in a fibril survive a change of pH | Cryo-EM or solid-state NMR structures at more than one pH, and how much fibril remains at equilibrium after a pH jump |

## What helps us compare

- The sequence and, if there is one, a structure: a PDB entry or a model.
- The conditions: pH range, temperature, ionic strength and buffer.
- What you measured, with its uncertainty, so that we compare like with like.

## What the simulations can add

- A pK<sub>a</sub> for every titratable residue, and which ones are shifted.
- The residues that drive the pH dependence, as candidates for mutation.
- Predictions you can test, such as what should happen at a pH or with a mutant you have not
  measured yet.

## Limits

Simulations do not replace measurements. Their accuracy is limited by the force field, by the
reference pK<sub>a</sub> values of the model compounds, and by how well the simulation samples
the structure. For hen egg-white lysozyme, Protonica's pK<sub>a</sub> values differ from the
measured ones by about 1.1 units (root-mean-square error).
Fibrils are large and expensive to simulate, and a simulation covers microseconds at most, far
less than an aggregation experiment, so we compare equilibrium quantities rather than kinetics.

If you have data that could test these predictions, or a system where pH matters, please
[get in touch](/contact/).
