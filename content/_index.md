---
title: Computational Multiphysics Laboratory, The University of Queensland
cml:
- index

# ---------------------------------------------------------------------------
# Homepage content (rendered by layouts/_partials/home/custom.html).
# Everything below can be edited without touching templates. Remove a block
# (or leave its list empty) to hide that section.
# Keys are lower_snake_case because Hugo lower-cases front-matter keys.
# ---------------------------------------------------------------------------
home:
  # Taxonomy used to find the group's people, publications and news.
  taxonomy: cml

  hero:
    eyebrow: School of Mechanical and Mining Engineering · The University of Queensland
    title: Computational Multiphysics Laboratory
    tagline: Computational fluid dynamics for the energy, resources and chemical industries.
    summary: >-
      We build and apply advanced numerical models, in particular lattice Boltzmann
      methods, to understand multiphase and non-Newtonian flows, particle suspensions,
      heat transfer and flow through porous and fractured media.
    buttons:
    - label: Our research
      url: /research/
      style: primary
    - label: Publications
      url: /publications/
      style: secondary

  about:
    title: About the group
    # Image: an asset path (themes/*/assets/...) or a page resource given as
    # "<page path>/<file name>".
    image: research/bubbles-annular-pipe.png
    # Optional crop steps (Hugo image Crop specs, applied in order). These trim
    # the colour-bar legends from the render to give a wide banner.
    image_crop:
    - 1740x515 Bottom
    - 1740x395 Top
    image_alt: Simulation visualisation of bubbles along a cylindrical conduit, with the surrounding flow coloured by strain magnitude.
    # TODO: confirm caption.
    caption: Simulation of gas bubbles rising along an annular pipe.
    caption_link: /research/#multiphase-flows
    caption_link_label: Multiphase research

  research:
    title: Research themes
    intro: >-
      Our work spans the physics of complex fluids and the numerical methods
      needed to simulate them at scale.
    more_label: Explore our research
    more_url: /research/
    themes:
    - title: Multiphase and interfacial flows
      anchor: multiphase-flows
      icon: droplet
      blurb: Phase-field lattice Boltzmann models of liquid–gas flows, including bubbles, droplets, Taylor bubbles and wetting in complex geometries.
    - title: Electrochemical cell modelling
      anchor: electrochemical-cells
      icon: cell
      blurb: Pore-scale simulation of liquid and gas transport in the gas diffusion layers of electrolysers, fuel cells and CO2-reduction cells, built from micro-CT images.
    - title: Particle-laden flows and suspensions
      anchor: particle-suspensions
      icon: particles
      blurb: Coupled lattice Boltzmann and discrete element modelling of suspensions, proppant and micro-particle transport, clogging and segregation.
    - title: Clean hydrogen and energy processes
      anchor: hydrogen-energy
      icon: hydrogen
      blurb: Hydrodynamics of molten-media bubble columns for low-emission hydrogen production through methane pyrolysis.
    - title: Non-Newtonian and complex fluids
      anchor: non-newtonian
      icon: viscous
      blurb: Capturing non-Newtonian rheology in simulations, from hydraulic fracturing fluids to blood flow in arterial geometries.
    - title: Flow in porous and fractured media
      anchor: porous-fractured-media
      icon: porous
      blurb: Flow through realistic complex geometries, including synthetic rough fractures and micro-CT images of porous rock.
    - title: Compressible multiphase and shock-driven flows
      anchor: compressible-multiphase
      icon: shock
      blurb: Shock interaction with bubbles and droplets, from bubble collapse in histotripsy treatments to droplet break-up in high-speed flows of alternative fuels.
    - title: Heat transfer and thermocapillary flows
      anchor: heat-transfer
      icon: heat
      blurb: Heat transfer in particle suspensions and nanofluids, and thermocapillary flows driven by surface-tension gradients.
    - title: High-performance computational methods
      anchor: hpc-methods
      icon: gpu
      blurb: GPU-accelerated lattice Boltzmann simulation with TCLB, an open-source MPI+CUDA code co-developed at UQ and Warsaw University of Technology.
      links:
      - label: tclb.io
        url: https://tclb.io

  news:
    title: Latest news
    count: 3
    more_label: All news
    more_url: /news/

  publications:
    title: Recent publications
    count: 5
    max_authors: 6
    more_label: All publications
    more_url: /publications/

  cta:
    title: Research collaboration
    text: >-
      We work with industry, government and academic partners on modelling
      problems in the chemical, energy, resources and biomedical sectors.
    buttons:
    - label: Contact
      url: /contact/
      style: primary
    - label: Opportunities
      url: /join/
      style: secondary
---

The Computational Multiphysics Laboratory (CML), formerly the Modelling Complex Fluids (MCF) group, was founded in 2016 by [A/Prof Christopher Leonardi](people/c-leonardi) and [Dr Travis Mitchell](people/t-mitchell) to bring together a team of researchers interested in the study of complex fluid systems in the energy and resources sector. The group has significant experience in the computational modelling of multiphase systems and has developed advanced capability in capturing non-Newtonian effects, particle suspensions, realistic complex geometries (synthetic rough fractures and microCT porous media), heat transfer, bubble/droplet dynamics, shock-driven compressible multiphase flows and transport in electrochemical devices. As a team, we seek to contribute to the development of innovative solutions that drive progress in the chemical, energy, and resource industries.
