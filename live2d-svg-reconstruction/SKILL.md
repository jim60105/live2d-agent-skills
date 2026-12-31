---
name: live2d-svg-reconstruction
license: GFDL-1.3-or-later
metadata:
  author: Jim@ChenJ.im
description: Redraw raster character parts as editable, registered SVG groups for Live2D. Use to trace PNG layers on a grid, recover occluded contours, preserve line weight across densities, rasterize named groups or diagnose differences between a vector drawing and its separate textures. Covers overlapping fingers and toes, foreshortened nails and mirrored views.
---

# Rebuild a part in SVG

Start with one high-risk part such as a cuff overlapping a hand. Keep the original, mask and approval renders local. Set `S` to this skill's absolute directory. Use a trusted, self-contained SVG. Run [render_layers.py](scripts/render_layers.py) with Python 3, Pycairo, PyGObject with Cairo support and librsvg 2.46+ (`Rsvg` introspection namespace `2.0`). Use the system interpreter if the image-processing environment lacks GI bindings.

## Register before tracing

1. Recover the logical canvas, crop offset and texture density. Map a local texture point `(u,v)` to `(x + u/density, y + v/density)`. Use pixel centers consistently. Keep this registration fixed for the trace.
2. Fix the SVG's integer width and height. Record the `viewBox` origin and scale, which can differ from the output dimensions. For a full document, keep canvas coordinates throughout. For a small module, use local coordinates and carry its origin into the assembly manifest exactly once. Keep the reference outside the export copy.
3. Mark two stable anchors and any point that must slide, such as a cuff seam endpoint. Draw a grid in canvas units over the enlarged reference. Trace the visible contours, including tips and junctions where one line disappears behind another. Mark inferred spans behind occluders in a separate color or layer.
4. For every reference-based drawing, revision or calibration, show the observed trace over the reference **before fitting it to the model**. Keep the anchors and grid visible. Use the same origin, scale and crop for both. Save this proof in the project's private scratch directory, excluded from version control, and share its local path for [art review](../live2d-art-validation/SKILL.md#review-the-grid-proof). Stop if the proof is missing.

For a turn sheet, identify the anatomical side of each reference and the surfaces visible in each legal pose. Register each view once against the joint and a second landmark such as the ground line. Use the same transform for every detail in that view. Fitting a separate crop to each nail hides position errors.

## Adapt the trace for Live2D

Keep the observed trace intact in the proof. Adjust the drawing to fit the model's proportions and style, including any deformation needed for motion. Explain each deliberate departure from the trace, such as moving a cuff seam so it clears the wrist during a turn.

Redraw the visible surfaces for each angle. Check the anatomical side using a landmark such as the thumb or big toe. If the opposite limb is symmetric, reflect the finished group with a local `use`. For a vertical axis at `x = c` in the parent coordinate system, map each point to `(2c - x, y)`. In SVG, scale horizontally by `-1` and then translate horizontally by twice the axis coordinate.

## Draw overlapping fingers and toes

Read the overlap order at each junction in the registered view. A digit can overlap both neighbors, so drawing in anatomical order may put the wrong contour on top. Paint the farthest digit first and work toward the viewer. Start the nearer contour where one digit first hides the next and carry it smoothly around the tip. End the farther line under it to form a T. Stroking a scalloped silhouette and adding separators afterward can leave a hook or a dark knot at the join.

The skin above the web is continuous. On a folded hand, follow the line between the ring and little fingers back toward the knuckles. Where the overlap ends, taper the ink into a warm, fading crease. A solid line that runs all the way to the outside edge cuts across the back of the hand. Keep the skin fill continuous underneath and check for a sliver of light between adjacent shadows.

Trace the nail plate and its visible ink separately. Keep the color continuous over the curved surface. Where the edge turns out of sight, taper the ink to zero and keep only the visible arcs. If a nail touches a seam, recheck its tilt and tip against the grid before shrinking it.

For a thumb in three-quarter or side view, trace the web, last joint and rounded pad before placing the nail. Follow the angle of the last segment, including any upward turn. Mark how much pad shows below the nail. When the far side rolls out of sight, foreshorten the plate against the dorsal edge and ink just the visible root and near side. A centered oval with a dark arc around the tip makes the nail look like a ring. Check the bare silhouette with the nail hidden, then restore it and check the remaining pad thickness at display size.

