---
title: FAQs
---

### What problem is Nucleus trying to solve?

The synthetic cell field has a simple problem: how does the field build synthetic cells together? More specifically, how do we reduce the time for Technology A developed in one lab to work together with Technology B developed in another lab, or make it possible at all. This matters because no single lab or company has the full range of expertise needed to build a working synthetic cell — progress depends on being able to combine work done in different labs, rather than each one reinventing the same components alone. Nucleus contains the tools, designs, specifications, methods, and materials required to do integrative synthetic cell engineering. 

### Where does Nucleus live?

Nucleus tools, designs, specifications, methods, and DevNotes are all accessible from the [Nucleus Homepage](https://docs.nucleus.engineering) website. Content is contributed by b.next and the wider synthetic cell community. All source code for the site and content is available in the [nucleus-eng GitHub organization](https://github.com/nucleus-eng). Plasmids are available through Addgene and upon request to b.next. Nucleus is currently stewarded by b.next, which supports the infrastructure, staff, and materials that keep the platform running.

### Why is Nucleus open source?

We believe that building sophisticated, useful synthetic cells requires integrating capabilities that live beyond any single institution — no one lab or company has all the expertise needed. We want to encourage many approaches to innovation in this space, including proprietary ones. But biotech today defaults to proprietary: open approaches are often dismissed or unfamiliar to those developing and managing technology. We believe that if the field defaults to closed approaches, it will be difficult to realize its full potential. Open source provides the ethos and licensing framework to help correct that default.

### What is open source?

Open source describes content — of any kind, not just software — that is documented and made publicly available in enough detail to be reproduced, and released under a license that grants terms allowing others to use, modify, reuse, and build on it, rather than restricting that activity. At Nucleus, that includes designs, protocols, specifications, datasets, and documentation, alongside code; each is released under a license appropriate to its type (see our [License page](./license.md)). Open source is sometimes assumed to mean unsupported or informal — a hobbyist effort without real backing. That's not the case here. Nucleus is actively stewarded by a dedicated core development team at b.next, with defined processes for review, release, and quality control, a role we expect to evolve as the community matures (see ["Who decides what content lives on Nucleus?"](#who-decides-what-content-lives-on-nucleus)). Being open source is a licensing and access model, not a statement about how seriously a project is maintained. Open source is necessary to realize the kind of networked engineering this field needs — see ["Why is Nucleus open source?"](#why-is-nucleus-open-source) for more.

### How do I get started with Nucleus?

Most people will contribute to Nucleus by submitting a Developer Note (DevNote), a way to share ideas, specifications, processes, and results with the developer community. This can ultimately result in changes to Nucleus Docs including the introduction of new modules. Nucleus Docs and technical tools are maintained in several repositories across GitHub. We use GitHub’s pull request system to support review and acceptance of changes to these systems. For more information see our [Getting Started](../start/first-guide.md) guide. 

### What license applies to my DevNote?

By default, DevNotes are released under CC-BY-4.0, with code under MIT. CC-BY-4.0 does not license any patents. A DevNote can move to CERN-OHL-P-2.0, which adds a patent license for its designs and formulations, when they can reasonably be regarded as free of patents or when you agree to license your patent claims. To make the move, confirm in writing, usually by email, that you are making the work available under CERN-OHL-P-2.0. We recommend CERN-OHL-P-2.0 for designs wherever possible, because it allows them to become part of the core Nucleus Docs (see ["What if my contribution is patented?"](#what-if-my-contribution-is-patented)). All of these licenses are permissive: you are free to use what a DevNote conveys as long as you meet the license's notice and attribution terms, subject to any patent rights the license does not cover. See the [License page](./license.md).

### Who decides what content lives on Nucleus?

Anyone can contribute to Nucleus today — submitting a DevNote or opening a pull request doesn't require any special status. Currently, the core development team at b.next serves as the primary maintainer of Nucleus, responsible for merging and approving DevNote releases, submitting pull requests against Nucleus repositories, making key architectural decisions, and identifying enabling partnerships to support the community. The core team works closely with the broader community and takes their feedback seriously in shaping these decisions. As Nucleus matures and its architecture and practices stabilize, the goal is to open up decision-making and governance to a dedicated community of cell builders outside of b.next — including inviting others to take on maintainer roles themselves. To learn more about how b.next and Nucleus relate, read [here](https://bnext.bio/post/b-next-nucleus).

### How do I contact the core development team?

For general comments or if you'd like to be a contributor, please send an email to [build@bnext.bio](mailto:build@bnext.bio). For general discussion with the Nucleus community, please check out the [Nucleus Forum](https://forum.nucleus.engineering/). For specific technical comments, suggestions, or bug-fixes please leave an issue on the relevant Nucleus repository.  

### Who owns contributions on Nucleus?

Contributions to Nucleus aren’t owned by any single entity; each contribution is owned by the contributing individual or organization. By contributing to Nucleus you agree to give users of the project a license to use and modify your contribution for any purpose, even commercial.

### What if my contribution is patented?

Nucleus uses the CERN Open Hardware License to handle patented subject matter. If you are the rights holder, or your institution grants permission, you can make your contribution accessible under CERN-OHL-P-2.0 — a license that allows others to practice the claims of the patent that would necessarily be infringed by implementing your contribution. This patent license is narrowly scoped, covering only what's needed to use the contribution as intended.

If permission can't be obtained — for example, if your institution won't grant even this narrow license — nobody can practice your contribution without risking infringement. Your DevNote can still be published under CC-BY-4.0, which makes ongoing work visible and citable but does not grant permission to use any patented material it describes. The design or protocol itself won't be released under CERN-OHL-P-2.0, and it won't be integrated into the core Nucleus Docs unless permission is granted.

### What if I want to patent something built using Nucleus?

The Nucleus licensing scheme does not require you to open source or license back modifications or improvements you build on top of Nucleus. As such, downstream patenting of modified or improved Nucleus content is not blocked. We want Nucleus to encourage sustainable innovation broadly; this may include patenting. It's best to consult legal counsel when considering patenting strategies.

### How does Nucleus handle physical materials?

Nucleus is scoped to handle plasmids. Currently, b.next may receive digital designs of plasmids and synthesize them such that they can be redistributed to the Nucleus community under the terms of the OpenMTA. Addgene distributes Nucleus plasmids under the same terms.

### What does the OpenMTA allow me to do?

The OpenMTA governs transfer and use of the physical material itself, including for commercial purposes, but does not include any license — separate rights may need to be obtained for any use. For plasmids distributed through Nucleus, this isn't the whole picture: the underlying design is separately released under CERN-OHL-P-2.0, which does grant a license to practice it where necessary. The OpenMTA and CERN-OHL-P-2.0 work together: the OpenMTA covers the physical transfer of the material, while CERN-OHL-P-2.0 covers the rights to use the design it embodies. Where a construct includes a component covered by someone else's patent, CERN-OHL-P-2.0 does not license that component, and separate permission may be needed.
