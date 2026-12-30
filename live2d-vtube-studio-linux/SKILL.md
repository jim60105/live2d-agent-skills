---
name: live2d-vtube-studio-linux
description: Design, use and debug Live2D profiles for VTube Studio (VTS) on Linux. Use for Steam/Proton imports, Wayland and Wine focus, .vtube.json tracking, framing, hotkeys and screen buttons, wardrobe and .exp3.json blend conflicts, idle loops, timed reactions, short gesture capture and private offline reproduction with Bubblewrap, KWin and Xwayland.
---

# Run VTube Studio on Linux

## Ask before access

Ask for explicit permission **on every new task**, including reuse. Wait for the answer before discovering paths, listing or reading an install, model, settings or cache, launching anything, capturing a screen or sending input. Never infer consent from a prior task or an existing copy. Offer instructions alone if access is declined.

Ask once for the scopes needed by the planned tests. Name the actual resources and let the user choose each optional scope independently. For example:

> May I copy just the program files from the specified installation, seed a private test profile from the named model export, and keep both under this project's `.local-runtime/vtube-studio/` for reuse? I will run offline on a virtual screen, send test inputs, and inspect its screenshots and logs locally. VTS can update the test model and settings. I will discard the session and leave the installation alone.

For reuse, omit source access and name the cached app tag and test profile. Specify whether VTS may save changes there. Offer these additional choices as needed:

- Read specified model or application settings after the test profile stops. Name the fields or sections needed for comparison. Permission for VTS to save settings does not grant readback.
- Seed additional named profiles or a bounded set of variants from a clean export. Specify which parameters, expressions or motions may change in those copies and which copies to keep.
- Capture consecutive frames or time events in the private trial. Discard captures and logs on exit unless the user explicitly approves retaining named evidence at a private location.

Pause for new scope. Get separate permission for refreshing or deleting saved resources, live interaction, devices, networking, personal files or changes to the real installation. Never send private assets, logs or captures to outside services.

## Choose the test

- To design a profile, separate tracking from expressions, plan wardrobe controls or choose idle motions, read [Model design](references/model-design.md).
- To diagnose imports, tracking, focus, blending or conflicting evidence, follow [Linux operation and diagnostics](references/diagnostics.md). Prefer user-operated steps for Steam/Proton and devices. Keep personal models and configuration out of the virtual test.
- To run focused controls, time a reaction with `trace`, capture a short motion with `burst` or verify a restart, follow [Private runtime](references/runtime.md). Run `scripts/vts.py` from the trusted project root by absolute path. Use `--approved` only to acknowledge the current permission. Stop on isolation failure. Never redirect automation to a live desktop.

For a first run, prepare the approved app and seed one reusable profile. For later runs, run the existing pair directly. Open the intended model, check its identity and confirm a rendered frame. Follow the diagnostic procedure to compare the input path, activation evidence and visible result. Quit cleanly before changing test data or switching builds.

Report the VTS build and environment, app tag and profile, tested bindings, baseline and reset result, saved resources and cleanup. Distinguish observed behavior from hypotheses. Mark live tracking, global shortcuts and other untested paths as unverified.
