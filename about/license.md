---
title: License
--- 

Nucleus content uses two main licenses: CC-BY-4.0 for text, figures, and data, and CERN-OHL-P-2.0 for designs. DevNotes are CC-BY-4.0 by default, including their designs, unless marked CERN-OHL-P-2.0. Code is under MIT, as is common for software. Physical DNA is shared under the OpenMTA, which is an agreement between the provider and the recipient rather than a license.

All of the licenses are permissive, and content under them can be used together. The two main licenses differ in one important way: how they treat patents.

**CC-BY-4.0 covers the description.** You can copy, share, and adapt the written protocol, formulation, or design, as long as you give credit and note any changes. It grants no patent rights. If what's described is patented, you may need separate permission to practice it, meaning to make or use it. If no patent is involved, you can practice it too.

**CERN-OHL-P-2.0 also covers putting the design into practice.** You can practice and modify what's described for any purpose, including commercially, as long as you keep the license notices and note any changes. It includes a license to any patent claims the contributor is able to license that you'd need to use the design as they shared it. It does not cover patents held by others.

These licenses apply across Nucleus's sites and repositories (see "Where does Nucleus live?" in our [FAQ](https://docs.nucleus.engineering/about/faqs)), even where a particular page or file is not explicitly marked with or linked to its applicable license. DevNotes are the exception: each one is marked as either a CC-BY DevNote or a CERN-OHL-P DevNote, as described in [DevNote licenses](#devnote-licenses).

:::{figure} license-by-content.svg
:label: fig-license-by-content
:alt: Flow chart. Physical DNA is shared under the OpenMTA, which is a contract rather than a license. Code is under MIT, and text, figures, and data are under CC-BY-4.0. Designs in Nucleus Docs or the DNA repository are under CERN-OHL-P-2.0, and so are designs in a DevNote marked CERN-OHL-P. The exception is a DevNote marked CC-BY, where designs are under CC-BY-4.0 with no patent license, and practicing them may need permission.
:width: 100%
:align: center

Which license applies to Nucleus content. What you are using decides the license. For designs, it also depends on where they are published and, for a DevNote, how it is marked. The OpenMTA is outlined because it is a contract, not a license.
:::

| Component | License or agreement | Applies to |
| --- | --- | --- |
| Intellectual Content | [CERN-OHL-P-2.0](https://spdx.org/licenses/CERN-OHL-P-2.0.html) | Cell designs, protocols, methods, formulations, and sequence maps |
| Software Code | [MIT](https://opensource.org/license/mit) | CDK and source code tools for data analysis and other research support |
| Data & Documentation | [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/deed.en) | Narrative documentation, figures, datasets, and characterization data |
| Biological Materials | [OpenMTA](https://help.addgene.org/hc/en-us/articles/360042153872-What-is-the-OpenMTA) | DNA constructs, DNA parts, and other physical biological materials |

(devnote-licenses)=
## DevNote licenses

By default, DevNotes are released under CC-BY-4.0. We recommend CERN-OHL-P-2.0 for designs wherever possible, because it allows them to become part of Nucleus Docs. The license marked on a DevNote tells you which column below applies. In a CERN-OHL-P DevNote, CERN-OHL-P-2.0 applies to material that could be patented, such as designs and formulations, while the written description, figures, and datasets stay under CC-BY-4.0.

| Part of the DevNote | CC-BY DevNote (default) | CERN-OHL-P DevNote |
| --- | --- | --- |
| Text, figures, and data | CC-BY-4.0 | CC-BY-4.0 |
| Code | MIT | MIT |
| Designs, formulations, protocols, and sequence maps | CC-BY-4.0, with no patent rights granted | CERN-OHL-P-2.0, including a patent license |

A DevNote can move to CERN-OHL-P-2.0 when its designs and formulations can reasonably be regarded as free of patents, or when the contributor agrees to license their patent claims.

:::{figure} devnote-to-docs.svg
:label: fig-devnote-to-docs
:alt: Flow chart. A new DevNote is CC-BY-4.0 by default. If its designs can reasonably be regarded as free of patents, or the contributor agrees to license their patent claims, it can move to CERN-OHL-P-2.0. A patent license is then granted, so others can practice the designs for any purpose, including commercial, and Nucleus Docs can include them. Otherwise it stays a CC-BY DevNote with no patent license granted. Others can copy and adapt its designs, but may need permission to practice patented ones, and Nucleus Docs can cite it.
:width: 100%
:align: center

What each license means for the designs in a [DevNote](https://devnotes.nucleus.engineering), and how they become part of [Nucleus Docs](https://docs.nucleus.engineering). CERN-OHL-P-2.0 does not cover patents held by others.
:::

**What CC-BY alone means.** A CC-BY DevNote may involve patented material, or its patent status may not be settled yet. Either way, it remains a citable record of the work. See "What if my contribution is patented?" in our [FAQ](https://docs.nucleus.engineering/about/faqs).

**What CERN-OHL-P does not cover.** The patent license covers only claims that the licensor is able to license, and is no guarantee that no one else holds a relevant patent. A CERN-OHL-P DevNote may include a component that someone else has patented, such as a reporter used for characterization. In such cases, the DevNote may disclaim the use of the patented component.

## DevNotes and the documentation

The documentation aims to present material that is unencumbered by patent rights, so the designs and protocols in its core content should be available under CERN-OHL-P-2.0. The docs may cite and link to a CC-BY DevNote, but generally do not reproduce designs from it that are patented or whose patent status is not settled. Where documented work depends on a patented component, the page says so until the work can be repeated with an unencumbered part.

## Physical materials

Nucleus plasmids are available through [Addgene](https://www.addgene.org/) and upon request to build@bnext.bio, under the [OpenMTA](https://help.addgene.org/hc/en-us/articles/360042153872-What-is-the-OpenMTA).

The [nucleus-eng/DNA](https://github.com/nucleus-eng/DNA) repository holds the sequence designs, and not every design there is available as a physical plasmid yet. It takes time to turn a design into a plasmid that is ready to distribute, so some contributions appear in the repository first.

We distribute as many plasmids as possible through Addgene. The OpenMTA is an agreement between two parties, and Addgene needs an authorized signatory at your institution to [approve the transfer agreement](https://www.addgene.org/techtransfer/requesting/) before it fills an order. If a plasmid you need is not available there, write to build@bnext.bio to ask about its status.

## Legal terms

The copyright notice, license grant, and contributor terms for all Nucleus content, including DevNotes, are kept in one place: [LICENSE.md](https://github.com/nucleus-eng/nucleus-docs/blob/main/LICENSE.md) in the Nucleus Docs repository.

For questions on contribution ownership, patents, and what the OpenMTA does and doesn't cover, see our [FAQ](https://docs.nucleus.engineering/about/faqs).
