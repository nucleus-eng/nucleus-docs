---
title: License
--- 

Nucleus content uses two main licenses: CC-BY-4.0 for text, figures, and data, and CERN-OHL-P-2.0 for designs. DevNotes are CC-BY-4.0 by default, including their designs, unless marked CERN-OHL-P-2.0. Code uses the MIT License. Physical DNA is shared under the OpenMTA, which is an agreement between the provider and the recipient rather than a license.

All licenses used here are permissive. Content under these licenses can be used together. CC-BY-4.0 and CERN-OHL-P-2.0 treat patents differently.

**CC-BY-4.0 covers the description.** You can copy, share, and adapt written protocols, formulations, or designs, as long as you give credit and note any changes. It grants no patent rights. If the described content is patented, you may need permission from the patent holder to make or use what the patent covers. Patent law calls making or using a patented invention "practicing" it. If no patent is involved, you can make and use the described content freely.

**CERN-OHL-P-2.0 additionally covers making and using the design.** You can make, use, and modify the covered content for any purpose, including commercially. If you share it, keep the license notices, and if you share a modified version, also say what you changed and when. CERN-OHL-P-2.0 includes a license to any patent claims the contributor can license that would necessarily be infringed by making or using the design as shared. It does not cover patents held by others.

These licenses apply across Nucleus's sites and repositories (see "Where does Nucleus live?" in our [FAQ](https://docs.nucleus.engineering/about/faqs)), even where not explicitly marked. DevNotes are the exception: each is marked explicitly with either CC-BY or CERN-OHL-P as described in [DevNote licenses](#devnote-licenses).

:::{figure} license-by-content.svg
:label: fig-license-by-content
:alt: Flow chart. Physical DNA is shared under the OpenMTA, which is a contract rather than a license. Code is under MIT, and text, figures, and data are under CC-BY-4.0. Designs in Nucleus Docs or the DNA repository are under CERN-OHL-P-2.0, and so are designs in a DevNote marked CERN-OHL-P. The exception is a DevNote marked CC-BY, where designs are under CC-BY-4.0 with no patent license, and making or using them may need permission.
:width: 100%
:align: center

Which license applies to what type of Nucleus content? The type of content determines the license. Licenses for designs also depend on where the designs are published. DevNotes are explicitly marked with their license. The OpenMTA (outlined) is a contract, not a license.
:::

| Component | License or agreement | Applies to |
| --- | --- | --- |
| Intellectual Content | [CERN-OHL-P-2.0](https://spdx.org/licenses/CERN-OHL-P-2.0.html) | DNA, RNA and protein sequences, cell designs, formulations and compositions, protocols and methods |
| Code | [MIT](https://opensource.org/license/mit) | CDK and source code tools for data analysis and other research support |
| Data & Documentation | [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/deed.en) | Narrative documentation, figures, datasets, and characterization data |
| Biological Materials | [OpenMTA](https://help.addgene.org/hc/en-us/articles/360042153872-What-is-the-OpenMTA) | Transfer of physical DNA and other biological materials |

(devnote-licenses)=
## DevNote licenses

By default, DevNotes are released under CC-BY-4.0. We recommend CERN-OHL-P-2.0 for designs wherever possible, because it allows said designs to be included in Nucleus Docs. In a CERN-OHL-P DevNote, CERN-OHL-P-2.0 applies to material that could be patented, such as designs and formulations, while the written description, figures, and datasets stay under CC-BY-4.0.

| Part of the DevNote | CC-BY (default) | CERN-OHL-P |
| --- | --- | --- |
| Text, figures, and data | CC-BY-4.0 | CC-BY-4.0 |
| Code | MIT | MIT |
| DNA, RNA and protein sequences, cell designs, formulations and compositions, protocols and methods | CC-BY-4.0, with no patent rights granted | CERN-OHL-P-2.0, including a patent license |

A DevNote can be moved to CERN-OHL-P-2.0 when either its designs can be reasonably regarded as free of patents, or when the contributor agrees to license their patent claims.

:::{figure} devnote-to-docs.svg
:label: fig-devnote-to-docs
:alt: Flow chart. A new DevNote is CC-BY-4.0 by default. If its designs can reasonably be regarded as free of patents, or the contributor agrees to license their patent claims, it can move to CERN-OHL-P-2.0. A patent license is then granted, so others can make and use the designs for any purpose, including commercial, and Nucleus Docs can include them. Otherwise it stays a CC-BY DevNote with no patent license granted. Others can copy and adapt its designs, but may need permission to make or use patented ones, and Nucleus Docs can cite it.
:width: 100%
:align: center

What each license means for the designs in a [DevNote](https://devnotes.nucleus.engineering), and how they become part of [Nucleus Docs](https://docs.nucleus.engineering). CERN-OHL-P-2.0 does not cover patents held by others.
:::

**What CC-BY alone means.** CC-BY DevNotes may use patented material that isn't licensed for reuse, where the patent holder keeps the exclusive rights to make and use it. In other cases, the patent status of their contents may not yet be settled. Regardless, CC-BY DevNotes remain a citable record of the work. See "What if my contribution is patented?" in our [FAQ](https://docs.nucleus.engineering/about/faqs).

**What CERN-OHL-P does not cover.** CERN-OHL-P-2.0 only covers claims that the licensor is able to license. It is not a guarantee that no other relevant patents exist. A CERN-OHL-P DevNote may contain third-party elements that the contributor can't license. The license doesn't cover those elements, and the DevNote will identify and disclaim them where possible.

## DevNotes and Nucleus Docs

Nucleus Docs aims to present material that is unencumbered by patent rights. The included designs and protocols should be available under CERN-OHL-P-2.0. The Docs may cite and link to CC-BY DevNotes, but generally do not reproduce designs that are patented or whose patent status is not settled. Where documented work depends on a patented component, the page says so until the work can be repeated with an unencumbered alternative.

## Physical materials

Nucleus plasmids are available through [Addgene](https://www.addgene.org/) and upon request to build@bnext.bio, under the [OpenMTA](https://help.addgene.org/hc/en-us/articles/360042153872-What-is-the-OpenMTA).

The [nucleus-eng/DNA](https://github.com/nucleus-eng/DNA) repository holds sequence designs. Not every sequence design is available as a physical DNA sequence yet. It takes time to turn a design into a plasmid that is ready to distribute, so some contributions appear in the repository first.

We prefer to distribute plasmids through Addgene under the OpenMTA. The OpenMTA is an agreement between the provider and the recipient, not a license. Addgene needs an authorized signatory at your institution to [approve the transfer agreement](https://www.addgene.org/techtransfer/requesting/) before they fill your order. If a plasmid you need is not available with Addgene, write to build@bnext.bio to ask about its status.

## Legal terms

The copyright notice, license grant, and contributor terms for all Nucleus content, including DevNotes, are kept in one place: [LICENSE.md](https://github.com/nucleus-eng/nucleus-docs/blob/main/LICENSE.md) in the Nucleus Docs repository.

For questions on contribution ownership, patents, and what the OpenMTA does and doesn't cover, see our [FAQ](https://docs.nucleus.engineering/about/faqs).
