---
title: 'For students'
eyebrow: 'Students'
heading: 'A pH project in the Matubayasi Laboratory'
lede: >-
  This page is for students in the Matubayasi Laboratory, or about to join it, who are thinking
  about a project on pH.
summary: 'How students in the Matubayasi Laboratory can do a project on pH and protein assembly, with example projects, a first-month checklist and a reading list.'
layout: 'prose'
---

[日本語の説明はこちら](/ja/)

## How it works

You join the Matubayasi Laboratory in the usual way, through the laboratory assignment in the
fourth year or the entrance examination for the master's programme. If you choose a pH project,
we agree on it together with Prof. Matubayasi, and I supervise the research from day to day. You
present at the laboratory meetings and write your thesis like everyone else in the laboratory.

You do not need to know anything about simulations before you start. What matters more is
curiosity about why molecules behave as they do, and a willingness to learn some programming.

## Examples of projects

These are examples of the kind of project we do. Your own project is decided when you start.

- **Titrating a small protein.** Compute the pK<sub>a</sub> values of a small protein with
  Protonica and compare them with NMR measurements. A good first project, because the answer can
  be checked against experiment. *Bachelor's.*
- **Adding to our software.** Add a feature to Protonica or PRIME and test it on a system where
  the answer is known. For students who like programming. *Bachelor's or master's.*
- **pH and assembly.** Compute how the free energy of association of two proteins, or of a short
  piece of fibril, changes with pH, and find the residues responsible. *Master's.*

## Your first month

1. Set up your accounts on the laboratory's computers.
2. If you have not used them before, learn the basics of the Linux command line and Python.
3. Run a short molecular dynamics simulation of a small protein in water with OpenMM, from the
   structure file to the analysis.
4. Run the Protonica quick start on the [Software page](/software/#protonica). The code is not
   public yet, so ask me for access. The aspartate is simulated at its pK<sub>a</sub>, so it
   should be protonated about half of the time. Check that it is.
5. Read the first three papers below and bring your questions.
6. Agree on the first goal of your project, and on when we look at the results together.

## What to read first

1. C. N. Pace, G. R. Grimsley and J. M. Scholtz,
   [Protein ionizable groups: pK values and their contribution to protein stability and solubility](https://doi.org/10.1074/jbc.R800080200),
   *J. Biol. Chem.* **284**, 13285–13289 (2009). Why the charges on a protein matter, in a few
   pages.
2. W. Chen, B. H. Morrow, C. Shi and J. K. Shen,
   [Recent development and application of constant pH molecular dynamics](https://doi.org/10.1080/08927022.2014.907492),
   *Mol. Simul.* **40**, 830–838 (2014). A short review of the methods.
3. J. Mongan, D. A. Case and J. A. McCammon,
   [Constant pH molecular dynamics in generalized Born implicit solvent](https://doi.org/10.1002/jcc.20139),
   *J. Comput. Chem.* **25**, 2038–2048 (2004). Protonation states that change by Monte Carlo
   moves during the simulation, as in Amber.
4. J. M. Swails, D. M. York and A. E. Roitberg,
   [Constant pH replica exchange molecular dynamics in explicit solvent using discrete protonation states: implementation, testing, and validation](https://doi.org/10.1021/ct401042b),
   *J. Chem. Theory Comput.* **10**, 1341–1352 (2014). Dynamics in explicit water, with
   protonation changes still evaluated in implicit solvent, and replica exchange across pH. One
   of the two titration engines in Protonica uses this scheme.
5. Y. Chen and B. Roux,
   [Constant-pH hybrid nonequilibrium molecular dynamics–Monte Carlo simulation method](https://doi.org/10.1021/acs.jctc.5b00261),
   *J. Chem. Theory Comput.* **11**, 3919–3931 (2015). Protonation changes made gradually, by
   nonequilibrium switching, the kind of move the other engine in Protonica makes.
6. M. R. Shirts and J. D. Chodera,
   [Statistically optimal analysis of samples from multiple equilibrium states](https://doi.org/10.1063/1.2978177),
   *J. Chem. Phys.* **129**, 124105 (2008). MBAR, the estimator PRIME is built on.
7. S. Hervø-Hansen and N. Matubayasi,
   [Characterization of the pH-dependent stabilizing forces of insulin's native and fibril states](/publication/insulin_characterization/),
   *ACS Phys. Chem. Au* **6**, 1102–1114 (2026). Where our work on insulin starts.

## Questions

Come by the office, or [write to me](/contact/). A short email is enough.
