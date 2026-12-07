---
title: "Substrate LUV: CPRG"
subtitle: "Module Specification"
status: draft
site:
    hide-toc: true
    numbered_references: false
---

:::{attention} 🚧 Draft
This page is a work in progress and not yet ready for use.
:::

(substrate-cprg-luv-overview)=
# Overview

`Substrate LUV: CPRG` is part of the [Color Reporter Module](../reporter-color-change/spec.md) and encapsulates the chromogenic substrate chlorophenol red-β-D-galactopyranoside (CPRG) in large unilamellar vesicles (LUVs) in a POPC/cholesterol membrane. Intact LUVs keep CPRG inside. Lysis (such as from [phospholipase A1](../lysis-pla1/spec.md)) disrupts the membrane and releases CPRG into the outer solution where it is converted by [β-galactosidase](../reporter-lacz-enzyme/spec.md) to the yellow CPRG into the purple chlorophenol red (CPR). The LUVs are made by [Encapsulation: Freeze-Thaw](../../processes/encapsulate-freeze-thaw/main.md). [Substrate SUV: CPRG](../substrate-cprg-suv/spec.md) is an alternative that is additionally passed through a 400 nm filter, resulting in smaller liposomes.

(substrate-cprg-luv-reference-composition)=
# Reference Composition

:::::{tab-set}

::::{tab-item} Inner solution

:::{table} Inner solution of Substrate LUV: CPRG.
:label: comp-substrate-cprg-luv-inner-solution

| Component | Stock concentration | Final concentration | Volume for one preparation (µL) |
| --- | --- | --- | --- |
| CPRG | 30 mg/mL | 14.25 mg/mL | 237.5 |
| Optiprep | 1000 mL/L | 100 mL/L | 50 |
| Tris 1 M, HEPES, 1.15 M buffer stock | 2520 mOsm/kg | 1071 mOsm/kg | 212.5 |
| Total volume (µL) | | | 500 |
:::

The Tris 1 M, HEPES, 1.15 M buffer stock is 1 M Tris and 1.15 M HEPES at pH 8, about 2520 mOsm/kg, measured. The 1071 mOsm/kg is the contribution of the buffer stock to the inner solution.
::::

::::{tab-item} Membrane

:::{table} Membrane. Volumes are for the lipid stocks that make 2 µmol of total lipid.
:label: comp-substrate-cprg-luv-membrane

| Component | Target (mmol/mol) | Molecular Weight (g/mol) | Stock concentration (mg/mL) | Volume to add (µL) |
| --- | --- | --- | --- | --- |
| POPC | 899.1 | 760.076 | 25 | 54.67 |
| Cholesterol | 99.9 | 386.654 | 50 | 1.55 |
| Liss-Rhod PE | 1 | 1301.71 | 1 | 2.60 |
:::
::::

::::{tab-item} Outer solution

:::{table} Outer solution (pH about 8, its osmolarity between 1170 mOsm/kg and 1180 mOsm/kg).
:label: comp-substrate-cprg-luv-outer-solution

| Component | Concentration |
| --- | --- |
| Tris 1 M, HEPES, 1.15 M buffer stock | 466.7 mL/L |
:::

The Tris 1 M, HEPES, 1.15 M buffer stock is 1 M Tris and 1.15 M HEPES at pH 8, about 2520 mOsm/kg, measured.
::::

:::::

(substrate-cprg-luv-expected-behavior)=
# Expected Behavior

(substrate-cprg-luv-solution)=
## Solution

Substrate LUV: CPRG is expected to hold CPRG until lysed, e.g., when expressing a lytic enzyme such as [PLA1](../lysis-pla1/spec.md). In solution, pH Sensing Cells with Substrate LUV: CPRG gave a visible color change at pH 6.3 and stayed yellow at pH 7.6. Data are in the [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md), read by [Color Change: Neutralization](../../processes/color-change-neutralization/main.md).

(substrate-cprg-luv-gels)=
## Gels

Substrate LUV: CPRG is expected to hold CPRG inside a gel until a lytic enzyme such as PLA1 disrupts the membrane. After β-galactosidase is added, the gel is expected to stay yellow while the LUVs are intact and to turn pink where lysis released CPRG. In 7 mg/mL low-gelling agarose, LUVs leak and result in color development without PLA1. The control without pH Sensing Cells turned pink after β-galactosidase was added. At 3.5 mg/mL agarose, SUVs do give visibly distinct ON and OFF states. Data are in the [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md), read by [Color Change: Neutralization](../../processes/color-change-neutralization/main.md).

