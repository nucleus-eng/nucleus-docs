---
title: "Responder: aTc →  GFP"
subtitle: Implementation
status: unvalidated-published
site:
    hide-toc: true
---
(responder-atc-ivhsl-overview)=
# Overview

The aTc →  GFP Responder Implementation combines the [TetR-aTc Detector Module](../../modules/detector-tetr-atc/spec.md) and the [IV-HSL Emitter Module](../../modules/emitter-ivhsl/spec.md) ([Smith, Hartmann, and Booth., 2023](https://doi.org/10.1038/s41589-023-01374-7)) to produce a synthetic cell that emits isovaleryl-l-homoserine lactone (IV-HSL; [Lindemann et al., 2011](https://doi.org/10.1073/pnas.1114125108)) in response to anhydrotetracycline (aTc; [Lutz and Bujard, 1997](https://doi.org/10.1093/nar/25.6.1203)). The module is implemented as a single genetic construct encoding the BjaI enzyme under control of the tet operator. A co-cultured *E. coli* receiver strain carrying `bjaR-GFP-native` reports IV-HSL production by expressing GFP.

:::{figure} cell-performance-endpoint-overlay.png
:align: center
:width: 50%

Endpoint images at 8 h of Responder Cells co-cultured with *E. coli* receiver cells in M9 medium, showing liposomes (orange) and receiver GFP (green). Top row: Responder Cells without aTc (uninduced) and with aTc in the outer solution (induced). Bottom row: positive control (+) and negative control (−, no DNA).
:::

:::{attention} Not yet validated
This implementation has not been validated in Nucleus Cytosol.
:::

:::::{tab-set}

::::{tab-item} Visual Overview
:::{figure} cell-schematic.png
:align: center
:width: 75%

The aTc →  GFP Responder in the Base Cell. aTc enters the cell and releases TetR from the tetO operator, allowing BjaI expression. BjaI produces IV-HSL from SAM and IV-CoA; IV-HSL diffuses to neighboring *E. coli* receiver cells.
:::
::::

::::{tab-item} Mechanism Schematic
:::{figure} mechanism-schematic.png
:align: center
:width: 75%

aTc activates BjaI expression by relieving TetR repression. BjaI converts SAM and IV-CoA into IV-HSL, which diffuses to co-cultured *E. coli* receiver cells and induces GFP expression.
:::
::::

::::{tab-item} Module Dependencies

The Detector and Emitter Modules are composed at the DNA level. DNA assembly stitches the Detector's `pT7-tetO-tetO` to the Emitter's `bjaI`, which gives the Responder DNA, `pT7-tetO-tetO-bjaI`. The DNA Assembly step does not have a process page yet. The Detector also contributes its protein, TetR, and the Emitter contributes its substrates, SAM and IV-CoA. Both enter directly when the cytosol is assembled. The cytosol then receives the construct, the protein and the substrates, and the membrane closes around the result.

```mermaid
flowchart TD
    DETECTOR_TETR_ATC["Detector: tetR-aTc"]
    EMITTER_IVHSL["Emitter: IV-HSL"]
    BASE_CYTOSOL["Base Cytosol"]
    MEMBRANE_POPC_CHOL["Base Membrane: POPC/Chol"]

    P1_STITCH_0(["DNA Assembly (stitching)"])
    RESPONDER_DNA["Responder DNA<br/>pT7-tetO-tetO-bjaI"]
    P2_ASSEMBLE_0(["Assemble Base Cytosol (mixing)"])
    RESPONDER_CYTOSOL["Responder cytosol"]
    P3_ENCAPSULATE_0(["Encapsulation: Phase Transfer (packing)"])
    RESPONDER_CELL["Responder Cell"]

    DETECTOR_TETR_ATC -->|"pT7-tetO-tetO"| P1_STITCH_0
    EMITTER_IVHSL -->|"bjaI"| P1_STITCH_0
    P1_STITCH_0 --> RESPONDER_DNA

    BASE_CYTOSOL --> P2_ASSEMBLE_0
    RESPONDER_DNA --> P2_ASSEMBLE_0
    DETECTOR_TETR_ATC -->|"TetR protein"| P2_ASSEMBLE_0
    EMITTER_IVHSL -->|"SAM, IV-CoA"| P2_ASSEMBLE_0
    P2_ASSEMBLE_0 --> RESPONDER_CYTOSOL

    RESPONDER_CYTOSOL --> P3_ENCAPSULATE_0
    MEMBRANE_POPC_CHOL --> P3_ENCAPSULATE_0
    P3_ENCAPSULATE_0 --> RESPONDER_CELL

    classDef leaf     fill:#e5e7eb,stroke:#6b7280,color:#111827;
    classDef composed fill:#6b7280,stroke:#374151,color:#ffffff;
    classDef process  fill:#ffffff,stroke:#374151,color:#111827;
    class BASE_CYTOSOL,DETECTOR_TETR_ATC,EMITTER_IVHSL,MEMBRANE_POPC_CHOL leaf;
    class RESPONDER_DNA,RESPONDER_CYTOSOL,RESPONDER_CELL composed;
    class P1_STITCH_0,P2_ASSEMBLE_0,P3_ENCAPSULATE_0 process;

    click BASE_CYTOSOL "/docs/modules/base-cytosol/spec"
    click DETECTOR_TETR_ATC "/docs/modules/detector-tetr-atc/spec"
    click EMITTER_IVHSL "/docs/modules/emitter-ivhsl/spec"
    click MEMBRANE_POPC_CHOL "/docs/modules/membrane-popc-chol/spec"
    click P2_ASSEMBLE_0 "/docs/processes/assemble-base-cytosol/main"
    click P3_ENCAPSULATE_0 "/docs/processes/assemble-base-cell/main"
    click RESPONDER_CELL "/docs/implementations/responder-atc-ivhsl/main"
```

::::

::::{tab-item} DNA

:::{table} DNA of the Responder Cell. The emitter DNA is a linear PCR product, and the receivers carry the plasmid.
:label: tbl-responder-atc-ivhsl-dna
:align: center

| Name | Length (bp) | Role | File |
| --- | --- | --- | --- |
| `pT7-tetO-tetO-bjaI` | 908 | Emitter DNA under TetR control | [pT7-tetO-tetO-bjaI.gb (linear)](https://github.com/nucleus-eng/DNA/blob/main/emitters/pT7-tetO-tetO-bjaI-linear.gb) |
| `bjaR-GFP-native` | 3877 | Receiver plasmid in *E. coli* XL10-Gold | [pOpen-bjaR-GFP-native.gb](https://github.com/nucleus-eng/DNA/blob/main/detectors/quorum-sensing/pOpen-bjaR-GFP-native.gb) |
:::

The two operator variants `tetO-pT7-tetO-bjaI` and `pT7-tetO-tetO-bjaI` are made by PCR from the single-operator vector `pT7-tetO-bjaI`.

:::{table} Primers for the operator variants.
:label: tbl-responder-atc-ivhsl-primers
:align: center

| Name | Sequence | Tm full (°C) | Ta binding (°C) |
| --- | --- | --- | --- |
| tetO-pT7-tetO F | `gacggccagttccctatcagtgatagagagcatgagacggtctcag` | 72 | 64 |
| pT7-tetO-tetO F | `aggagtaatacgactcactatagggtccctatcagtgatagagattgacaggtccctatc` | 72 | 70 |
| M13 Reverse | `caggaaacagctatgaccatg` | 63 | 63 |
:::

:::{table} PCR for the operator variants.
:label: tbl-responder-atc-ivhsl-pcr
:align: center

| Name | Vector | Primer F | Primer R | Anneal (°C) | Extension time (s) |
| --- | --- | --- | --- | --- | --- |
| tetO-pT7-tetO | pT7-tetO-bjaI | tetO-pT7-tetO F | M13 R | 64 | 25 |
| pT7-tetO-tetO | pT7-tetO-bjaI | pT7-tetO-tetO F | M13 R | 64 | 25 |
:::

::::

::::{tab-item} Cytosol

The inner solution in Nucleus Cytosol, for one 40 µL reaction. Of the 40 µL, 10 µL goes to the osmometer and 30 µL goes into one encapsulation, as in [Build a Base Cell](../../processes/build-base-cell/main.md). This composition has not been validated. The performance data below come from the PURE reaction in the table that follows.

:::{table} Inner solution of the Responder Cell, one 40 µL reaction. Y is the volume of TetR stock in µL.
:label: tbl-responder-atc-ivhsl-inner-solution
:align: center

| Component | Stock concentration | Final concentration | Volume (µL) |
| --- | --- | --- | --- |
| SMix | 3.33-fold | 1-fold | 12 |
| tRNA | 35 mg/mL | 3.5 mg/mL | 4 |
| PMix | 15 mg/mL | 1.80 mg/mL | 4.8 |
| Ribosomes | 10 µM | 1.8 µM | 7.2 |
| RNase inhibitor | 40 U/µL | 2 U/µL | 2 |
| OptiPrep | | 3.3 % (v/v) | 1.33 |
| SAM | 5 mM | 0.3 mM | 2.4 |
| IV-CoA | 5 mM | 0.08 mM | 0.64 |
| `pT7-tetO-tetO-bjaI` | 30 nM | 0.6 nM | 0.8 |
| TetR (purified protein) | 30 µM | 0.75 Y µM | Y |
| Nuclease-free water | | | 4.83 − Y |
| Total volume (µL) | | | 40 |
:::

The other additions leave 4.83 µL for TetR, so Y is at most 4.83 µL, which is 3.6 µM TetR. The 10 µL PURE reaction below scales to 6.16 µL (4.62 µM TetR), which overfills the 40 µL reaction by 1.33 µL. The [Detector: tetR-aTc](../../modules/detector-tetr-atc/spec.md) spec validates 0.5 µM and 1 µM TetR in Nucleus Base Cytosol. aTc, the analyte, is not listed here. The figures under Cells add it to the outer solution.

The substrates SAM and IV-CoA are dosed at 0.3 mM and 0.08 mM final, which the source states as 300 µM and 80 µM ([Smith, Hartmann, and Booth, 2023](https://doi.org/10.1038/s41589-023-01374-7)). The two are not equimolar: SAM is dosed at nearly four times IV-CoA. TetR is purified protein, MedChemExpress HY-P71520, resuspended to 30 µM.

:::{table} PURE reaction used for the cytosol characterization, 10 µL per reaction, assembled as in [Assemble Base Cytosol](../../processes/assemble-base-cytosol/main.md).
:label: tbl-responder-atc-ivhsl-pure-reaction
:align: center

| Component | Samples (each) (µL) | Positive controls (each) (µL) | Negative control (µL) | Notes |
| --- | --- | --- | --- | --- |
| PURE Solution A | 4 | 4 | 4 | PURE energy solution: small molecules |
| PURE Solution B | 3 | 3 | 3 | PURE proteins and ribosomes |
| RNase inhibitor | 0.5 | 0.5 | 0.5 | Prevents RNase activity |
| Linear DNA (30 nM) | 0.2 | 0.2 | 0 | `pT7-tetO-tetO-bjaI` or variant |
| SAM (5 mM) | 0.6 | 0.6 | 0 | |
| IV-CoA (5 mM) | 0.16 | 0.16 | 0 | |
| TetR (30 µM) | 1.54 | 0 | 0 | Represses tetO-controlled BjaI expression |
| Nuclease-free water | 0 | 1.54 | 2.5 | |
| **Total** | **10** | **10** | **10** | |
:::

::::

::::{tab-item} Membrane

:::{table} Membrane of the Responder Cell, from [Base Membrane: POPC/Chol](../../modules/membrane-popc-chol/spec.md).
:label: tbl-responder-atc-ivhsl-membrane
:align: center

| Component | Target (mmol/mol) |
| --- | --- |
| POPC | 699.3 |
| Cholesterol | 299.7 |
| Fluorescent lipid label | 1 |
:::

The Base Membrane spec gives the dye choices and the volume of each stock. The performance data below come from EggPC liposomes.

::::

::::{tab-item} Outer Solution

:::{table} Outer solution of the Responder Cell at formation, as in [Build a Base Cell](../../processes/build-base-cell/main.md).
:label: tbl-responder-atc-ivhsl-outer-solution
:align: center

| Component | Concentration |
| --- | --- |
| Glucose | 1140 mM, a starting recipe: adjust it until its osmotic concentration is 100 mOsm/kg to 150 mOsm/kg below the inner solution's |
:::

In co-culture, the liposomes are not in the formation outer solution alone. The liposome suspension carries some of that solution, and it is added to the M9-cell solution. The medium around the liposomes and the receivers is therefore a mixture of the two.

:::{table} Co-culture medium around the liposomes and the receivers. A liposome suspension of volume L is mixed with M9-cell solution of volume M, and f is L ÷ (L + M).
:label: tbl-responder-atc-ivhsl-coculture-medium
:align: center

| Component | Fraction of the well | Notes |
| --- | --- | --- |
| Formation outer solution | f | The glucose solution in the table above, carried over with the liposomes |
| M9-cell solution | 1 − f | M9 with 100 µg/mL carbenicillin and the receivers. The recipe is in Protocol as run. |
:::

Every component of the M9-cell solution is diluted by the factor 1 − f, including the carbenicillin and the 0.4 % glucose of the M9 recipe. The osmotic concentration of the well lies between that of M9 and that of the formation outer solution.

::::

::::{tab-item} Receiver Cells

*E. coli* receivers detect IV-HSL through BjaR and report it as GFP. They are added to the medium that surrounds the Responder Cells.

:::{table} Receiver cells and their medium.
:label: tbl-responder-atc-ivhsl-receivers
:align: center

| Component | Specification |
| --- | --- |
| Strain | XL10-Gold |
| Plasmid | `bjaR-GFP-native` (3877 bp), see the DNA tab |
| Antibiotic | Carbenicillin, 100 µg/mL |
| Medium | M9: 1× M9 salts, 0.34 mg/mL thiamine hydrochloride, 0.2 % casamino acids, 2 mM MgSO₄, 100 µM CaCl₂, 4 mg/mL glucose (0.4 % w/v) |
| Inoculum | Frozen stock, scraped with a pipette tip into 1.5 mL of M9 with antibiotic |
:::

::::

:::::

(responder-atc-ivhsl-modules)=
# Modules

- [Detector: tetR-aTc](../../modules/detector-tetr-atc/spec.md)
- [Emitter: IV-HSL](../../modules/emitter-ivhsl/spec.md)
- [Base Cytosol](../../modules/base-cytosol/spec.md)
- [Base Membrane: POPC/Chol](../../modules/membrane-popc-chol/spec.md)

(responder-atc-ivhsl-processes)=
# Processes

- [Assemble Base Cytosol](../../processes/assemble-base-cytosol/main.md)
- [Encapsulation: Phase Transfer](../../processes/assemble-base-cell/main.md)
- [Microscopy Readout](../../processes/microscopy-readout/main.md)

(responder-atc-ivhsl-protocol-as-run)=
# Protocol as run

The cytosol characterization assembled the responder module in a PURE reaction, following [Assemble Base Cytosol](../../processes/assemble-base-cytosol/main.md). The reaction composition is in the Cytosol tab of the Overview. The readout steps were:

- [ ] Prepare M9 media containing cells and antibiotics:
    - [ ] Prepare M9 Media containing 1× M9 salts, 0.34 mg/mL 1-thiamine hydrochloride, 0.2 % casamino acids, 2 mM MgSO₄, 100 µM CaCl₂ and 4 mg/mL (0.4 % w/v) glucose.
    - [ ] Use a pipette tip to scrape some of the frozen bacteria off of the top and inoculate a 1.5 mL eppendorf containing the M9 media with 100 µg/mL carbenicillin.
    - [ ] Gently mix the tube by inverting 5 times. The solution in the tube will be named **M9-cell solution** in the following part.
- [ ] Incubate samples and controls containing PURE reactions at 37 °C for 1.5 h.
- [ ] Mix varying amounts of samples or controls (between 1 µL and 2 µL) with 100 µL of the M9-cell solution.

(responder-atc-ivhsl-observed-performance)=
# Observed Performance

(responder-atc-ivhsl-cytosols)=
## Cytosol

Three construct variants were evaluated: `pT7-tetO-bjaI` (single operator), `tetO-pT7-tetO-bjaI` (sandwich operator), and `pT7-tetO-tetO-bjaI` (train operator). `pT7-tetO-bjaI` has poor dynamic range — leaky expression in the off state produces sufficient IV-HSL to induce receiving *E. coli* cells. `tetO-pT7-tetO-bjaI` and `pT7-tetO-tetO-bjaI` resolve this by providing tight repression in the off state ([Lutz and Bujard, 1997](https://doi.org/10.1093/nar/25.6.1203)). We chose to move forward with `pT7-tetO-tetO-bjaI`.

(responder-atc-ivhsl-cytosols-induction)=
### Induction of receiver *E. coli*

:::{figure} performance-induction.png
:align: center
:width: 100%

GFP induction kinetics in *E. coli* receiver cells carrying `bjaR-GFP-native` after addition of 1 µL (top) or 2 µL (bottom) of a PURE reaction containing `pT7-tetO-tetO-bjaI`. Solid lines with filled markers are reactions with TetR. Dashed lines with open markers are reactions without TetR. The dotted grey line is the no-DNA negative control, which was run with 1 µL only. Each line is one well, with a marker every 30 min.
:::

:::{note}
Excessive addition of PURE reaction to the M9-cell solution negatively impacts GFP induction in *E. coli*, with 1 µL proving more effective than 2 µL. As a result, the figures below focus on the outcomes observed with the addition of 1 µL of samples or controls.
:::

### Repression validation

:::::{tab-set}

::::{tab-item} Comparison
:::{figure} performance-repression-comparison.png
:align: center
:width: 100%

GFP kinetics in *E. coli* receiver cells after addition of 1 µL of PURE reaction with each of the three tetO DNA designs, one color per design. Solid lines with filled markers are reactions with TetR. Dashed lines with open markers are reactions without TetR. The dotted grey line is the no-DNA negative control. Each line is one well, with a marker every 30 min.
:::
::::

::::{tab-item} Endpoint
:::{figure} performance-repression-endpoint.png
:align: center
:width: 100%

GFP fluorescence at 6 h from the same run, one color per DNA design. Filled bars are reactions with TetR and open bars are reactions without TetR. Each bar is one well. The dotted line is the no-DNA negative control. TetR lowers GFP 2.1-fold for `pT7-tetO-bjaI`, 3.3-fold for `tetO-pT7-tetO-bjaI` and 5.6-fold for `pT7-tetO-tetO-bjaI`.
:::
::::

:::::

The unrepressed reactions (positive controls without TetR) reached similar GFP fluorescence at 6 h, 9141 to 9852 RFU, indicating that all DNA constructs (`pT7-tetO-tetO-bjaI`, `tetO-pT7-tetO-bjaI`, and `pT7-tetO-bjaI`) are effective for BjaI expression.

Repression efficiency follows the order: `pT7-tetO-tetO-bjaI` > `tetO-pT7-tetO-bjaI` > `pT7-tetO-bjaI`. Based on this, `pT7-tetO-tetO-bjaI` was selected for use in the subsequent liposome experiment to construct the responder cells.

(responder-atc-ivhsl-cells)=
## Cells

Responder Cells were constructed and co-cultured with *E. coli* containing the `bjaR-GFP-native` IV-HSL receiver plasmid. Time-series confocal microscopy (Revvity Operetta CLS) was performed over 6 h, collecting red (Rhodamine-B), green (GFP), and brightfield images at 40× magnification across multiple fields per well at approximately 15 min intervals.


::::::{tab-set}

:::::{tab-item} Endpoints
:::{figure} cell-performance-endpoint.png
Endpoint images at 8 h of Responder Cells co-cultured with *E. coli* receiver cells in M9 medium. Left half: liposome (orange) and receiver GFP (green) channels. Right half: receiver GFP channel alone. In each half, the top row shows Responder Cells without aTc (uninduced) and with aTc in the outer solution (induced). The bottom row shows the positive control (+) and the negative control (−, no DNA).
:::
:::::

:::::{tab-item} Positive control
:::{figure} cell-timeseries-pos.png
Positive control, 45 to 360 min. EggPC liposomes with PURE and IV-HSL, co-cultured with *E. coli* receiver cells in M9 medium, with aTc. Liposome membrane (orange) and receiver GFP (green).
:::
:::::

:::::{tab-item} Negative control
:::{figure} cell-timeseries-neg.png
Negative control, 45 to 360 min. EggPC liposomes with PURE and no DNA, co-cultured with *E. coli* receiver cells in M9 medium, with aTc. Liposome membrane (orange) and receiver GFP (green).
:::
:::::

:::::{tab-item} Induced
:::{figure} cell-timeseries-induced.png
Induced sample, 45 to 360 min. Responder Cells (EggPC liposomes with PURE, responder DNA, IV-CoA and SAM) co-cultured with *E. coli* receiver cells in M9 medium, with aTc. Liposome membrane (orange) and receiver GFP (green).
:::
:::::

:::::{tab-item} Uninduced
:::{figure} cell-timeseries-uninduced.png
Uninduced sample, 45 to 360 min. Responder Cells (EggPC liposomes with PURE, responder DNA, IV-CoA and SAM) co-cultured with *E. coli* receiver cells in M9 medium, without aTc. Liposome membrane (orange) and receiver GFP (green).
:::
:::::

::::::


(responder-atc-ivhsl-credits)=
# Credits

Developed by Jefferson Smith and Michael Booth (Oxford and UCL) with b.next.

# Supported by

[DevNotes](https://devnotes.nucleus.engineering) that support this page include:

::::{grid} 1 1 1 1
:class: devnote-cards

:::{card} IV-HSL Emitter Cell
:link: https://devnotes.nucleus.engineering/articles/01945265-b728-7938-aab0-1ce134f4dffa
:footer: Yen-Yu Hsu · Nucleus Core

![](https://pub.curvenote.com/01a08cd1-0fa0-703d-902e-ade36c88739c/public/emitter-cell-schemat-41d2837d97b57df934b8bf6cbf9f0d3b.webp)
:::

:::{card} GUV Encapsulation of a TetR/aTc-Inducible deGFP Cell-Free Sensor
:link: https://devnotes.nucleus.engineering/articles/01a12ce3-b57e-7986-8786-d64ff5b6e936
:footer: Mary Kelly · DevStudio 2026

![](https://pub.curvenote.com/01a1650b-081a-7258-a515-7ca0766174f5/public/fig1-bulk-kinetics-abc1dc43cd2229418420caf2908bdad1.webp)
:::

:::{card} Expressing Cell-Free TetO-GFP in Solution with aTc Titration
:link: https://devnotes.nucleus.engineering/articles/01a12d61-686f-7790-8068-f3638be6d7d2
:footer: Mary Kelly, Madison Briggs · DevStudio 2026

![](https://pub.curvenote.com/01a1650b-08b5-76a5-a679-ac13b0944c15/public/fig2-endpoint-gfp-at-09c04f5579c52340f211668c43f87209.webp)
:::

::::
