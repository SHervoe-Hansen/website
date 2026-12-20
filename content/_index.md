---
# Home page. Text fields accept Markdown.
title: 'Home'

hero:
  eyebrow: 'pH & Assembly Subgroup · Matubayasi Laboratory · The University of Osaka'
  title: 'How pH *makes* and *breaks* protein fibrils'
  lede: >-
    We develop constant-pH simulation methods and free-energy theory along the pH dimension to
    understand pH-stabilized fibrillar materials, and in the longer term to design them. Our model
    system is the insulin fibril.
  primary:
    label: 'Our research'
    url: '/research/'
  secondary:
    label: 'The group'
    url: '/group/'
  figure_caption: >-
    Schematic. Acidic residues stay protonated up to a higher pH in the fibril than in the
    monomer. The difference in bound protons, Δ⟨N<sub>H</sub>⟩, sets how the free energy of
    fibrillation changes with pH.

why:
  eyebrow: 'Why pH needs its own methods'
  stat: '1 in 550 million'
  stat_caption: 'water molecules is a hydronium ion at pH 7.'
  body: |-
    Co-solvents such as salts and urea affect protein aggregation by changing how proteins are
    solvated, and they can be included explicitly in a simulation. pH is different. It acts
    through the protonation states of the protein itself, switching the charge of each titratable
    site on or off.

    Because pH is a logarithmic scale, the protons are extremely dilute. At pH 7, a simulation box
    would need to be about 250 nm across, roughly 16,000 times the volume of a typical 10 nm
    protein simulation box, to hold a single hydronium ion. Constant-pH molecular dynamics avoids
    this by letting each titratable site exchange protons with a reservoir held at fixed pH, so no
    hydronium ions are needed in the box.

themes:
  - number: '01'
    title: 'Constant-pH simulation'
    text: >-
      pH-replica-exchange molecular dynamics alternates the motion of protein and solvent with
      Monte Carlo moves between protonation states, so the charges and the structure can adjust to
      each other. We are developing Protonica, our own constant-pH engine for OpenMM.
    url: '/research/#constant-ph'
  - number: '02'
    title: 'Free energies along pH'
    text: >-
      With PRIME we turn the protonation numbers sampled in constant-pH simulations into free
      energies as a function of pH, ΔG(pH), also at pH values that were never simulated.
    url: '/research/#free-energy'
  - number: '03'
    title: 'pH-stabilized fibrils'
    text: >-
      In insulin fibrils, the glutamates stacked along the fibril axis are coupled electrostatically
      and titrate cooperatively, in several steps. As they deprotonate, electrostatic frustration
      builds up and contacts between the monomers are gradually lost. We want to understand which
      residues set the pH window in which a fibril is stable.
    url: '/research/#fibrils'

# Banner at the bottom of the home page.
cta:
  title: 'Students and collaborators'
  text: >-
    Students in the Matubayasi Laboratory who would like to work on a pH project, and experimental
    groups that measure pH-dependent aggregation, are welcome to write to me.
  label: 'Contact'
  url: '/contact/'
---