Compare the result beside an approved limb at the same canvas scale. Sample the silhouette and interior creases separately. A centered stroke clipped to the inside of its own path shows half its nominal width along a straight edge. Match the visible weight after transforms and clipping. Follow the reference where a crease tapers or changes color.

## Design groups for motion

- Trace the silhouette first. Put Bézier nodes at corners, inflections and extrema. Keep handles tangent across smooth joins. Trace both sides of tapered ink as a filled shape. Use constant-width strokes only where the original line stays uniform.
- Extend paint through the maximum relative motion plus the filtering margin. Overlap mating fills under a single owner of the seam ink. Toggle the front layer off to check the hidden extension. Redraw a folded replacement if the underside becomes visible.
- At a bare wrist, carry the inner forearm shadow onto the heel of the hand. Fade the hand paint along the forearm axis and reach full opacity before the forearm outline curves around its hidden end. Check both edges at the drawing switch, midway through the turn and at contact. A hard cut across the shadow can remain visible even when the outlines meet.
- When both hands show the same surface in reflection, reuse the complete drawing from `defs`, including the wrist fade and nails. Keep separate export groups with their own pivots and paint order. Check each hand alone, then together. For an exact comparison, undo the reflection inside a temporary SVG before rendering both views with the same viewport. A negative transform on the rasterizer's drawing context can clip masked paint.
- Put each independently moving or masked surface in its own top-level `<g id="CuffFront">`. Keep a surface's inseparable ink, grain and highlights inside it. Put shadows that slide across another surface in separate groups. Order groups back to front. Use unique IDs beginning with an ASCII letter followed by letters, digits or underscores.
- Keep gradients, patterns and clips in `defs`. Use explicit coordinate units for continuous material across adjacent panels. Avoid parent opacity, blend modes or filters spanning split groups. A translucent parent applied twice changes the overlap. Outline text and use local vector references only.

## Check the vector source first

Inspect the XML tree. Check that each `href` and `url(#id)` resolves once inside the document. Follow references through nested uses and gradients. Reject cycles, missing paths, nonfinite coordinates and transforms that collapse an axis. Remove empty clipped subgroups and definitions that no longer have consumers. Preserve independent instances that have different masks, poses or physics.

If the model already has a vector export pipeline, regenerate only the changed groups and verify their coverage in the target player at neutral, intermediate and extreme poses. Change the SVG or generator, not the crops. Skip the standalone comparisons below.

## Render two proofs for a standalone redraw

```sh
python3 "$S/scripts/render_layers.py" cuff.svg proof1
python3 "$S/scripts/render_layers.py" cuff.svg proof2 --density 2
```

Choose new output directories. Expect `whole.png`, numbered full-viewport transparent PNGs and `layers.json`. Keep all export groups visible and nonempty, including variants. Export incompatible visibility states separately. Discard incomplete directories on render failure. Split large documents into registered modules before increasing density beyond the renderer's pixel limit.

1. **Check separation at export density.** Composite the numbered renders back to front at native size on transparent backing. Toggle the result against `whole.png`. Inspect clip boundaries and shared gradients. Resolve missing paint or incorrect group compositing before judging the trace.
2. **Check the redraw at the approved scale.** Review both outline sides and the thinnest strokes at display size. Inspect hidden extensions separately. To diagnose an unexpected shift, overlay the render on the reference or blink between them with the same origin, backing and visibility. Judge the adapted drawing by the approved visual intent and motion, without requiring a contour match.

For doubled contours, inspect origin and density before adjusting paths. For a disappearing line, compare 1× against 2× reduced to display size. Increase density on the affected module only if the intended renderer preserves the improvement. Never accept an aggregate silhouette score in place of checking holes and contact points.

## Deliver

Return editable SVG, layer manifests, local paths to the proofs and any unresolved deviations. Never commit proof images. Use `canvas: [width, height]` in logical pixels and back-to-front `layers` entries with `id`, relative `file`, `x`, `y` and `density`. The renderer writes zero offsets for full viewports. For local modules, place each group at the recorded module origin in a separate full-canvas manifest. Preserve explicit pivot and mask notes for the rig. Keep generated PNGs separate from the vector masters.
