---
title: The 40th Annual Meeting of the Molecular Simulation Society of Japan (MSSJ 2026)
# Short link for posters and slides: hervoe.dk/mssj26. Never change it once printed.
short: mssj26
slug: mssj-2026

event: The 40th Annual Meeting of the Molecular Simulation Society of Japan (MSSJ 2026)
event_url: https://pub.confit.atlas.jp/en/event/mssj40

location: Centennial Hall, Kyushu University School of Medicine
address:
  city: Fukuoka
  country: Japan

presentation_kind: 'Talk & poster'
presentation_title: 'pH-Dependent Free Energies and Molecular Mechanism of Insulin Fibrillation from Protonation Ensemble Statistics'
summary: 'A talk on PRIME, our estimator for pH-dependent free energies, and a poster on the free energies and mechanism of insulin fibrillation.'

# Abstract as submitted to the meeting (it uses the earlier name of PRIME).
abstract: |-
  Protonation equilibria play a central role in regulating protein aggregation, yet connecting
  protonation-state fluctuations to pH-dependent free energies and molecular mechanisms remains a
  major challenge in computational biophysics. Here, we present a unified framework that links
  protonation ensembles, thermodynamic stability, and atomic mechanisms using constant-pH molecular
  dynamics (CpHMD).

  Treating protons as exchanged with a reservoir at chemical potential $\mu_{\mathrm{H}^+}$, we
  partition the proton configuration space into disjoint regions, one per protonation state, and
  integrate out the proton coordinates. This replaces explicit proton positions with site
  occupancies $\mathbf{n} = \{n_i\}$, $n_i \in \{0, 1\}$, and defined the semi-grand canonical
  distribution that CpHMD samples,

  $$P(\boldsymbol{\psi}, \mathbf{X}, \mathbf{n}) = \frac{e^{-\beta U(\boldsymbol{\psi}, \mathbf{X}, \mathbf{n})} \prod_i e^{\beta \mu_{\mathrm{H}^+} n_i}}{\sum_{\mathbf{n}} \int d\boldsymbol{\psi} \int d\mathbf{X}\, e^{-\beta U(\boldsymbol{\psi}, \mathbf{X}, \mathbf{n})} \prod_i e^{\beta \mu_{\mathrm{H}^+} n_i}} \tag{1}$$

  where $\boldsymbol{\psi}$ and $\mathbf{X}$ are the solute and solvent coordinates. We sample
  Eq. (1) by alternating molecular dynamics in $(\boldsymbol{\psi}, \mathbf{X})$ with Metropolis
  Monte Carlo moves in $\mathbf{n}$. The unknown standard chemical potential of the proton is
  eliminated by requiring a reference system to reproduce experimental protonation equilibria,
  giving for a move $\mathbf{n} \to \mathbf{n}'$ with $\nu_i = n_i' - n_i$

  $$\begin{aligned} P_{\mathrm{acc}}(\mathbf{n} \to \mathbf{n}') = \min\Big\{ 1,\ \exp\Big[ -\beta \Big( &\Delta U \\ &+ \sum_i \nu_i \big[ k_{\mathrm{B}} T \ln 10 \, ( \mathrm{pH} - \mathrm{p}K_{a,i}^{\mathrm{ref}} ) + \Delta G_{\mathrm{A}^-,i}^{\mathrm{ref}} \big] \Big) \Big] \Big\}, \end{aligned}$$

  where $\Delta U$ is the energy change of the move and $\mathrm{p}K_{a,i}^{\mathrm{ref}}$ and
  $\Delta G_{\mathrm{A}^-,i}^{\mathrm{ref}}$ are reference values for the corresponding model
  compound. Because $\mu_{\mathrm{H}^+}$ enters Eq. (1) only through $N = \sum_i n_i$, the
  protonation number ($N$) is a sufficient statistic for the pH-dependent free energy.

  Building on this, we introduce PRIME (Protonation-state Reweighting in Multi-pH Ensembles), a
  statistically optimal estimator that extracts pH-dependent free energies directly from CpHMD
  simulations. By reweighting the full protonation-number distributions across multiple pH
  conditions rather than only their first moment, PRIME eliminates the discretization errors of
  conventional thermodynamic integration.

  Using this framework, we investigate the pH-dependent fibrillation of human insulin, relating
  protonation statistics directly to free-energy differences between native and fibrillar states.
  Application to insulin assemblies reveals a non-monotonic free-energy landscape with a stability
  crossover near pH 5.5, consistent with experimental observations that fibrillation is favored
  under acidic and weakly acidic conditions. Larger fibrillar assemblies exhibit increasingly
  favorable free energies, indicating protonation-mediated stabilization strengthens with
  self-association.

  To uncover the molecular origin of this behavior, we characterized protonation equilibria from
  native insulin to extended fibrils. Whereas native and fibrillar folded monomers exhibit largely
  independent titration behavior, self-association induces strong electrostatic coupling between
  neighboring glutamate residues aligned along the fibril axis. These interactions generate
  cooperative, multistep protonation equilibria, spatially correlated charge distributions, and
  collective electrostatic frustration that cannot be explained by solvent accessibility alone. The
  resulting charge redistribution stabilizes fibrillar assemblies at low pH while progressively
  weakening inter-monomer cohesion upon deprotonation.

  Together, these results establish a direct connection between protonation-state statistics,
  pH-dependent free energies, and atomistic mechanisms. More broadly, they provide a foundation for
  studying pH-dependent biomolecular equilibria, where self-association represents only one case
  within a wider class of protonation-coupled processes.

date: '2026-12-07'
date_end: '2026-12-09'
all_day: true
publishDate: '2026-12-07'

authors: []
tags: []
featured: true

image:
  caption: 'Top of poster B-145P. Image credit: **Stefan Hervø-Hansen**'
  focal_point: Top

url_code: ''
# The poster lives in this folder; a file name here becomes the Poster button.
url_pdf: 'Poster_MSSJ2026.pdf'
url_slides: ''
url_video: ''
---

I presented this work twice at the 40th Annual Meeting of the Molecular Simulation Society of
Japan (第40回分子シミュレーション討論会). Poster B-145P shows the free energies of insulin
fibrillation and their molecular mechanism. Talk B-309L, on Wednesday 9 December (Parallel B,
Hall 1/2), was on the method behind the free energies, [PRIME](/software/#prime).

{{% callout note %}}
Click on the **Poster** button above to view the poster.
{{% /callout %}}
