# Voggle style: measured style bible

Source: 10 reference Shorts (9:16, 1080x1920, 24 fps, 85-173 s, median ~158 s) in
`09_Videos/voggle style tutorial/referance video/`. Numbers below are measured (scene detection at 0.25, whisper word
timings, ebur128, frame strips). Analysis files: `09_Videos/voggle style tutorial/analysis/`.
"Voggle" = the googly-eye cartoon faces drawn on photoreal stills. Genre only: never name or copy the reference channel.

## 1. Format
- Story-time Short, "true story so unbelievable it sounds fake": one person or one animal, one absurd situation, a dry
  ironic last line. Real history / science / odd facts (Julius Caesar and pirates, headless chicken, fake spies, Clever Hans).
- 9:16, 1080x1920, 24 fps. Length 2:15-2:50 (one short 1:25). 270-570 spoken words.
- Narration only: one male voice, fast, dry deadpan British-style delivery. -14 LUFS integrated, LRA 1.5-2.2 LU,
  peaks 0 to -0.8 dBFS. No on-screen host. Light low music under the voice (not measurable apart from the voice).

## 2. Pacing (all 10 videos)
| Measure | Value |
|---|---|
| Speech rate | 179-205 wpm (mean ~198); no pause longer than 0.6 s except 1-2 per video |
| Shots | 36-90 per video; mean 1.75-2.55 s, median 1.6-2.0 s |
| Shortest / longest | ~0.7 s / 4.5-12 s (long = a held map, title card or "reveal" still) |
| Cuts per minute | ~27 |
| First shot | the first story beat already on screen at 0.0 s; first cut at 0.9-1.7 s (one video 6 s) |
Rule: a new picture every ~2 s, never longer than 6 s except one deliberate held reveal.

## 3. Script (what the narration does)
- Opens in the middle of the action, no greeting, no title, no "today": a person doing the absurd thing in sentence 1
  ("The axe cut off the rooster's head, but...", "The man walked into the British Embassy and offered to spy on the Nazis").
