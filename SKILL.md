---
name: voggle-style-reels
description: >-
  Makes "voggle" story Shorts: 9:16, 1-2.8 min true-story explainers told by the user's own deadpan voice-over over
  layered cut-out puppet scenes (empty photoreal background plates + cut-out characters/props that pop in, bob and
  swap poses) with cartoon googly eyes and mouths on every face, one big white word at a time as captions at 52%,
  hard cuts plus whip blurs, music bed, an ironic last line. Combines our measured study of 10 reference films
  (references/STYLE_BIBLE.md) with the MIT-licensed voggleskillv2 pipeline (hachinalabs), ported to Mac.
  Asks the start questions, writes the script (if asked), shot list and Gemini image prompts, builds locally,
  shows test frames, and renders only after the user's OK. Free and local (Python/OpenCV renderer, whisper.cpp, ffmpeg).
  Use for "/voggle-style-reels", "voggle style", "googly eyes story short", "cartoon eyes on real photos",
  "true story short like the headless chicken / Julius Caesar pirates video".
---

# Voggle story Shorts

`SKILL` = this folder. `PY` = `/Users/abhijeettomar/Documents/AST_BTS Edit/07_Scripts/.venv/bin/python`.
Read `references/STYLE_BIBLE.md` first (all numbers). `references/Voggle_Style_Notes_hachinalabs.md` = the other study (titles, topic wins/flops).
Pipeline scripts: `SKILL/pipeline/` (MIT, from voggleskillv2, see `LICENSE-voggleskillv2-MIT`).

## Hard rules
1. Format only: own characters, art, script. Never name or copy the source channel.
2. Free and local: no credits, no cloud render, no generated voice. `.hyperframes/credit-limit.json` stays `{"credits": 0}`.
3. **The voice is the user's own recording** (no Kokoro). No recording yet: write the script, wait.
4. **He makes the images** (Gemini app route). Never create image assets yourself: give the prompts in chat (not as a file link), wait for his files.
5. Storyboard / test frames before the full render; render only after his OK; one render at a time.
6. Setup first: if `SKILL/models/face_detection_yunet_2023mar.onnx` or `import cv2` is missing, say what `SKILL/setup.sh`
   downloads (YuNet face model 230 KB from github.com/opencv/opencv_zoo, pip packages opencv-python-headless/numpy/pillow/soundfile) and
   ask before running it.
7. Project folder `09_Videos/<ID>_<Name>/` (`07_Scripts/new_video.sh`); work in its `v2/` subfolder; finished MP4 in `07_Export/`, then
   `hub_project` + `hub_register_version` so he can note frames in VideoHub, then stop for notes.
8. Music: his Epidemic Sound bed via `07_Scripts/mix_music.py` (ducked, -14 LUFS). `pipeline/music.py` synth score only if he asks.
   Like/Subscribe/Bell clip is NOT used here (no CTA in this style).
9. Names in captions spelled as he spells them; British spelling only if his voice is British.

## Start questions (ask ALL in one message, then wait; ALWAYS ask the language)
1. **Language:** which language is the script, voice-over and captions in? (English, Hindi, Hinglish in Roman letters, other.) Never assume.
2. **Topic:** what is the topic? (One line is enough; or "propose 3 true stories with sources". Best: a trickster fooling the powerful, or
   an animal acting human; avoid mostly tragic stories.) The title is NOT asked: generate 3 title ideas from the topic (3-7 words,
   "The X Who Y" / "They Y") when the script is shown, and let him pick or change.
3. **Script:** written already, or should I write it from verified original facts (250-550 words, ~205 wpm in English, one dry ironic last line)?
   Show it in paragraphs.
