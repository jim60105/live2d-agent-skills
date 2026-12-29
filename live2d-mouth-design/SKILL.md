---
name: live2d-mouth-design
description: Design or redraw a Live2D character’s speaking mouth from approved portrait art. Use for VTuber mouth sheets, reference selection, grid tracing, inconsistent lip shading, unnatural vowel swaps, phoneme-to-viseme mapping, multilingual lip sync, Cubism mouth keyforms and speech timing. Covers Mandarin, Japanese and adapting to other voices. Triggers include 嘴型設計、嘴形、音素、視素、對嘴、口パク and リップシンク.
---

# Design a speaking mouth for one character

Work from two kinds of evidence. Use the character's portraits to decide **how to draw** the mouth. Use the intended speaker or pronunciation to decide **how it moves**. A convincing smile can supply the right line and shadow but the wrong lip position for speech.

## 1. Set the brief

- Identify the requested deliverable: concept sheet, editable separated art, rig, playback mapping or a combination. Stop at that boundary. For a design discussion, propose the smallest useful pose set before producing assets.
- Identify the primary language and variety, other languages, intended camera distance, smallest displayed face, emotional range and available driver. Ask only for missing choices that change the design. If no portrait exists, establish a neutral and one expressive face before drawing a full set.
- Preserve approved expressions. Select a resting mouth, an ordinary small opening and a larger conversational opening as style references. Set aside comic grins, screams and novelty mouths unless the user wants them to define speech. Do not use a rejected vowel sheet as a tracing source.
- Record the existing model's parameter IDs, ranges, defaults, expression overrides and tracker outputs if available. Distinguish a shape that the artist can draw from one the player can actually drive.

## 2. Choose poses by visible contrast

Read [the articulation guide](references/articulation.md) for the anchor sketches, language examples, timing and diagnostic probes. Use one shared set of physical actions for the face, with separate pronunciation rules for each language. Avoid choosing an alphabet as the art inventory.

Sketch rest, a complete lip seal, a relaxed open mouth, a shallow spread, a small pursed opening and a larger round opening on the same face. Compare the two round poses at the smallest target size. Add mid, lip–teeth, tongue or sibilant variants where actual words expose a missing contrast. Permit a subtle change in the same drawing rather than requiring a new layer per sound.

Make one row per proposed anchor. For example:

| ID | Sound in context | Required observation | Preserve | Decision |
|---|---|---|---|---|
| C2 | /m/ between open vowels | Contact reaches both corners before release | Slightly sad corner slope, no visible cavity | Use the resting line as a guide; redraw compression |

Keep the row ID through reference selection, trace, adaptation and playback. Record which distinctions merge at a smaller scale and what the driver can reproduce.

## 3. Select references before tracing

1. Prefer approved drawings and authorized reference frames at comparable yaw, pitch, lighting and effort. For missing poses, draw studies or use a permitted image generator. No generator is required.
2. For generated studies, keep character conditioning, framing, rendering style and lighting fixed. Vary one visible cue per batch. Try descriptions such as “lower lip just touching upper teeth” or “small rounded opening, relaxed corners”. Treat tags as approximate search terms. Reject an attractive picture that fails the contact test.
3. Produce all requested groups before selection if working in batches. Keep candidate IDs and generation settings with the local sources. Show the best candidates and a backup per uncertain group as equal-scale face views with aligned mouth crops. State the useful feature and the defect to correct. Reject a whole group if none show the needed action.
4. Honor the requested approval process. If the user wants to select references, stop at the sheet and wait. Do not treat approval of a source as approval of the adapted drawing. If selection is delegated, record the choice and proceed.

## 4. Register, trace, then adapt

Register each source to the neutral canvas using stable facial landmarks, such as both inner eye corners. Check the nose base as a third landmark. Match translation, rotation and uniform scale once. Reject an incompatible perspective instead of stretching the mouth. Never fit by mouth width, mouth center or the moving chin. Save the transform and a common crop rectangle with room for jaw travel.

Use a grid over the enlarged source **before** drawing. Use the editor's grid or run [mouth_grid.py](scripts/mouth_grid.py) with Python 3.8+ and its standard library. Set `S` to the directory containing this `SKILL.md`. The first command makes a tracing guide; the second compares an aligned render.

