---
title: "Color Change: Neutralization"
subtitle: "Process"
status: draft
---

:::{attention} 🚧 Draft
This page is a work in progress and not yet ready for use.
:::

(color-change-neutralization-overview)=
# Overview

Color Change: Neutralization develops the color of the [Color Change Module](../../modules/reporter-color-change/spec.md) when the reaction conditions are acidic by neutralizing the outer solution with a basic buffer and adding the enzyme ([β-galactosidase](../../modules/reporter-lacz-enzyme/spec.md)). This enzyme converts yellow CPRG into purple chlorophenol red (CPR), but requires neutral or basic conditions. The enzyme is added as a 3× solution in basic buffer (pH 9.9), to a final concentration of 1.2 U/mL. The sample is then incubated at 37 °C. The color is read by eye and recorded by photograph. A plate reader can measure the absorbance instead.

(color-change-neutralization-materials-and-equipment)=
# Materials and Equipment

:::{table} Bill of Materials
:label: bom-color-change-neutralization
:align: center

| Name | Category | Product | Manufacturer | Part # | Price | Storage | Link |
| ---- | -------- | ------- | ------------ | ------ | ----- | ------- | ---- |
| β-galactosidase | Reagent | β-Galactosidase from Escherichia coli, Grade VIII, lyophilized powder, ≥500 units/mg protein | Sigma-Aldrich | G5635 | | −20 °C | [link](https://www.sigmaaldrich.com/US/en/product/sigma/g5635) |
| Tris base | Chemical | Tris base, 1 M | | | | | |
| Hydrochloric acid | Chemical | Hydrochloric acid, ACS reagent, 37% | Millipore Sigma | 320331-500ML | $106.00 | 4 °C to 30 °C | [link](https://www.sigmaaldrich.com/US/en/product/sigald/320331) |
:::

:::{attention}
@Developer: Give the manufacturer and part number of Tris base.
:::

The β-galactosidase stock is 1000 U/mL. The sample is a 60 µL gel or a 60 µL solution.

(color-change-neutralization-protocol)=
# Protocol

(color-change-neutralization-prepare-the-basic-buffer)=
## Prepare the Basic Buffer

- [ ] **Mix 1 mL of 1 M Tris base with 2.5 µL of 37 % HCl.** The buffer has a pH of 9.9 and a measured osmolarity of 1165 mOsm/kg.

(color-change-neutralization-prepare-the-3-galactosidase-solution)=
## Prepare the 3× Enzyme Solution

- [ ] **Dilute the 1000 U/mL β-galactosidase stock to 3.6 U/mL in the pH 9.9 basic buffer.**

(color-change-neutralization-develop-the-color)=
## Develop the Color

- [ ] **Add 30 µL of the 3× Enzyme Solution to 60 µL of gel or solution.** The total volume is 90 µL (1.2 U/mL β-galactosidase final).
- [ ] **Incubate at 37 °C for between 2 h and 6 h.** The reported runs read the color after 2 h (at 2 U/mL) and after 5.5 h (at 1.2 U/mL).
- [ ] **Read the color by eye and photograph the wells.** CPRG is yellow, and CPR is purple. To measure absorbance instead, use the wavelengths in the [Absorbance](../../modules/reporter-color-change/spec.md#reporter-color-change-absorbance) section of the Color Change Module.

# Supported by

[DevNotes](https://devnotes.nucleus.engineering) that support this page include:

::::{grid} 1 1 1 1
:class: devnote-cards

:::{card} Two Vesicle Colorimetric pH Sensor System
:link: https://devnotes.nucleus.engineering/articles/01a0ea82-2101-7fed-82f9-1d8ef9258009
:footer: Sung-Won Hwang, Samuel Chen, Allen P. Liu · DevStudio 2026

![](https://pub.curvenote.com/01a1659e-fe19-7cd1-8542-37ff98753726/public/overview-schematic-a686967b8ee4691359ab0bc0bd9be620.webp)
:::

::::