4. **Voice:** do you have your voice-over file yet? (path, or "after the script")
5. **Length:** 75-160 s, or "depends on the voice-over".
6. **Images:** Gemini route (I write the prompts, you paste them into the Gemini app and save the files; one reference image per character first)?
7. **Look:** era/place and colour grade (I suggest one). Image style is cinematic PHOTOREAL by default (`references/default_image_style.md`); only ask about cartoon/3D if he mentions it. 1-3 main characters with one signature prop each.
8. **Eyes:** big googly eyes like the references (default) or the small almond version?

Language rules: caption language = voice language. Hindi/Hinglish: captions in Roman Hinglish (his rule), whisper `-l hi`, and the ~205 wpm /
word-count targets are for English only (measure the real pace from his voice and keep ~2 s shots). Pass the language to `whisper_words.py`.


## Visual rules (his notes on v1 and v2, 2026-12-05: NEVER break these; `render2.py --check` fails the build on 1, 2, 4, 9 and 10)
1. **Characters FIT the frame like the references (rule changed 2026-12-05 to match them 100 %).** Standing shots show the FULL figure with the feet
   on the floor (feet at y 0.88-0.96, head top >= 0.06, face at y 0.20-0.32, `height` ~0.75-0.95); waist-up shots only for reactions and
   talking (face y 0.22-0.30). Never cut at the sides (`clampx()`) or the head. Eye distance >= 40 px (30 px in a group). Plates push 1.0 -> 1.04.
   A face never sits under the caption (no face between y 0.455 and 0.585) and no main face lower than y 0.42.
2. **Mouths like the references.** The real face stays (no inpaint, no mouthless prompts). A QUIET face keeps its real mouth (`neutral`,
   `puzzled`, `proud`) or gets a thin hand-drawn line (`deadpan`, `sad`). A BIG reaction gets a solid near-black mouth over the real one:
   `shock` (round), `panic` / `angry` (open), `joy` (grin + teeth + tongue), `smug` (open grin, tongue out). `talk: true` = the solid mouth follows
   the voice; only on the main face where the story has someone speak or shout. Eyes always keep moving: pupils wander, blink ~2 s.
   Expressions change between shots.
3. **Captions:** Nunito Black (`SKILL/fonts/Nunito-wght.ttf`, OFL, set to its Black instance), 86 px, white, dark soft shadow, at y 0.52.
4. **Never two characters side by side at the same time as a blurred copy.** Show the first character ALONE, sharp; then it blurs (`blur: 6`,
   `blur_ramp: 0.3`) and slides slightly aside while the second pops on top (`PAIR()` / `pair()` in build_spec: two shots, A alone then A blurred + B).
   No fixed-blur backdrops, no group images as backdrops or as the subject of a named-people shot. A small group image is allowed only if its main
   face passes the 30 px check at full-width fit (X-officers, X-sailors-cheer did); otherwise use plates only.
5. **Comedy mouth work** (tongue out, wide grin) only on big reaction beats, STILL unless the character is talking.
6. **Introducing named people = one by one.** Each person gets his/her own big full-figure image, shown centre on his/her name (slide in from
   alternating sides). Never a group shot with names read over it; the image list needs one full-figure image per named person.
7. **Props that carry text are written on.** A letter / telegram / sign / newspaper shows the story's own text, typed in as the voice says it
   (`label_full`, `label_dur`, `label_delay`; later shots of the same prop use `label_delay: -99`). Never an empty letter. Keep it a short
   headline (2-5 words) on a photoreal paper in a hand / on a desk, as in the references; no full-frame blank sheet of typed lines (rule 10).
8. **Time props move.** A clock / watch shows time passing as the story says it (`clock_dur`: the minute hand sweeps an hour; our numerals and
   hands are drawn over his watch image).
9. **`--check` also fails when a character is cut off at the sides (real extent measured before the frame crops it) or its head is cut at the top.**
   Before a render also preview a strip of 4-5 times inside one pair shot (before / after the second character enters) and one talking shot.