- Past tense, plain words, short sentences, one fact per sentence, a joke as an aside ("That was, after all, his
  mother-in-law's favourite part"). Understatement over hype. Named people, real numbers ($4,500, 311 days, 20 talents).
- Escalation in 3-4 steps, a "But" turn around 40-50%, the explanation of how it was possible, the bigger consequence.
- Ends on a dry irony line with a final fact (death certificate "apprentice salesman", "number one", "promoted anyway",
  "And that was a young Julius Caesar being nice"). No CTA, no recap, no outro.

## 4. Picture
- Every shot is one full-frame, photoreal, painterly-cinematic AI still (no stock video, no UI, no text in the art):
  sharp subject, shallow depth, warm key light, one colour grade per story (chicken: dusty gold; space: teal/brass;
  Caesar: Mediterranean orange/blue; trench slug: olive grey). Vignette on every shot.
- Shot types, repeated: wide establishing (empty road, ship, station), full-body person, waist-up character reacting,
  tight close-up on one prop (axe, coins, jar, map pin), top-down/aerial, detail inserts, an old map or document with a
  red pin, a poster or sign when a name matters. The same character keeps the same face, clothes and colour across the
  whole film (consistent character sheet).
- Camera: stills are held with a slow push-in or drift (1.00 to ~1.06 scale over the shot) and a little parallax; no
  rotation. Hard cuts for most joins; about one join in four is a fast horizontal whip: 3-4 frames of strong horizontal motion blur
  (shot out 2 f, shot in 2 f), used when the energy rises or the place changes.
- Grade: slightly desaturated filmic, soft vignette, tiny grain. Colour changes per location but stays warm/teal.

## 5. The "voggle" cartoon face (the signature)
- Flat 2D cartoon eyes + eyebrows + mouth are drawn over the real face: big white sclera with black outline, small black
  pupils, heavy lids; a black open mouth with a pink tongue when talking/shouting. Black outline ~3 px, white eyes,
  no shadow. Looks like a cut-out sticker on the face.
- Eyes animate inside a shot: blink every ~2-3 s, pupils glance (left/up/down), brows change; expression changes
  between shots (shock = wide eyes + small pupils, smug = half-lids + flat brow, panic = round eyes + open mouth,
  dead-pan = lids low, sad = tilted brows + frown).
- Every living thing in a shot can get a face: people, crowd members (smaller), an animal, a slug, a goose. A headless
  chicken gets none. Objects and landscapes get none. Ideas: a thought bubble with an object (honey jar), a sweat drop.
- Size: eyes together about 25-35% of the face width; the mouth one cheek-width. Mouth shape does not lip-sync;
  it holds an open or shut shape per shot.

## 6. Captions
- One word at a time, centred, about 52% down the frame (y ~1000 of 1920), always on top of the picture, even on faces.
- Nunito-style rounded sans, ExtraBold/Black, ~85 px, white fill, ~6 px black stroke plus a soft dark shadow/glow so the
  word reads on any background. Sentence case as spoken, with the comma/full stop kept; ellipsis shown for a pause.
- The word appears exactly on its spoken start and is replaced by the next word; no pop, bounce or colour change.
  Numbers and names stay as written ($80k, 311, Kazakhstan).

## 7. Sound
- Voice at -14 LUFS, peak <= -0.8 dBFS. Low background music bed (tense tuned strings or a quiet march depending on
  topic), ducked under the voice. Occasional short whooshes on the whip transitions and tiny spot effects for key
  props (axe thunk, clink of coins, door); sparse, never covering the voice.

## 8. Structure of an average 2:40 film
0-3 s hook sentence on its first image -> 3-25 s who + the absurd setup (6-10 shots) -> 25-70 s escalation 1-3
-> ~70-80 s "But" turn -> 80-130 s how it worked and the bigger fallout -> last 15-20 s the ironic final fact and the
last line, one held hero image.

## 9. Checks a new film must pass (pacing oracle)
- median shot 1.6-2.2 s, max shot <= 6 s (one held beat up to 10 s allowed), 26-30 cuts/min
- caption word appears within +/- 1 frame of its spoken start
- 170-205 wpm; no silence > 0.6 s
- same character looks identical in every shot; every face shot has its cartoon eyes/mouth; no shot without a caption
- loudness -14 LUFS, peak <= -0.8 dBFS
- first image already tells sentence 1 (no black or logo start)

## 10. Merged findings from the second study (hachinalabs notes, `Voggle_Style_Notes_hachinalabs.md`)
Not re-measured by us; adopted because their frame-diff study is stronger than our still-frame look.
- **Layered, not flat:** each shot = empty background plate + cut-out characters/props. Backgrounds barely move (1-2 px drift
  / slow push); characters pop in with a spring bounce, bob (3-12 px), tilt (+-1.3 deg), swap to another pose image on a key word
  every ~0.3-1 s; props slide or drop in. Not AI video.
- **Frame so the face sits at 20-45% of frame height** and the 52% caption lands on the chest.
- **Hits come from:** tricksters/schemes fooling the powerful, animals acting human, one person + one picturable premise. Flops: grim or
  tragic stories, punny titles, "How X caused Y" titles. Titles: 3-7 words, Title Case, twist hidden ("The X Who Y", "They Y").
- **"See," rewind** at 10-25%, name and date come later (20-40 s). Twist at 70-85%. Some endings cut mid-sentence for comments.
- Real victims: one honest sombre line and no cartoon faces in that shot.
- **Differences we measured (our frames win unless a test says otherwise):** eyes are big white googly eyes with a heavy outline
  and appear on crowd members too (pipeline setting `eye_style`: "googly" default, "almond" = their thin small version);
  captions show a dark edge plus shadow, ~85 px.
- Upload: turn on YouTube's "altered or synthetic content" label; sources in the description.

## 11. Rules added from his reviews of v1 and v2 (2026-12-05)
Characters big but always fit the frame (never cropped at the sides or head); every face has our own mouth that moves only while that character talks;
a pair of characters = the first alone, then it blurs while the second pops on top (never both at once from the start); named people introduced one by
one; props that carry text are written on as the story says it; clocks show time passing. Full list with parameters: SKILL.md "Visual rules".

## 12. Side-by-side vs our films (2026-12-05): reference 07 "The Man Who Sold The Eiffel Tower" vs our R21 (same story), reference 09 vs our R20
Sheets: `09_Videos/voggle style tutorial/analysis/sheets/faces_ref_vs_R21_before_after.png` (row 1 reference, row 2 R21 v1, row 3 after the fixes below).
| What | References | R20 v4 / R21 v1 | Fixed how |
|---|---|---|---|
| Picture changes | median shot 2.0 s, 23-25 cuts/min (scene 0.25) | median 3.3-3.8 s, 10-14 cuts/min, longest 9-26 s | same plate never 3 shots in a row, empty plate max 1.5 s, median <= 2.3 s: `render2.py --check` fails otherwise |
| Same plate | max 2 shots, then a new place or a new angle | one plate ran 3-5 shots (hotel lobby, ship, map) | production plan: every place from 2-3 angles |
| Camera angles | front full figure, back view, over-the-shoulder with a big blurred foreground figure, top-down, low angle, hand inserts | almost every shot the same front standing pose, hands in pockets | plan section 4 lists the angle mix; image prompts ask for each |
| Documents | photoreal paper in a hand / on a desk, no readable text | blank sheet filling the frame with typed Courier text, once covering the character | plan section 5: inserts; typed label only a 2-5 word headline |
| Eyes | white wobbly shape on the real eye, small solid pupil (~0.3 of eye radius), no glint, almost never drawn brows; the lid line does the acting | big pupils with a glint, drawn brows on most faces | `layers.py`: pupil 0.30, no glint, drawn brows only for angry / sad |
| Mouth | solid near-black shape ~0.9 x eye distance wide, salmon tongue, white teeth on grins; real face kept around it | thin smile line + tongue; inpaint smeared the moustache into a brown patch | solid filled shapes (min height 0.24 D, `tongue` = open grin), inpaint shrunk to sit under our mouth |
| Frame rate | 24 fps | 30 fps | `render2.py` default 24 |
| Grade | Y 69-82, sat 15-18 | Y 74-89, sat 15-19 | same: no change needed |
| Rim glow on cut-outs | only some films (07 has a warm edge; 03 / 06 / 10 do not) | none | not a rule |
Decided 2026-12-05 ("100 % same to same"): the four open points now follow the references: quiet faces keep the real mouth or a thin
line, no mouthless prompts and no inpaint, full figure with feet on the floor for standing shots (eye distance >= 40 px), Nunito Black captions.
