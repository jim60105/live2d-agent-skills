# Linux operation and diagnostics

## Normal Steam and Proton use

Prefer user-operated steps for the real desktop. Request separate permission before inspecting personal files, launching Steam, capturing a window or changing an installation. Record the VTS version, distribution, Steam packaging, Proton version, GPU driver and desktop session (X11 or Wayland). Do not extrapolate from standalone Wine to Proton.

1. Open VTube Studio in Steam. Use Properties → Compatibility to select a supported Steam Play tool if needed. Start with the user's working or default Proton version. Change one variable per trial and record the original. Launch from Steam with normal options. Reserve `-nosteam` for a standalone test. Do not start plain Wine inside a Proton prefix.
2. For startup trouble, check Steam launch options, available disk space, library mount permissions, Flatpak access to external libraries and working Vulkan drivers for the selected Proton setup. Ask before verifying installed files or switching Proton versions. Avoid deleting `compatdata`. With permission, use `PROTON_LOG=1 %command%` for one run and restore the previous launch options. Treat the resulting `steam-1325860.log` and Unity `Player.log` as private. Look for the first failing graphics, runtime or file operation. Distinguish offline service errors from fatal startup errors.
3. Locate the library via Properties → Installed Files → Browse. Use `VTube Studio_Data/StreamingAssets/Live2DModels/` under that application directory, or open the import folder from VTS. After explicit write approval, close VTS, back up affected data and add one uniquely named export folder. Avoid overwriting a configured model. Launch again and select its portrait. Use the import/setup flow when no VTS profile exists. Verify the saved portrait and model after restart.
4. If the tile is missing or blank, check the folder depth and the `.model3.json` paths relative to that file. Check exact case, complete `.moc3` and texture files, compatible Cubism version, readable physics and expression files, and the `.vtube.json` `FileReferences.Model` target. Check write access for VTS configuration. Confirm which duplicate display name actually loaded using the model path and log.

## Tracking

Keep tracking off for expression baselines. Get separate opt-in for each camera, microphone, phone or network test. Avoid recording images or audio. Restore device and network settings afterward.

- **No input:** Check the chosen tracker, selected device, other apps holding it, desktop and Steam sandbox permissions, and whether the Wine/Proton build exposes it. Confirm the input meter changes. Test a supported alternative source only with approval. The offline virtual run cannot establish webcam, mic, phone or plugin support.
- **Phone:** Verify the receiving mode, pairing and displayed address/port on a trusted local network. Check client isolation, routing and firewall scope. Avoid global firewall changes, public exposure and port forwarding.
- **Input moves, avatar stays still:** Calibrate a neutral pose. Trace the live input to the exact case-sensitive output ID in the model's parameter settings. Check range, inversion, smoothing, tracking-loss behavior and conflicts with idle motion, physics, lip sync or expressions. Test one axis at a time. Compare a direct output adjustment with the tracked result. If the output changes without moving the expected art, inspect the model's bindings and visibility gates.

## Separate input from effect

1. Select a known visible positive control and a reset action. Check triggers, action type, target filename, screen-button assignment and fade in the UI. Read `HotkeySettings` and relevant `Hotkeys` entries in a stopped profile only with explicit readback approval. Verify the exact expression path in the approved export and check for duplicate filenames. Record the intended parameter ID, range, default and whether other expressions or mappings write it. Do not infer a MOC default from an expression's target value.
2. Close settings, text fields and the expression editor. Clear active expressions and verify the baseline, including saved expressions and outfit state. Fix framing, background and tracking. Capture the same crop before, during and after each test. Account for blinking and idle motion.
3. Focus the VTS window and confirm the title. Use a physical top-row key or keypad as configured. Check keyboard layout, left/right modifiers, collisions and whether keyboard triggers are enabled. Try the control first. Match the fresh `HotkeyManager` action, filename and activation or deactivation line to the test. Allow time for key release and fades. A key event alone proves no VTS action.
4. Reset. With on-screen hotkeys enabled, hide the main menu and inspect the button strip at native size. Look for low-opacity buttons against bright backgrounds. Hover may show no readable tooltip. Button numbers can differ from key digits. Identify each button by its assignment, fresh action and filename records, and visible effect after a separate click. If the button works while the key fails, isolate input delivery. Foreground success does not establish background capture. Check compositor shortcuts, Steam overlays, Wine focus, Wayland restrictions and VTS global settings in a separately approved live test.
5. When both paths activate the right file without a visible result, inspect the expression in VTS. Check the enabled parameter, blend mode, value and preview slider. Compare editor preview with normal playback outside the editor. Save only a permitted test variant and compare the resulting JSON with the source. Investigate competing writers, clamps, fades, parent visibility and occlusion. A normalized fade such as `0` becoming `0.01` is inconclusive on its own.

