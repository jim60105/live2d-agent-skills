# Live2D Agent Skills

**English** · [正體中文](README.zh.md)

These skills guide a coding agent through preparing artwork, rigging a Live2D Cubism model and checking its behavior in a player. You can also inspect motion curves and physics settings in an existing export.

## What you can check

When you separate an illustration into layers, the agent can use the [art validation tools](live2d-art-validation/SKILL.md) to reassemble the crops at their original coordinates and compare the result with the source. A difference image helps you locate missing paint or a misplaced layer without toggling each part by hand.

For [motion review](live2d-performance-qa/SKILL.md), a Python script scans a sequence of rendered frames and collects abrupt changes in a review image. You can inspect those frames first. The script measures visible change, so an intentional fast gesture can also stand out.

## Where the player matters

The [rigging guidance](live2d-body-rig/SKILL.md) covers joint placement and how to keep overlapping parts connected. Sliding a layer over another can reveal gaps before rigging, but it cannot predict how a mesh will bend. The [build guide](live2d-build/SKILL.md) separates offline package checks from tests that require a working player.

Installation adds instructions and helper scripts. You supply the artwork and any required Cubism tools. See the [toolchain guide](live2d-build/references/toolchain.md) for dependencies by task.

## Installation

Choose skills for the current project:

```sh
npx skills add jim60105/live2d-agent-skills
```

Add `-g` to install them for your user account across projects:

```sh
npx skills add jim60105/live2d-agent-skills -g
```

## License

Copyright © 2026 Jim Chen.

Permission is granted to copy, distribute and/or modify Live2D Agent Skills, including the skill instructions, references and scripts, under the terms of the [GNU Free Documentation License](LICENSE), Version 1.3 or any later version published by the Free Software Foundation (`GFDL-1.3-or-later`), with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.