```sh
python3 "$S/scripts/mouth_grid.py" source.png guide.svg --origin 131 247 --step 8
python3 "$S/scripts/mouth_grid.py" source.png proof.svg --origin 131 247 --step 8 --candidate redraw.png
```

Use trusted PNGs exported at one pixel per canvas unit. Give the crop's top-left edge in full-canvas pixels, x right and y down. The grid follows global multiples of the step. Use the same bounds and scale for both images. The helper checks PNG framing and dimensions, not pixel decoding or landmark alignment. It never fits or shifts a crop. Toggle `grid`, `reference` and the half-opacity `candidate` in an SVG editor. Use a new output name each time. Keep proofs private: they embed the complete input PNGs, including metadata such as author names and generation settings. Export only the clean artwork, never the guide.

- **Observed trace:** Mark both corners, the seam center, upper and lower extrema, curvature changes, contact spans and the ends of visible shadow. Follow tapered ink with a filled contour. Keep inferred areas behind lips separate from observed edges. Save this trace before correcting anatomy or style.
- **Adapted drawing:** Keep the selected gesture. Match the approved portraits for corner taper, broken versus continuous lip line, cavity hue, tooth value, tongue contrast and lower-lip shadow. Sample the shadow relative to nearby skin under the same light. Compare its offset, width, softness and opacity at equal scale. Avoid copying photographic shading onto a flat face.
- **Style proof:** Show the approved portrait, registered trace and adaptation in that order. Compare a full face at normal size and a close-up. When only the shadow looks wrong, keep the silhouette fixed and correct the shadow across the family. Get the requested art approval before propagating the treatment to the rig.

## 5. Build continuous mouth controls

- Separate the cavity, clipped interiors, lip silhouettes, seam ink and any shadow that slides. Extend hidden fills through the largest opening and turn. Keep a single visible owner for the closed line. Leave teeth and tongue out if the style omits them.
- Draw a shared upper and lower seam at closure. At open keys, keep the corners joined and move the lower contour farther than the upper unless the reference shows otherwise. Let the chin and its shadow follow the jaw. Keep upper teeth attached to the upper face. Clip interior surfaces to the aperture and suppress them fully at closure.
- Start with closed, conversational and wide openings across sad, neutral and happy forms. Inspect the halfway poses. Correct pinches and leaks there before adding more extremes. Use matched contour landmarks and consistent mesh order; move vertices rather than crossfading two outlined mouths.
- Separate emotional corner lift from speech width and rounding. Preserve the expression's brow, eye and cheek motion. Give the speech driver control of the gap while active. Keep width and projection compatible with contact; never let a smile reopen a required seal. Return to the **current** expression when speech ends.
- For an open/form-only rig, tune the opening surface and keep emotional form legible. Document which gestures collapse together. Add independently driven spread, projection or contact controls only when the host can bind them. Keep existing vowel inputs as adapters when required; do not let a legacy interface dictate the artwork.
- For microphone level alone, drive bounded opening with a noise floor and a controlled release. Do not claim to distinguish phonemes from volume. For tracking, calibrate rest and limits on the actual performer. For aligned audio or estimated text, follow the timing procedure in the articulation guide. Give each output one final writer.

## 6. Prove the result at the requested level

Freeze unrelated motion. Check rest → seal → open → seal, spread → round, and lip–teeth → open where supported. Inspect contact, midpoint, peak and release. Repeat with a smile, a frown and both head-turn directions. Look for double seams, teeth flashing at closure, detached shadows, flipped triangles and jaw collisions. Compare untouched landmarks as well as the intended movement.

For a playable rig, repeat in the exported player at normal speed, the lowest supported refresh rate and a higher rate. Offset the first sample within a frame. Compare the same utterance at different text speeds, interrupt it mid-word and change expression during a held vowel. Check pause and seek when the source supports them. Record the worst in-between frame, not just the best endpoints.

Return the requested work with a concise record of **pose ID → reference → deliberate change → evidence**. Separate art approval, parameter response and observed playback. Mark unavailable checks unverified. Do not claim runtime success from a static sheet or a simulated input trace.