## Controlled default-on switch comparison

Confirm a 0–1 switch whose unmodified value is 1 and whose art hides at 0. Obtain permission to edit **separate test copies**. Seed matched profiles from the same release. Keep the original intact. Change only the target row in the same `.exp3.json` file for each condition, preserving the parameter ID, trigger, filename and fade. Hold all other rows and settings fixed.

| Blend and value | Comparison at full weight |
|---|---|
| `Overwrite`, `0` | Use as the original condition. Check whether the editor shows 0 or the unchanged default. |
| `Multiply`, `0` | Test scaling the incoming value to zero. |
| `Add`, `-1` | Test subtracting one from an incoming value of one. |

Quit VTS before disk edits. Restart each variant to avoid cached expressions. Verify the intended profile and active state after load. Run reset → activate → toggle off → reset, first by keyboard and then by button. Compare the same identifiable region and fresh logs. Repeat with a conflicting outfit or expression in both orders. Check release and restoration after restart. Report which rows worked for that build, including any difference between editor labels and saved JSON.

In a VTS 1.35.10 Wine test, `Overwrite:0` activated while default-on switches stayed visible. The editor opened at 1 and saved a manual change to 0 as `Add:-1`. Both `Multiply:0` and `Add:-1` hid those targets. Treat this as a reproduction lead. Other players, base values and overlapping writers can produce different results. Never replace every `Overwrite` row or treat a reset as a universal fix.

## Test overlapping controls

Choose a preset `P` that equips an item missing at baseline and a removal toggle `R`. Confirm the expected behavior first. For a persistent removal, start each row from reset and inspect after **every** input. Do not reset within a row.

| Inputs | Expected item visibility |
|---|---|
| `P R R P` | visible, hidden, visible, hidden |
| `R P P P R` | hidden, hidden, hidden, hidden, visible |
| `P R P R` | visible, hidden, hidden, hidden |

Repeat with a parent item and its dependent accessory. Hide the accessory independently, then hide and restore its parent. Check that unrelated items stay put. Compare a distinctive patch against its surroundings in aligned frames. Sample a nearby unaffected feature to catch camera drift or a missing render. Do not reuse pixel thresholds across poses.

Use Cubism Core to check the underlying visibility gates and parameter ranges. A calculation in file order can predict a different winner from VTS. Verify both orders in the target build before attributing a failure to the rig.

## Interpret native evidence

Treat these as observations from VTS 1.35.10 under Wine. Repeat on the target build.

- **Placement:** Fresh picker selection reset `SavedModelPosition` even with native save metadata and a non-unit scale. Manual dragging persisted on automatic reopen. A `MoveModel` action also worked after selection. Test first selection separately from restart before changing model geometry.
- **Timing:** A configured 3-second reaction lasted about 3.84 seconds in one log-only trial and 5.88 seconds in another run. Report the setting, elapsed interval, capture conditions and missed inputs separately. Do not infer the cause or apply a universal correction. Keep another expression active through release and verify that it survives.
- **Motion:** A logged trigger can precede the controller's next `ready` by more than the entire gesture. Inspect consecutive frames for onset and recovery. If the burst misses the transition, repeat with the equivalent button or a different sampling gap. A log entry alone cannot establish motion.
- **Idle:** A saved filename confirms persistence. A menu selection confirms recognition. Identify playback by a movement unique to that loop, with other writers excluded. A short tracking-loss delay may expire before the first distinctive movement. Report the active loop as unknown in that case. Verify loss and recovery with separately authorized live input.
