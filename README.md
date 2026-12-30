# Live2D Agent Skills

**English** · [正體中文](README.zh.md)

These skills guide a coding agent through separating an illustration into layers and rigging the parts in Live2D Cubism. Once the model is exported, the agent can inspect motion curves and physics settings directly in the files. Checking how the character moves or whether a VTube Studio hotkey changes an outfit requires loading the model in a player.

## Skills by task

### Artwork and outfits

- [live2d-art-separation](live2d-art-separation/SKILL.md) guides the agent through splitting an illustration into aligned layers. It covers edge cleanup and painting areas that movement reveals, such as the forehead beneath the bangs.
- [live2d-svg-reconstruction](live2d-svg-reconstruction/SKILL.md) traces raster parts into editable SVG groups while preserving their positions and line weights.
- [live2d-outfit-generation](live2d-outfit-generation/SKILL.md) uses masks to change clothing while keeping the approved body, face, hair and hands intact.
- [live2d-art-validation](live2d-art-validation/SKILL.md) includes tools to check SVG references and compare reassembled layers with the source. The agent can also shift a foreground layer to look for missing paint underneath.

### Model building and rigging

- [live2d-build](live2d-build/SKILL.md) covers building and exporting a Cubism model from an illustration or Photoshop document (PSD). If a texture is missing from the export, the guide explains how to check the texture atlas and package contents.
- [live2d-body-rig](live2d-body-rig/SKILL.md) explains how to adjust stance and arm movement. It includes checks for fingers slipping off a contact point and gaps opening along clothing seams as the pose changes.
- [live2d-head-turn](live2d-head-turn/SKILL.md) compares head poses with reference images to correct facial drift, jaw shape and gaps along the hairline.
- [live2d-facial-rig](live2d-facial-rig/SKILL.md) covers gaze and blink controls. It also explains how to keep expressions from overriding lip sync so the character can speak while smiling.
- [live2d-mouth-design](live2d-mouth-design/SKILL.md) uses examples in Taiwan Mandarin and Japanese to show how to design mouth shapes from approved portraits and time the transitions to speech.
- [live2d-secondary-motion](live2d-secondary-motion/SKILL.md) tunes how hair, clothing and accessories follow body movement and settle after release.

### Playback and analysis

- [live2d-performance-qa](live2d-performance-qa/SKILL.md) covers creating idle and interactive motions and testing the exported model in a player for abrupt transitions and mesh folds.
- [live2d-vtube-studio-linux](live2d-vtube-studio-linux/SKILL.md) explains how to configure tracking and hotkeys in VTube Studio on Linux. It also covers how to diagnose a hotkey that triggers an expression or outfit change with no visible effect.
- [live2d-release-study](live2d-release-study/SKILL.md) traces motion curves, expressions and physics inputs in exported JSON without running the model.

## Comparing artwork and motion frames

After separating an illustration into layers, the agent can use the [art validation tools](live2d-art-validation/SKILL.md) to reassemble the parts in their original positions and draw order. The tools compare the result with the source pixel by pixel and highlight changes in a difference image. If a strand of hair leaves two parallel outlines in that image, check whether the hair layer shifted.

To review motion, the agent captures a sequence of frames at a fixed rate. The [Python review script](live2d-performance-qa/SKILL.md) compares brightness between consecutive frames. It places frames around unusually large changes side by side in a single image.

A blink can change the brightness around the eyes in just a frame or two. If the script flags that moment, inspect the surrounding frames to see whether the eyelids closed naturally or the entire eye shifted out of place.

## Testing mesh deformation and hotkeys in a player

Sliding a layer preserves its shape. Bending the character's elbow deforms the sleeve mesh, so a cuff that covers the wrist in the original illustration can pull away at certain angles.

The [body rigging guide](live2d-body-rig/SKILL.md) recommends turning off idle motion, tracking and physics in the player. Bend one elbow at a time and watch whether the cuff follows the wrist. The [build guide](live2d-build/SKILL.md) lists other checks that require a player and those that can run directly on the exported files.

### Testing VTube Studio on Linux

In VTube Studio, an expression file (`.exp3.json`) can also control clothing visibility. For example, a hotkey can activate an expression that changes a model parameter to hide a jacket.

If the jacket stays visible, check the VTube Studio log for a trigger matching that key press. If the log shows none, check window focus and the key combination. If VTube Studio activated the intended expression file, inspect how the file changes the jacket's visibility parameter and whether another active expression writes to the same parameter.

With permission, the agent can test copies of VTube Studio and the model offline in an [isolated Wine session](live2d-vtube-studio-linux/references/runtime.md). For a timed expression, `trace` reports when the controller reads the activation and automatic release entries in the log. The difference between those timestamps gives an estimate of how long the expression lasted.

A brief gesture can finish before the controller releases the key. To review the movement frame by frame, use `burst` to start capturing images as the controller sends the key press.

The isolated session has no camera access. Ask for separate permission to test live face tracking on the intended desktop or to check whether hotkeys work while another application has focus.

## Installation

Installation adds instructions and helper scripts. Supply the artwork and any required Cubism tools separately. The [toolchain guide](live2d-build/references/toolchain.md) lists dependencies by task.

Run this command in the project directory to choose which skills to install.

```sh
npx skills add jim60105/live2d-agent-skills
```

Add `-g` to share the skills across all projects under the same user account.

```sh
npx skills add jim60105/live2d-agent-skills -g
```

## License

Copyright © 2026 Jim Chen.

Permission is granted to copy, distribute and/or modify Live2D Agent Skills, including the skill instructions, references and scripts, under the terms of the [GNU Free Documentation License](LICENSE), Version 1.3 or any later version published by the Free Software Foundation (`GFDL-1.3-or-later`), with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.