10. **Picture changes like the references (side-by-side study 2026-12-05, bible section 12):** never the same plate 3 shots in a row (2 max, then a
   new place or another angle of it), an empty plate max 1.5 s (`"hold": true` for the one deliberate reveal), median shot <= 2.3 s, max one shot
   over 6 s. Mix camera angles: front full figure, waist-up, back view, over-the-shoulder with a big blurred foreground figure, top-down, low angle,
   hand / prop inserts. Documents are photoreal inserts in a hand or on a desk; typed text only a 2-5 word headline, never a full-frame blank sheet.
   `--check` fails on these too.

## Workflow (stop points marked STOP)
1. **Story + script + 3 generated titles** (bible section 3 + `08_Styles/00_SCRIPT_RULES.md` where they don't clash; no CTA, ironic last line wins). STOP: show script.
2. **Production plan, from the script alone, BEFORE any image prompt.** Read `references/production_plan.md` and work out everything the video can do:
   beat map, cast, ACTION INVENTORY (a pose variant for every action verb: kicking, slapping, pointing, falling, bowing ...), plates, props with the exact
   text to type / time to sweep, motion plan (people must move), who talks, expressions, totals. Show it to him in chat. STOP: wait for "go ahead".
3. **Only after "go ahead": the image prompts, in chat** (rules below; if he asks for the prompts directly, show the plan summary and the prompts together). STOP: wait for his saved images folder. Never give prompts earlier.
4. **Voice:** `PY SKILL/pipeline/whisper_words.py <v2> <voice file> [lang: en|hi]` -> `voice.wav` + `words.json`; check wpm. (If the voice already
   exists before the plan, the plan can use real timings.)
5. **Shot list** `shotlist.md` with real timings: one shot per ~2 s on phrase boundaries (bible section 2), per shot: background `Bxx`, characters + poses,
   **expression for every face**, who talks, motion, join (hard / whip), enter, pose swap word, face height. 3-5 hero shots may run 4-8 s. STOP: show it.
6. `PY SKILL/pipeline/gemini_import.py <gen_dir> <his folder>` -> `images/NN.png`; then `organize.py <v2> <gen_dir>` (cut-outs),
   `faces_auto.py <v2>` (eyes; a `P-` prop that shows a person must be named explicitly: `faces_auto.py <v2> P-name`).
   LOOK at `chars/faces_check.jpg` and the magenta/green check sheets; regenerate bad cut-outs rather than patch.
7. **Spec** `shots2.json` (start from `pipeline/build_spec_example.py`; schema at the top of `pipeline/render2.py`): `zoom`, `pan`, `whip`, `punch`, `cap_y` 0.52,
   chars: `pose`, `swap`, `expr` + `expr_swap`, `expr_extra`, `mouth_on`, `talk`, `motion`, `x`, `face_y`, `height`, `enter`, `gaze`, `eye_size`, `bob`, `tilt`,
   `edge`, `fill`, `label_full`, `clock_dur`, `blur` + `blur_ramp`.
8. **Check, then test frames:** `PY SKILL/pipeline/render2.py <v2> --check` (must print `CHECK: OK`), then `--preview t1,t2,... --tile 432` incl. a strip of
   4-5 times inside one pair shot, one action shot and one talking shot. STOP: show 3 frames or a contact sheet.
9. **Full render** `PY SKILL/pipeline/render2.py <v2>` (24 fps default, like the references; ~45 min per 164 s on CPU; background; report progress every 5 % with Monitor), then mix music + voice
   (voice levelled to -14 LUFS first), mux, check against bible section 9 (`references/measure_pacing.py` + `ffmpeg ebur128`). Name files `_vN.mp4`.
10. VideoHub handoff (rule 7), his notes, fix by editing the spec and re-render.
11. Before upload tell him: YouTube "altered or synthetic content" label ON, factual title, main sources in the description.

## Image prompt rules (step 3)
- **Every prompt starts with** `Generate a VERTICAL PORTRAIT image, 9:16 aspect ratio (1080x1920), taller than wide. Never landscape or square.` and ends with
  `Vertical portrait 9:16 image, NOT 16:9 and NOT square.` Photoreal STYLE/Avoid lines from `references/default_image_style.md`.
- **Faces are normal** (real mouth, real expression that fits the beat: open-mouthed shock, sly smile, worried frown). The old NO MOUTH rule is
  gone (2026-12-05): the references keep the real face and draw a solid mouth over it only for big reactions.
- **Action variants:** one prompt per (character x action) from the plan's action inventory: kicking, slapping, punching, pointing, falling, bowing, running,
  shouting, hiding ... the SAME person (upload that character's first image with every variant and say: *"This is the same person as in the image. Keep the
  face, hair, beard and clothes exactly identical."*), full figure, clear readable action silhouette, flat solid backdrop, normal face. Also the reaction poses
  (the one who is slapped / kicked / falls). Name them `<CHR>-<action>` (e.g. `ADM-kick`, `ADM-slap`, `COLE-point`).
- **One full-figure image per named person**, plates empty (no people), props plain; give the prompts in the chat itself (numbered blocks with the
  save-as file name; shared STYLE line + endings written once is fine; offer the full per-image text if he wants it).
- **Angles, not only front views:** for every scene ask for 2-3 plate angles of the place, back-view and over-the-shoulder versions of the main
  character, and 6-10 hand/prop inserts (photoreal paper in a hand, coins in a palm, a hand on a pocket watch). Count ~60-75 images for 2:30 and
  tell him the count before he starts.
- Backdrop colour: green by default, blue if the clothes are green-ish, green if the clothes are blue; never magenta.

## Motion rules (people must move)
Every beat has something moving: entrances, `bob`/tilt are automatic; add `motion` presets for actions and reactions (jump, shake, lunge, recoil, hop, sway,
nod, stomp, wobble, slap_hit, fall) timed to the verb, plus the action pose swapped in on that word (`swap`). The doer lunges, the one hit recoils or falls
(`motion: [["lunge",0.2,1]]` on the doer, `[["recoil",0.35,-1]]` / `[["fall",0.4,1]]` on the other). Idle people sway/hop so nobody is frozen.

## Eyes, mouths, expressions
Eyes blink (closed lid), wander and glance, brows wiggle; every face gets an `expr` (lids, pupil size, brows, resting mouth shape). The mouth is
still unless `talk: true` (then it follows the voice). Always give each shot an expression; a neutral face in every shot looks dead. Test frames must
show shock / smug / angry / panic faces and one talking shot.

## Gotchas (from the hachinalabs run)
- Keyer reads the backdrop colour from the image border and removes it everywhere; shadow-as-backdrop rules eat black coats on blue.
- Profile faces: both detected eyes land on one eye; layers.py spreads them. Haar misses beards, mediapipe 0.10 has no `solutions`: use YuNet.
- Close-ups magnify eye-landmark errors: check them frame by frame. Prop text: SDXL can't write it, use `label`.
- Blink draws a closed lid, never removes the eye. Use Python for time lists, not shell decimals.
- Arms must reach a body or enter from the frame edge (`edge`).

## Status
2026-12-05 side-by-side with the references (bible section 12): eyes (small pupils, no glint, brows only angry/sad), solid mouths, smaller inpaint
(no more brown patch), 24 fps default, pacing gate in `--check`, angle mix + photoreal document inserts in the plan. R20 and R21 were made before
this and fail the new pacing gate (same plate 3+ shots, empty plates held).
Merged 2026-12-05 and run end to end on a Mac: demo film `09_Videos/R20_Voggle_Dreadnought_Hoax` (v1-v4, 164 s, rendered with this pipeline).
Added after v4 and NOT yet used in a film: plan-first workflow, action-variant image prompts, `motion` body presets (smoke-tested on one shot).
Open on that film: four friend images (ADR-N, GUY-N, ANT-N, DG-N) are still stand-ins.