(substrate-cprg-luv-requirements)=
# Requirements

Requires a membrane-lytic activity to release CPRG (e.g. the [pH Sensing Cell](../ph-sensing-cell/spec.md), which expresses PLA1).

Requires β-galactosidase in the outer solution to convert released CPRG (e.g. [Reporter: LacZ Enzyme](../reporter-lacz-enzyme/spec.md)).

Requires that outer solution match osmolarity with the inner solution of the liposome.

(substrate-cprg-luv-implementations)=
# Implementations

- [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md)

(substrate-cprg-luv-processes)=
# Processes

- [Encapsulation: Freeze-Thaw](../../processes/encapsulate-freeze-thaw/main.md) makes the LUVs, with the lipid film hydrated in 0.5 mL (4 mM total lipid).
- [Color Change: Neutralization](../../processes/color-change-neutralization/main.md) develops the color of released CPRG in the pH Cascade.

(substrate-cprg-luv-materials)=
# Materials

:::{table}
:label: bom-substrate-cprg-luv
:align: center

| Name | Category | Product | Manufacturer | Part # | Price | Storage | Link |
| ---- | -------- | ------- | ------------ | ------ | ----- | ------- | ---- |
| CPRG | Reagent | Chlorophenol Red-β-D-galactopyranoside | Roche | 10884308001 | $160.00 | -20 °C in water at 20 mg/mL | [link](https://www.sigmaaldrich.com/US/en/product/roche/10884308001) |
| Optiprep | Reagent | OptiPrep™ | STEMCELL Technologies | 07820 | $289.00 | RT | [link](https://www.stemcell.com/products/optipreptm.html) |
| HEPES | Salts | HEPES, Crystalline Powder, ≥99.5% (titration), Poly bottle | Sigma-Aldrich | H3375-500G | $431 | 4 °C to 30 °C | [link](https://www.sigmaaldrich.com/US/en/product/sigma/h3375) |
| POPC | Lipid | 16:0-18:1 PC 25 mg/mL | Avanti Lipids | A80557 | $435.00 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/850457-160-181-pc-popc) |
| Cholesterol | Lipid | Cholesterol (plant) | Avanti Research | A80100 | $261.00 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/700100-cholesterol-plant) |
| Liss-Rhod PE | Lipid | 18:0 Liss Rhod PE 1 mg/mL | Avanti Lipids | A81179 | $273.47 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/810179-180-liss-rhod-pe) |
:::

:::{attention}
@Developer: Give the manufacturer and part number of Tris base.
:::

# Supported by

[DevNotes](https://devnotes.nucleus.engineering) that support this specification include:

::::{grid} 1 1 1 1
:class: devnote-cards

:::{card} Implementing of a bulk color change module into bacterial quorum sensing
:link: https://devnotes.nucleus.engineering/articles/01a12e6c-b511-7d30-aa95-002d386f751e
:footer: Manuel Bibrowski, Charlie Newell, Jonah McDonald, Niall McIntyre, Julia Purrinos de Oliveira · DevStudio 2026

![](https://pub.curvenote.com/01a1650a-90b4-729f-875b-e4f1ddce3bec/public/colorchange-overnigh-520d47ff723d53997b42c0e1c8c68cdc.webp)
:::

:::{card} Two Vesicle Colorimetric pH Sensor System
:link: https://devnotes.nucleus.engineering/articles/01a0ea82-2101-7fed-82f9-1d8ef9258009#cprg-suv-preparation
:footer: Sung-Won Hwang, Samuel Chen, Allen P. Liu · DevStudio 2026

![](https://pub.curvenote.com/01a1659e-fe19-7cd1-8542-37ff98753726/public/overview-schematic-a686967b8ee4691359ab0bc0bd9be620.webp)
:::

:::{card} Understanding Liposome Behaviour in Hydrogel Matrices
:link: https://devnotes.nucleus.engineering/articles/01a10dfe-c1df-7c2d-ba5a-035280a349f7
:footer: Ojaswita Pant, Manuel Bibrowski · DevStudio 2026

![](https://pub.curvenote.com/01a1659b-f2a7-7372-93d6-8ea9f387f61d/public/schematic-hydrogel-o-d7d3affce66c5490e22c9a76d4696445.webp)
:::

::::
