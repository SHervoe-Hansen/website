---
title: 7th International Conference on Molecular Simulation (ICMS 2026)
# Short link for posters and slides: hervoe.dk/icms26. Never change it once printed.
short: icms26
slug: icms-2026

event: 7th International Conference on Molecular Simulation (ICMS 2026)
event_url: https://www.iisc.ac.in/events/7th-international-conference-on-molecular-simulation-icms-2026/

location: J. N. Tata Auditorium, Indian Institute of Science
address:
  city: Bengaluru
  country: India

presentation_kind: 'Talk'
presentation_title: 'pH-Dependent Free Energies and Molecular Mechanism of Insulin Fibrillation from Protonation Ensemble Statistics'
summary: 'Contributed talk on the pH dependence of insulin fibrillation, with free energies computed by PRIME from constant-pH simulations.'

# Abstract as submitted to ICMS 2026 (it uses the earlier name of PRIME).
abstract: |-
  Protonation equilibria play a central role in regulating protein aggregation, yet connecting
  protonation-state fluctuations to pH-dependent free energies and molecular mechanisms remains a
  major challenge in computational biophysics. Here, we present a unified framework that links
  protonation ensembles, thermodynamic stability, and atomic mechanisms using constant-pH molecular
  dynamics (CpHMD).

  First, we introduce PRIME (Protonation-state Reweighting in Multi-pH Ensembles), a statistically
  optimal estimator that extracts pH-dependent free energies directly from CpHMD simulations. By
  utilizing the full protonation-state distributions across multiple pH conditions, PRIME eliminates
  discretization errors associated with conventional thermodynamic integration and utilizes the
  entire sampled protonation distribution rather than just its first moment.

  Using this framework, we investigate the pH-dependent fibrillation of human insulin. Within the
  semi-grand canonical ensemble of protons, we establish a direct relationship between protonation
  statistics and pH-dependent free-energy differences between native and fibrillar states.
  Application to insulin assemblies reveals a non-monotonic free-energy landscape with a stability
  crossover near pH 5.5, consistent with experimental observations that fibrillation is favored
  under acid and weakly acidic conditions. Larger fibrillar assemblies exhibit increasingly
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

# Conference dates; the talk itself was on 5 October.
date: '2026-10-04'
date_end: '2026-10-08'
all_day: true
publishDate: '2026-10-04'

authors: []
tags: []
featured: true

image:
  caption: 'Insulin fibril (cryo-EM structure, PDB 8SBD) and a close-up of its stacked glutamates. Image credit: **Stefan Hervø-Hansen**'
  focal_point: Center

url_code: ''
url_pdf: ''
url_slides: ''
url_video: ''
---

I gave a contributed talk in the Main Auditorium on Monday 5 October 2026, in Parallel Session I
(*Biological Systems and Medicine*). The free-energy estimator from the talk has since been
released as [PRIME](/software/#prime), under the full name Protonation-number Reweighting in
Multi-pH Ensembles.
