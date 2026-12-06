# Production plan (made from the SCRIPT, shown BEFORE any image prompt is written)

When the script is approved, read it line by line and work out everything the video can do. Show him this plan in chat (tables, plain words).
Only after he says "go ahead" (or similar) do you write the image prompts. Never give image prompts first.

## 1. Beat map
One row per ~2 s beat of the script (rough timing from word count, exact timing after the voice): beat no., words, what the picture shows,
which plate, which character(s), expression, who talks (mouth moves ONLY for them), join (hard / whip), motion.

## 2. Cast
Every character the story names or needs: name, look (age, clothes, signature prop), how many images (see 3), plain full-figure on a flat backdrop.
One image per named person (introduced one by one, big, centred). Never group images for named people.

## 3. Action inventory (this is what makes the people move and explains the story)
Go through every verb in the script that a character does and make a pose variant for it: kicking, slapping, punching, pointing, pushing, falling,
running, hiding, bowing, saluting, laughing, shouting, writing, handing over, hugging, throwing, drinking, sneaking, pleading, fainting ...
List: character -> pose names (e.g. ADM-kick, ADM-slap, ADM-shock, VIR-bow, COLE-point). Every variant is the SAME person (same face, costume).
Also list the reaction pose for the one who is hit (recoil / fall) so an action reads as cause and effect.

## 4. Plates and camera angles (matched to the references 2026-12-05)
Every place (empty background, no people), incl. maps with a pin, close-ups (desk, door, deck), establishing wide shots.
**One place is drawn from 2-3 camera angles**, never one plate for the whole scene: the references change the picture every ~2 s and never run
the same plate more than 2 shots in a row (`render2.py --check` fails 3 in a row). Mix these shot types through every scene:
- front full figure (feet on the floor), waist-up reaction, back view (character walking away / looking at the place),
- over-the-shoulder: a big blurred back/shoulder of one character in the foreground, the other small and sharp further back (depth),
- top-down / high angle (crowds, a desk, a deck), low angle (the powerful man, a tower),
- POV insert: a hand on a stack of papers, a hand holding a pocket watch, coins in a palm, a hand pointing at the place,
- empty establishing plate ONLY as a quick ~1 s opener of a new place (max 1.5 s; longer needs `"hold": true` and a reason).
Count per film of ~2:30: 25-35 plates/angle plates, 25-35 character/pose images, 6-10 hand/prop inserts (~60-75 images). Tell him the count.

## 5. Props and text
Every prop that carries text or time: letter, telegram, sign, newspaper, headline, poster, clock/watch, map. The references show documents as
**photoreal close-ups in a hand or on a desk** (old paper, wax seal, string-tied stack), not as a blank sheet filling the frame. Typed text
(`label_full`) only for a SHORT headline of 2-5 words, on a prop that sits in a hand/desk image, never a full-frame blank page and never over
a character's face. State the exact text and which beat types it; clocks: which beat sweeps time and how far.

## 6. Motion plan
For each beat what moves: enters (pop / slide / drop), body motion presets (jump, shake, lunge, recoil, hop, sway, nod, stomp, wobble, slap_hit,
fall), pose swaps on key words (an action = swap to the action pose on its verb + a `motion` on the doer and on the one hit), plate push, whip
transitions, punch zooms, blur-behind pairs (first alone, then blurs as the second pops on top). Every beat must have something moving.

## 7. Mouths and eyes
Which beats have someone talking (list them; mouth moves only there), expression per beat (shock, smug, panic, angry, joy ...). Eyes always move.

## 8. Totals and risks
Number of shots (~1 per 2 s), images to make (plates / characters / action poses / props) with a count, what the face check will need (every
face big and above the caption, nothing cropped), anything that cannot be done and the cheaper way (e.g. a crowd -> plate only).
End with: "Say go ahead and I'll write the image prompts."
