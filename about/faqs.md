---
title: FAQs
---

### What problem is Nucleus trying to solve?

The synthetic cell field has a simple problem: how do we build synthetic cells together? More specifically, how do we make it possible for Technology A, developed in one lab, to work with Technology B, developed in another, and how do we make it faster? This matters because no single lab or company has the full range of expertise needed to build a working synthetic cell. Progress depends on combining work done in different labs, rather than each one reinventing the same components alone. Nucleus contains the tools, designs, specifications, methods, and materials required to do integrative synthetic cell engineering.

### Where does Nucleus live?

Nucleus tools, designs, specifications, methods, and DevNotes are all accessible from the [Nucleus Homepage](https://docs.nucleus.engineering) website. Content comes from b.next and the wider synthetic cell community, and all source code for the site and content is available in the [nucleus-eng GitHub organization](https://github.com/nucleus-eng). Plasmids are available through Addgene and upon request to b.next. Nucleus is currently stewarded by b.next, which supports the infrastructure, staff, and materials that keep the platform running.

### Why is Nucleus open source?

We believe that building sophisticated, useful synthetic cells requires capabilities that live beyond any single institution. We want to encourage many approaches to innovation in this space, including proprietary ones. But biotech today defaults to proprietary: open approaches are often dismissed by, or unfamiliar to, the people developing and managing technology. If the field defaults to closed approaches, we believe it will be difficult to realize its full potential. Open source gives us the ethos and licensing framework to help correct that default.

### What is open source?

Open source describes content of any kind, not just software, that is publicly documented in enough detail to be reproduced and released under a license that lets others use, modify, reuse, and build on it. At Nucleus, that includes designs, protocols, specifications, datasets, and documentation, alongside code. Each is released under a license appropriate to its type (see our [License page](./license.md)).

Open source is sometimes assumed to mean unsupported or informal: a hobbyist effort without real backing. That's not the case here. A dedicated core development team at b.next actively stewards Nucleus, with defined processes for review, release, and quality control. We expect that role to evolve as the community matures (see ["Who decides what content lives on Nucleus?"](#who-decides-what-content-lives-on-nucleus)). Open source is a licensing and access model, not a statement about how seriously a project is maintained. We also think it's necessary for the kind of networked engineering this field needs (see ["Why is Nucleus open source?"](#why-is-nucleus-open-source)).

### How do I get started with Nucleus?

Most people will contribute to Nucleus by submitting a Developer Note (DevNote), a way to share ideas, specifications, processes, and results with the developer community. A DevNote can ultimately lead to changes in Nucleus Docs, including new modules. We maintain Nucleus Docs and our technical tools in several GitHub repositories, and use pull requests to review and accept changes. To learn more, see our [Getting Started](../start/first-guide.md) guide.

### What license applies to my DevNote?

Every DevNote starts under CC-BY-4.0, with code under MIT. CC-BY-4.0 lets others share and adapt what you've written, but it does not license any patents.

A DevNote can move to CERN-OHL-P-2.0, which adds a patent license for its designs and formulations. This works when they can reasonably be regarded as free of patents, or when you agree to license your patent claims. We recommend CERN-OHL-P-2.0 for designs wherever possible, because it's what allows them to become part of the core Nucleus Docs (see ["What if my contribution is patented?"](#what-if-my-contribution-is-patented)).

All of these licenses are permissive: you are free to use what a DevNote conveys as long as you meet the license's notice and attribution terms, subject to any patent rights the license does not cover. To learn more, see our [License page](./license.md).

### Who decides what content lives on Nucleus?

Anyone can contribute to Nucleus today. You don't need any special status to submit a DevNote or open a pull request. Currently, the core development team at b.next is the primary maintainer of Nucleus. We merge and approve DevNote releases, submit pull requests against Nucleus repositories, make key architectural decisions, and identify partnerships that support the community. We work closely with the broader community and take their feedback seriously in shaping these decisions.

As Nucleus matures and its architecture and practices stabilize, our goal is to open up decision-making and governance to a dedicated community of cell builders outside of b.next, including inviting others to become maintainers themselves. To learn more about how b.next and Nucleus relate, read [our explainer](https://bnext.bio/post/b-next-nucleus).

### How do I contact the core development team?

For general comments, or if you'd like to be a contributor, email us at [build@bnext.bio](mailto:build@bnext.bio). To talk with the wider Nucleus community, check out the [Nucleus Forum](https://forum.nucleus.engineering/). For specific technical comments, suggestions, or bug fixes, please open an issue on the relevant Nucleus repository.

### Who owns contributions on Nucleus?

Contributions to Nucleus aren't owned by any single entity: each contribution is owned by the contributing individual or organization. By contributing to Nucleus you agree to give users of the project a license to use and modify your contribution for any purpose, even commercial.

### What if my contribution is patented?

Nucleus uses the CERN Open Hardware License to handle patented subject matter. If you are the rights holder, or your institution grants permission, you can make your contribution accessible under CERN-OHL-P-2.0. This license allows others to practice the claims of the patent that would necessarily be infringed by implementing your contribution. It's narrowly scoped, covering only what's needed to use the contribution as intended.

Sometimes permission can't be obtained: your institution might not grant even this narrow license, for example. In that case, nobody can practice your contribution without risking infringement. Your DevNote can still be published under CC-BY-4.0, which makes ongoing work visible and citable but does not grant permission to use any patented material it describes. The design or protocol itself won't be released under CERN-OHL-P-2.0, and it won't be integrated into the core Nucleus Docs unless permission is granted.

### What if I want to patent something built using Nucleus?

The Nucleus licensing scheme does not require you to open source or license back modifications or improvements you build on top of Nucleus, so it doesn't block you from patenting them. We want Nucleus to encourage sustainable innovation broadly, and this may include patenting. It's best to consult legal counsel when considering patenting strategies.

### How does Nucleus handle physical materials?

Nucleus is scoped to handle plasmids. Currently, b.next may receive digital designs of plasmids and synthesize them so that they can be redistributed to the Nucleus community under the terms of the OpenMTA. Addgene distributes Nucleus plasmids under the same terms.

### What does the OpenMTA allow me to do?

The OpenMTA governs transfer and use of the physical material itself, including for commercial purposes, but does not include any license. Separate rights may need to be obtained for any use.

For plasmids distributed through Nucleus, this isn't the whole picture: the underlying design is separately released under CERN-OHL-P-2.0, which does grant a license to practice it where necessary. The two work together: the OpenMTA covers the physical transfer of the material, while CERN-OHL-P-2.0 covers the rights to use the design it embodies. Where a construct includes a component covered by someone else's patent, CERN-OHL-P-2.0 does not license that component, and separate permission may be needed.
