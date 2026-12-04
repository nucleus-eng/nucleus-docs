---
title: "Substrate SUV: CPRG"
subtitle: "Module Specification"
status: draft
site:
    hide-toc: true
    numbered_references: false
---

:::{attention} 🚧 Draft
This page is a work in progress and not yet ready for use.
:::

(substrate-cprg-suv-overview)=
# Overview

`Substrate SUV: CPRG` is part of the [Color Reporter Module](../reporter-color-change/spec.md) and encapsulates the chromogenic substrate chlorophenol red-β-D-galactopyranoside (CPRG) in small unilamellar vesicles (SUVs) in a POPC/cholesterol membrane. Intact SUVs keep CPRG inside. Lysis (such as from [phospholipase A1](../lysis-pla1/spec.md)) disrupts the membrane and releases CPRG into the outer solution where it is converted by [β-galactosidase](../reporter-lacz-enzyme/spec.md) to the yellow CPRG into the purple chlorophenol red (CPR). The SUVs are made by [Encapsulation: Freeze-Thaw](../../processes/encapsulate-freeze-thaw/main.md), with [an extra extrusion through a 400 nm membrane](../../processes/encapsulate-freeze-thaw/main.md#encapsulate-freeze-thaw-extrude-suv-only). [Substrate LUV: CPRG](../substrate-cprg-luv/spec.md) is an alternative that hasn't been passed through said filter, resulting in larger liposomes.

(substrate-cprg-suv-reference-composition)=
# Reference Composition

:::::{tab-set}

::::{tab-item} Inner Solution

:::{table} Inner solution of Substrate SUV: CPRG.
:label: comp-substrate-cprg-suv-inner-solution

| Component | Stock concentration | Final concentration | Volume for one preparation (µL) |
| --- | --- | --- | --- |
| CPRG | 30 mg/mL | 14.25 mg/mL | 475 |
| Optiprep | 1000 mL/L | 100 mL/L | 100 |
| Tris 1 M, HEPES, 1.15 M buffer stock | 2520 mOsm/kg | 1071 mOsm/kg | 425 |
| Total volume (µL) | | | 1000 |
:::

The final concentrations are taken from [Substrate LUV: CPRG](../substrate-cprg-luv/spec.md) and the volumes are scaled to 1 mL. The 1071 mOsm/kg is the contribution of the buffer stock to the inner solution.
::::

::::{tab-item} Membrane

:::{table} Membrane. Volumes are for the lipid stocks that make 2 µmol of total lipid, the same film as Substrate LUV: CPRG.
:label: comp-substrate-cprg-suv-membrane

| Component | Target (mmol/mol) | Molecular Weight (g/mol) | Stock concentration (mg/mL) | Volume to add (µL) |
| --- | --- | --- | --- | --- |
| POPC | 899.1 | 760.076 | 25 | 54.67 |
| Cholesterol | 99.9 | 386.654 | 50 | 1.55 |
| Liss-Rhod PE | 1 | 1301.71 | 1 | 2.60 |
:::
::::

::::{tab-item} Outer Solution

:::{table} Outer solution (pH about 8, its osmolarity between 1170 mOsm/kg and 1180 mOsm/kg).
:label: comp-substrate-cprg-suv-outer-solution

| Component | Concentration |
| --- | --- |
| Tris 1 M, HEPES, 1.15 M buffer stock | 466.7 mL/L |
:::

The Tris 1 M, HEPES, 1.15 M buffer stock is 1 M Tris and 1.15 M HEPES at pH 8, about 2520 mOsm/kg, measured.

::::

:::::

(substrate-cprg-suv-expected-behavior)=
# Expected Behavior

(substrate-cprg-suv-solution)=
## Solution

Substrate SUV: CPRG is expected to hold CPRG until lysed, e.g., when expressing a lytic enzyme such as [PLA1](../lysis-pla1/spec.md). In solution with pH Sensing Cells, 5.5 h after β-galactosidase is added, Substrate SUV: CPRG is expected to stay yellow at pH 7.6 and to turn pink at pH 6.3. A control without pH Sensing Cells is expected to stay yellow. Data are in the [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md), read by [Color Change: Neutralization](../../processes/color-change-neutralization/main.md).

(substrate-cprg-suv-gels)=
## Gels

Substrate SUV: CPRG is expected to hold CPRG inside a gel until a lytic enzyme such as PLA1 disrupts the membrane. This results in the gel staying yellow at pH 7.6 after incubating with β-galactosidase for 5.5 h after in 3.5 mg/mL low-gelling agarose when pH Sensing Cells are present. Under the same conditions, it is expected to turn pink at pH 6.3, and a control without pH Sensing Cells is expected to stay yellow. In 7 mg/mL low-gelling agarose, the color difference between the pH arms and the control was not visible by eye, and the yields of SUVs and cells were lower. Data are in the [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md), read by [Color Change: Neutralization](../../processes/color-change-neutralization/main.md).

(substrate-cprg-suv-requirements)=
# Requirements

Requires a membrane-lytic activity to release CPRG (e.g. the [pH Sensing Cell](../ph-sensing-cell/spec.md), which expresses PLA1).

Requires β-galactosidase in the outer solution to convert released CPRG (e.g. [Reporter: LacZ Enzyme](../reporter-lacz-enzyme/spec.md)).

Requires that outer solution match osmolarity with the inner solution of the liposome.

(substrate-cprg-suv-implementations)=
# Implementations

- [Colorimetric pH Sensor](../../implementations/colorimetric-ph-sensor/main.md)

(substrate-cprg-suv-processes)=
# Processes

- [Encapsulation: Freeze-Thaw](../../processes/encapsulate-freeze-thaw/main.md) makes the SUVs: the lipid film is hydrated in 1 mL of inner solution, and the suspension is extruded through a 400 nm membrane in 13 passes.
- [Color Change: Neutralization](../../processes/color-change-neutralization/main.md) develops the color of released CPRG in the pH Cascade.

(substrate-cprg-suv-materials)=
# Materials

:::{table}
:label: bom-substrate-cprg-suv
:align: center

| Name | Category | Product | Manufacturer | Part # | Price | Storage | Link |
| ---- | -------- | ------- | ------------ | ------ | ----- | ------- | ---- |
| CPRG | Reagent | Chlorophenol Red-β-D-galactopyranoside | Roche | 10884308001 | $160.00 | -20 °C in water at 20 mg/mL | [link](https://www.sigmaaldrich.com/US/en/product/roche/10884308001) |
| Optiprep | Reagent | OptiPrep™ | STEMCELL Technologies | 07820 | $289.00 | RT | [link](https://www.stemcell.com/products/optipreptm.html) |
| HEPES | Salts | HEPES, Crystalline Powder, ≥99.5% (titration), Poly bottle | Sigma-Aldrich | H3375-500G | $431 | 4 °C to 30 °C | [link](https://www.sigmaaldrich.com/US/en/product/sigma/h3375) |
| POPC | Lipid | 16:0-18:1 PC 25 mg/mL | Avanti Lipids | A80557 | $435.00 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/850457-160-181-pc-popc) |
| Cholesterol | Lipid | Cholesterol (plant) | Avanti Research | A80100 | $261.00 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/700100-cholesterol-plant) |
| Liss-Rhod PE | Lipid | 18:0 Liss Rhod PE 1 mg/mL | Avanti Lipids | A81179 | $273.47 | -20 °C | [link](https://www.avantiresearch.com/en-gb/products/product/810179-180-liss-rhod-pe) |
| Liposome extruder | Equipment | Mini Extruder Pro Kit with base | Avanti Lipids | A81411 | | RT | [link](https://www.avantiresearch.com/en-gb/products/product/1000061-mini-extruder-pro-kit-with-base) |
| Membrane filter, 400 nm | Consumable | PC Membranes 0.4 µm, 19 mm | Avanti Lipids | A89040 (legacy 610007) | | RT | [link](https://www.avantiresearch.com/en-gb/products/product/610007-pc-membranes-04m) |
:::

:::{attention}
@Developer: Give the manufacturer and part number of Tris base. None of the DevCell_Materials_Tracker sheet, the Chicago demo-status doc, the distribution's materials reference, or any supporting DevNote names a vendor for it.
:::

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
