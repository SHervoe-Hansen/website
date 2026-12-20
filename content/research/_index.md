---
title: 'Research'
math: true
eyebrow: 'Research'
heading: 'pH and protein self-assembly'
lede: >-
  Protein fibrils that are stable at one pH can fall apart at another. We want to understand why
  at the level of individual protons, and to use what we learn to design fibrillar materials
  whose stability can be tuned with pH.
summary: >-
  Constant-pH simulation, free energies along the pH dimension, and pH-stabilized protein fibrils.

origin:
  title: 'A subgroup of the Matubayasi Laboratory'
  body: |-
    The pH & Assembly Subgroup is a spin-off within the
    [Matubayasi Laboratory](http://www.cheng.es.osaka-u.ac.jp/matubayasi/english/index.html) at
    The University of Osaka. The laboratory studies how salts, urea and other co-solvents change
    solvation and aggregation, using molecular simulation and the energy-representation theory of
    solvation.

    pH acts on a protein in a different way from a co-solvent. It changes the protonation states
    of the protein's titratable groups, and at most pH values of interest the protons are far too
    dilute to include explicitly in a simulation. Simulating the effect of pH therefore needs
    constant-pH methods and a free-energy analysis made for them. That is what the subgroup works
    on, with insulin fibrils as the current application.

themes:
  - id: constant-ph
    number: '01'
    kicker: 'Methods & software'
    title: 'Constant-pH simulation'
    body: |-
      In a constant-pH simulation the protonation state of each titratable site is sampled
      together with the structure. We use pH-replica-exchange molecular dynamics (pH-REMD), in
      which molecular dynamics samples the coordinates of the protein and solvent and Metropolis
      Monte Carlo moves change the discrete protonation states. Every replica runs at its own pH.
      Replicas at neighbouring pH values periodically try to swap their pH, so a conformation
      reached at one pH can carry over to the others.

      Our insulin simulations so far were run with Amber. We are also writing our own constant-pH
      engine for OpenMM, [Protonica](/software/), which is still in pre-release.
    questions:
      - 'How do neighbouring titratable sites in an assembly couple their protonation?'
      - 'Which conformations are only accessible at particular protonation states?'
    figure:
      partial: 'figures/ph-remd.html'
      caption: >-
        Schematic of pH-REMD with six replicas from pH 2 to 7. The titratable sites lose their
        protons as the pH rises.
    pubs_theme: 'ph'

  - id: free-energy
    number: '02'
    kicker: 'Theory & analysis'
    title: 'Free energies along the pH dimension'
    body: |-
      Any equilibrium that changes how many protons a molecule binds depends on pH. By the
      linkage relation, the slope of the free-energy difference with respect to pH is set by how
      many more protons, on average, one state binds than the other:

      $$\frac{\partial \Delta G}{\partial\, \mathrm{pH}} = \ln 10 \; RT \; \Delta\langle N_{\mathrm{H}} \rangle$$

      To compute these free energies we developed [PRIME](/software/#prime) (Protonation-number
      Reweighting in Multi-pH Ensembles), which is the multistate Bennett acceptance ratio (MBAR)
      specialized to the semi-grand ensemble of protons. The pH windows of a constant-pH
      simulation differ only through the number of bound protons, so PRIME works from that number
      alone, recorded in every frame. Energies, coordinates and site assignments are not needed.
      Thermodynamic integration uses only the average protonation number of each window (the
      Hermite rule adds the variance), while PRIME uses the whole distribution. It returns free
      energies, titration curves and protonation-number distributions at any pH, including pH
      values that were never simulated.
    questions:
      - 'At which pH does self-assembly become favourable, and by how much?'
      - 'How does this change as the assembly grows?'
    figure:
      partial: 'figures/free-energy.html'
      caption: >-
        Schematic curves, not simulation data. Top: the extra protons bound by the fibril
        compared with the monomer, Δ⟨N<sub>H</sub>⟩. Bottom: the fibrillation free energy
        relative to pH 2, which rises most steeply where Δ⟨N<sub>H</sub>⟩ is largest.
    pubs_theme: 'methods'

  - id: fibrils
    number: '03'
    kicker: 'Application to insulin'
    title: 'pH-stabilized fibrils'
    body: |-
      Insulin forms fibrils under acidic or stressed conditions, and the fibrils are
      pharmacologically inactive, so fibrillation is a major challenge for insulin as a drug. It
      is also a classic model of pH-dependent amyloid formation.

      We have simulated the native monomer and fibrils of increasing size at constant pH. When
      the chain takes the fibril fold, partial desolvation and weaker screening raise the
      pK<sub>a</sub> values of its acidic residues, that of glutamate B13 by about one unit. Once
      chains stack, the glutamates lined up along the fibril axis couple electrostatically and
      titrate cooperatively, in several steps. Those in the middle of the stack lose their protons
      first, even though they sit in the partly solvent-shielded fibril core.

      At weakly acidic pH, charged and neutral glutamates alternate along the axis. This
      alternating protonation network buffers the electrostatic frustration between them, and the
      monomers keep their contacts. As the pH rises and more glutamates lose their protons, the
      contacts between the monomers are gradually lost and the fibril weakens.
    questions:
      - 'Which residues control the pH window in which a fibril is stable?'
      - 'Can sequence changes move that window on purpose?'
    try:
      url: '/research/fibril-explorer/'
      label: 'Titrate a fibril yourself'
    figure:
      page: '/publication/insulin_characterization'
      resource: 'featured.*'
      caption: >-
        Order in which the glutamates titrate along an insulin fibril. Those in the middle of the
        stack (red) titrate first and those at the ends (blue) last. From Hervø-Hansen &
        Matubayasi, *ACS Phys. Chem. Au* (2026).
    pubs_theme: 'assembly'

  - id: solvation
    number: '04'
    kicker: 'Background'
    title: 'Solvation & co-solvent effects'
    body: |-
      Our pH work grows out of earlier studies of how salts and co-solvents change solvation,
      done with molecular dynamics and the energy-representation theory of solvation. For
      caffeine with salts from different parts of the Hofmeister series, and later for
      *n*-alcohols and *n*-alkanes, we split the solvation free energy into contributions from
      anions, cations and water, and into direct-interaction and excluded-volume parts. We still use
      this kind of decomposition. More recently we formulated a way to compute how the excess
      chemical potential of a flexible solute changes with the solvent conditions.
    pubs_theme: 'solvation'
---

For experimental groups: [what we compute, and how it can be measured](/research/experiments/).
