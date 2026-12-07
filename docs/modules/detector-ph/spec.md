---
title: "Detector: pH-Sensing"
subtitle: "Module Specification"
status: draft
site:
    hide-toc: true
    numbered_references: false
---

:::{attention} 🚧 Draft
This page is a work in progress and not yet ready for use.
:::

(detector-ph-overview)=
# Overview

The pH-Sensing Detector detects acidic pH (about pH 6.5) and expresses a downstream target gene in response. Two oligonucleotides in a duplex act as the sensor: (1) the pH-responsive ssDNA, a triplex-forming strand that releases (2) a trigger ssDNA upon acidification. These strands modulate the repression of the downstream gene by a toehold switch sequence. The length of complimentary sequence between the pH-responsive strand and the trigger strand sets the pH at which the trigger is released ([Hwang et al., 2025](https://doi.org/10.1101/2025.11.16.688650)). The trigger can then bind the toehold switch, activating translation of the target gene.

(detector-ph-reference-composition)=
# Reference Composition

:::::{tab-set}

::::{tab-item} DNA

:::{table} DNA of the pH-Sensing Detector.
:label: comp-detector-ph-dna

| Name | Length | Supply | File |
| --- | --- | --- | --- |
| `pH-responsive-ssDNA-2` | 49 nt | Single-stranded oligo, annealed with the trigger strand | [pH-responsive-ssDNA-2.gb](https://github.com/nucleus-eng/DNA/blob/bf3d5aeea79c652b3f7af08f32409dbc7b3431b0/detectors/detector-ph/pH-responsive-ssDNA-2.gb) |
| `trigger-ssDNA-3` | 36 nt | Single-stranded oligo, annealed with the pH-responsive strand | [trigger-ssDNA-3.gb](https://github.com/nucleus-eng/DNA/blob/bf3d5aeea79c652b3f7af08f32409dbc7b3431b0/detectors/detector-ph/trigger-ssDNA-3.gb) |
| `pT7-toehold9-PLA1-linear` | 1203 bp | Linear DNA template, added to the reaction at 2 nM | [pT7-toehold9-PLA1-linear.gb](https://github.com/nucleus-eng/DNA/blob/bf3d5aeea79c652b3f7af08f32409dbc7b3431b0/effectors/detector-ph/pT7-toehold9-PLA1-linear.gb) |
| `pT7-toehold9-deGFP-linear` | 918 bp | Linear DNA template with deGFP as the downstream gene, added to the reaction at 2 nM | [pT7-toehold9-deGFP-linear.gb](https://github.com/nucleus-eng/DNA/blob/bf3d5aeea79c652b3f7af08f32409dbc7b3431b0/reporters/detector-ph/pT7-toehold9-deGFP-linear.gb) |
:::

::::

::::{tab-item} Cytosol

:::{table} Components of the pH-Sensing Detector in a cell-free reaction. The pH-responsive strand and the trigger strand are annealed at 3:1 molar ratio before they are added.
:label: comp-detector-ph-cytosol

| Component | Design concentration |
| --- | --- |
| Trigger ssDNA | 4.8 µM |
| pH-responsive ssDNA | 14.4 µM |
| Toehold-switch DNA template | 2 nM |
:::

::::

:::::

(detector-ph-expected-behavior)=
# Expected Behavior

(detector-ph-cytosols)=
## Cytosols

The toehold switch is expected to express the downstream gene only when the trigger strand is released. In Nucleus Cytosol at neutral pH, a linear `pT7-toehold9-deGFP-linear` template (the DevNote calls it toehold-pHtdGFP) at 2 nM expressed [deGFP](../reporter-degfp/spec.md). GFP fluorescence was read in a plate reader over 6 h at 37 °C ([Toehold switch-enabled translation regulation verified in Nucleus Cytosol](https://devnotes.nucleus.engineering/articles/chicago-m1-5-2)).

(detector-ph-requirements)=
# Requirements

Requires pT7 transcription and translation (e.g. [Base Cytosol](../base-cytosol/spec.md)).

(detector-ph-implementations)=
# Implementations

- [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md)

(detector-ph-processes)=
# Processes

- [Anneal pH Trigger Duplex](../../processes/anneal-ph-trigger-duplex/main.md) anneals the pH-responsive strand and the trigger strand.

(detector-ph-constituent-modules)=
# Constituent Modules

- [Base Cytosol](../base-cytosol/spec.md) — the cytosol the other constituents are added to

# Supported by

[DevNotes](https://devnotes.nucleus.engineering) that support this specification include:

::::{grid} 1 1 1 1
:class: devnote-cards

:::{card} Two Vesicle Colorimetric pH Sensor System
:link: https://devnotes.nucleus.engineering/articles/01a0ea82-2101-7fed-82f9-1d8ef9258009
:footer: Sung-Won Hwang, Samuel Chen, Allen P. Liu · DevStudio 2026

![](https://pub.curvenote.com/01a1659e-fe19-7cd1-8542-37ff98753726/public/overview-schematic-a686967b8ee4691359ab0bc0bd9be620.webp)
:::

::::
