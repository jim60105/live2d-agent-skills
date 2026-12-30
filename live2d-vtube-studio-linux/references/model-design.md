# Design a VTube Studio profile

## Start from the target model

Work on a clean, authorized export. Keep the user's calibrated profile and an untouched export separately. Use a same-build VTS save as a format example when permitted. The on-disk format is undocumented. Avoid copying another model's identity, placements, filenames, tracking gains or shortcut assignments. Check the actual parameter IDs, defaults, limits and dependencies.

Map each control to a visible result. Record its input source, output parameters, other writers, release behavior and expected state after reset or restart. Keep a table of keyboard and screen assignments for the user. Group related actions by reachable keys. Use the same action for both inputs when possible. Give reset a distinct label and color, and reserve visible buttons for common actions. Check conflicts with the intended foreground applications.

## Leave room for tracking

- Preserve working calibration. Change one input range, inversion or smoothing value at a time. Keep tracker-specific rows optional until the source supplies those inputs. Validate a neutral pose and both extremes before layering reactions.
- For a reaction that should allow speech, start with a small facial accent. Exclude outputs driven by mouth opening, vowels, tongue, blink, gaze or physics unless the intended effect explicitly takes over that channel. Sample open and closed mouth, eyelids and both gaze directions with the reaction on and off.
- Choose a toggle for a sustained expression, a timed release for a brief reaction and a one-shot motion for a gesture that returns to rest. Check what happens when a timer expires during another expression and when a reset occurs mid-gesture. Document which actions reset actually clears.

## Design wardrobe and idle behavior

Define the baseline outfit and the items each preset equips. Decide whether independent removals survive an outfit change. For a binary wear switch, test `Multiply:0` to hide the incoming value while active. Preserve absolute pose targets and pressure values where required. Do not force an item on when releasing its removal. Test both activation orders, including an item absent from the current outfit. Check whether the model itself enforces dependencies such as a pin requiring its parent garment.

Keep regular idle motion on channels left free by tracking. Assign breathing to one writer during normal tracking. Give tracking-loss idle a distinct, recognizable movement and choose a delay suitable for brief dropouts. Avoid animating clothing switches or speech in a fallback loop. Test the transition back to live input before claiming a seamless handoff.

## Keep the export portable

VTS 1.35.10 under Wine loaded dedicated expression files outside the public `.model3.json` expression list. When sharing a model with another player, try unique VTS-only filenames in a separate subdirectory. Keep the public expressions intact. Verify exact filename case, look for duplicate basenames across directories and test the complete copied export in a fresh profile. A discovered motion file still needs a playback check.

Choose whether expressions should persist on restart independently of model position. Provide a manual framing instruction if the picker resets the initial pose. Offer a `MoveModel` control only when the user wants an explicit way to return to a known view. Verify the result at the intended window size.
