# From pronunciation to visible movement

## Choose contrasts a viewer can see

Treat a phoneme as a sound distinction in a language and a viseme as an observable speech pose. Expect several sounds to share a pose and one syllable to traverse several poses. Use the labels below as sketch notes, not required model parameters. Start with the fewest anchors that pass the intended shots. Add a corrective key before adding a new control.

| Sketch | Look for | Distinguish from |
|---|---|---|
| Rest | The character's habitual idle seam or slight gap | Active quiet, which may need closed lips even during an open smile |
| Seal /m p b/ | Upper and lower lips meet across the seam; slight compression if visible | A line painted over a still-open cavity |
| Lip–teeth /f v/ | Lower lip draws in toward upper incisors; narrow air path | Full bilabial closure or a broad grin |
| Narrow channel /s z/ | Shallow gap, nearby teeth if the style shows them | A smile forced by stretched corners |
| Forward channel /ʃ/ | Slight lip projection and less spread than /s/ where visible | A full rounded vowel; adapt for the actual speaker |
| Open /a/ | Lower rim and jaw descend; broad opening, relaxed corners | A shout with maximum teeth or jaw travel |
| Spread /i/ | Low opening, wide span, no obligatory upward curl | Emotional happiness |
| Mid /e/ | More vertical clearance than /i/, less spread | A scaled copy of the open key |
| Round /o/ | A rounded opening with space inside | A mouth shrunk around a fixed center |
| Close round /u/ | Smaller aperture and stronger projection than /o/ | Closure or a kiss expression |
| Front round /y/ | Rounded lips with a high front tongue, if visible | A forced tongue reveal; share /u/ when indistinguishable |

Treat tongue-tip actions such as /l/ as optional interior accents. Let the next vowel shape the lips through less visible consonants. Do not draw a tongue, white teeth or realistic lip volume solely because a phonetic description mentions them. For another language, choose two words that contrast a missing gesture, watch the speaker at delivery scale, and retain the extra key only if it helps.

## Derive gestures from readings

Use aligned sound labels when available. Otherwise obtain the intended language, variety and pronunciation, preferring a supplied reading or a local pronunciation lexicon over guessing from the script. Keep a source span for each syllable or mora. Resolve context before splitting display pages; never schedule a sound on both sides of a cut. If readings are uncertain, mark them and use a mild neutral opening without losing the next known sound.

### Taiwan Mandarin

- Resolve words before individual characters. Compare 銀行 (yínháng) with 行人 (xíngrén). Separate tone from vowel quality. Do not assign a distinct lip shape to each tone; use phrasing to vary timing and emphasis.
- Recover the onset, glide, vowel and ending. Expand abbreviated Pinyin finals such as `iu` to `iou` and `ui` to `uei`. Resolve `un` by context: compare `lun` with `jun` (ün). Recover ü after j, q, x and in `yu`. Do not treat the written i of `si` or `shi` as the spread vowel of `mi`.
- Sketch 白 /pai/ as **seal → open → narrower front finish**, 花 /xwa/ as **round glide → open**, and 雨 /y/ as **front round**. Keep the glide brief. Keep the mouth from snapping shut on final /n/ or /ŋ/. Let the lower jaw ease up instead.
- Try 「爸爸抱娃娃。」 Count five syllable intervals. Keep distinct releases for the three initial bilabial closures. Make the second syllable of a reduplicated word lighter only when the chosen reading calls for it.

### Japanese

- Follow the spoken reading, not isolated kana glyphs. Treat しゃ as one contracted mora; hold the previous vowel through ー. Use っ to prepare and lengthen the following constriction. Reserve lip closure for a following bilabial, as in きっぷ, rather than closing for every っ as in きって.
- Adapt ん to its neighbor. Compare さんぽ with さんか. Avoid a full lip seal before /k/. For standard Japanese ウ, try less protrusion than Mandarin ㄨ. Compare the two on the same face rather than imposing a fixed ratio.
- Check long versus short vowels and weak or devoiced vowels against the selected voice. Do not infer the language of a Han-only line from its characters alone.

### Other voices

Try English “map”, “fan”, “see” and “shoe” for seal, lower-lip contact, spread and rounding. Follow the chosen accent. Compare the start and finish of “my” to a sustained open vowel. Build equivalent probes with a fluent speaker for any other variety. Fit the gesture to visible motion, not the letter name.

## Time and blend the gestures

1. Choose one source of position. For aligned speech, normalize timestamp units and offsets once, then sample the actual media position. Hold during pause, resample on seek, and keep gaps quiet until playback ends. For live input, timestamp samples and measure latency before adding smoothing. For text-only preview, sample elapsed monotonic time independently of character reveal, rendering frequency or typing speed.
2. For an untimed sketch, try 200 ms per ordinary syllable, less for a weak one, more for a phrase ending. Example for 白: 0–50 ms seal, 50–150 ms open and 150–200 ms narrow. Treat these as rehearsal marks, not language constants. Fit to real timings when available. Keep repeated syllables and the final release. Never shorten a sound just because more letters were revealed.
3. Start preparing compatible features before the boundary. Let the lips round in advance of /u/ while a preceding closure still holds. Enforce the seal through its contact interval; blend the release, not the contact away. Do not anticipate an opening across an explicit pause. At high speed, reduce excursion before sacrificing a visible contact.
4. Blend pose deltas from the same baseline. For competing weights `w`, divide by `max(1, sum(w))` after rejecting invalid values and clamping negatives to zero. Preserve low effort. Keep contact gates separate from that average. Avoid stacking tracker smoothing, animation easing and player damping on the same gesture.
5. Keep an active quiet interval distinct from an absent speech stream. Hold a quiet seam during silence. On end or interruption, release only the outgoing utterance's controls to the current expression. Invalidate late callbacks before a new utterance takes over. Completing text reveal must not end speech. If automatic progression promises uninterrupted speech, wait for both reading and playback; keep manual interruption explicit.

## Diagnose by isolating one variable

| Symptom | Discriminating probe | First correction |
|---|---|---|
| Every vowel looks happy | Hold /i/ across neutral and sad faces | Separate width from corner lift |
| A white flash appears on /m/ | Freeze just before contact with interiors visible, then hide teeth | Fix clipping or the shared seam before changing timing |
| A rounded mouth looks pasted on | Blink between full-face rest and round with the same lighting | Check anchor drift, line taper and displaced shadow |
| Speech flaps or trails | Compare raw targets, final rig values and rendered frames at equal times | Find the second writer, duplicate smoothing or wrong clock |
| A consonant disappears at low refresh | Shift playback start across one frame period and sample again | Protect the contact window within the available sound interval; report display limits |
