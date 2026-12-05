# Voggle Style Notes

Study of [@voggle](https://www.youtube.com/@voggle), written 29 Nov 2026.

**Sample:** the 10 most recent public Shorts (uploaded 20–28 Nov 2026), plus view counts for all 62 Shorts on the channel.
**Raw files** (not included in this skill; make your own with yt-dlp, see SKILL.md) were kept in a `voggle-study\` folder:
- `videos/`: the mp4 files, auto subtitles and info JSON
- `metadata.csv`
- `channel_all_shorts.tsv`
- `analysis/`: one contact sheet per video, with a frame from every shot

**How the numbers were measured:**
- Shot length: ffmpeg scene detection at threshold 0.30. Very similar back-to-back shots can be missed, so the real average is probably a little shorter.
- WPM: word timings from YouTube's auto captions.
- Loudness: EBU R128.
- Some things could only be judged from frames and transcripts, not by ear. Those are marked *(verify by ear)*.

> Goal: understand the *format* so we can build our **own** version. Nothing here means copying their characters, art or face overlays.

## The 10 Shorts at a glance

| # | Title | Uploaded | Views | Length | Shots | Avg shot | Words | WPM |
|---|---|---|---|---|---|---|---|---|
| 01 | They Cursed Rome's Richest Man | 28 Nov | 43K *(1 day)* | 159 s | 52 | 3.1 s | 540 | 205 |
| 02 | The Emperor Who Hunted a Giant Fish | 27 Nov | 582K | 136 s | 70 | 2.0 s | 468 | 207 |
| 03 | They Dropped a Nuke on a Family | 26 Nov | 11K | 119 s | 60 | 2.0 s | 405 | 206 |
| 04 | Who Pooped in Space? | 25 Nov | 644K | 79 s | 39 | 2.0 s | 272 | 209 |
| 05 | The Stork With a Spear Through Its Neck | 24 Nov | 79K | 90 s | 33 | 2.7 s | 305 | 206 |
| 06 | They Banned His Name | 23 Nov | 24K | 69 s | 22 | 3.1 s | 238 | 210 |
| 07 | The Ghost Army | 22 Nov | 1.21M | 159 s | 57 | 2.8 s | 535 | 203 |
| 08 | Henry's Favourite Rock | 21 Nov | 1.34M | 144 s | 69 | 2.1 s | 504 | 212 |
| 09 | The Dog They Sent to Space | 20 Nov | 51K | 141 s | 71 | 2.0 s | 487 | 208 |
| 10 | The Chimp Who Fooled the Art Critics | 20 Nov | 1.73M | 153 s | 59 | 2.6 s | 527 | 207 |
| | **Average** | | | **125 s** | **53** | **~2.4 s** | **428** | **207** |

**Takeaways:**
- They post **one video a day**.
- The videos are **long for Shorts**, typically 2–2.5 minutes.
- Everything is mastered to **−14 LUFS** (−14.0 to −14.2 on all ten). That's YouTube's loudness target, so nothing gets turned down.
- Like rate is high: about 8–13 % of views (chimp video: 151K likes on 1.73M views).

## 1. Story structure

**Hook (first 1–3 seconds): start in the middle of the most absurd moment, and don't name anyone.**
Every video opens with *"The [role] …"* or *"A man …"*, already in the middle of the action:
- "The chimp was handed a paintbrush and a tube of blue paint, and he ate the whole tube."
- "Four soldiers grabbed the sides of a 30-ton tank, and … lifted it off the ground."
- "The navigator crawled into the bomber's bomb bay … he grabbed the bomb's emergency release."
- "The stork stood on top of the thatched roof … with a long wooden spear sticking straight through its neck."

About 10–12 words land in the first 3 seconds, which is enough to put an impossible picture in your head. The real name and date come later, around 20–40 seconds in ("Marcus Crassus", "Qin Shi Huang", "Mars Bluff … 1958"). Holding the name back is part of the hook.

**Setup → "See," turn (about 10–25 %).** After the opening image there's a rewind that explains how we got here, very often starting with the word **"See,"** (used in 01, 03, 07, 09 and 10). This is where the stakes come in: who the person is and why it matters.

**Escalation (25–70 %).** The problem gets worse in short steps of cause and effect: "But …", "So …", "Worse still …". Each step is one picture you can see. There are lots of specific numbers (30-ton tank, 12 holes, 80 cm spear, 600 rubber tanks), which make it feel real.

**Twist (about 70–85 %).** A reveal that changes what the story was about:
- the curse "wasn't finished with him yet" (head used as a stage prop)
- the dead emperor's carriage hidden under salted fish
- Laika died on day one, not after a week
- the critic who wrote "only an ape could have painted them" was right

**Ending: one dry, ironic line, then stop.**
- No moral, no "subscribe", no outro card (the last 8 seconds of #02 are still story).
- The last line often loops back to the hook ("the man who tried to live forever …", "he got exactly what he'd wished for").
- Some cut off **mid-sentence** to get rewatches and comments. #06 ends on "His name was" and never says the name.

## 2. Visual style

> Describes *their* look so we know what to differ from. We'll design our own.

- **Art style:** photoreal, cinematic AI images. Warm golden or teal grading, shallow depth of field, soft vignette. It looks like a period-drama film still.
- **The joke layer:** real-looking people and animals with flat 2D cartoon eyes and a cartoon mouth stuck on the face. Serious image plus silly face is their signature, so **we must not copy it**.
- **Characters stay recognisable** across shots through one prop or costume item: the chimp's striped scarf, the columnist's black glasses, the emperor's black robe and hat. Usually there are 1–3 main characters per story.
- **Motion: separate layers, not one flat image.** *(Corrected after a frame-by-frame check.)* Each shot is a **background plate plus cut-out characters and props** animated on top:
  - characters slide into frame while the background stays still
  - a crossbow slides across a static deck
  - characters bob slightly
  - a character **switches to a different pose image** mid-shot (a kneeling man suddenly clutches his chest)

  On top of that the camera slowly drifts or pushes in, and the cartoon eyes and mouths move with the voice.
- **Transitions:** mostly hard cuts on the narration's beat. Occasionally there's a **whip-pan or zoom blur**, often on "See," or a punchline.
- **Recurring shot types:**
  - a hand pointing into the frame
  - close-up inserts of objects (medicine bowl, paint tubes, crossbow, plastic bag)
  - an **old paper map with a red pin and a line drawing itself** for journeys and locations
  - wide crowd shots for reactions
- **Cut pace:** a new shot about every **2.4 s** (range 2.0–3.1 s). That's roughly one new image per sentence part, and the picture always shows the noun being spoken.
- **Format:** 1080×1920, 24 fps.

### Close-up study (30 Nov 2026: 60 frames from #04, #07 and #10, plus face crops and motion measurements)

**Eyes and mouths:**
- **Shape:** two separate, slightly irregular almond or oval eyes. Each is about the size of the real eye area, so the real nose, beard, moustache, glasses and skin stay visible.
- **Line:** a thin black outline and flat white fill.
- **Pupils:** a small solid black pupil (about 35 % of the eye width) placed to show where the character is looking, often sideways or up.
- **Angle:** the eyes tilt with the head, and the two are often different sizes for a hand-drawn feel.
- **Mouths:** only on characters who react or speak, as a small open "D" or "O" shape with a red tongue. Calm characters keep their real mouth (the officer with the moustache has eyes only).
- **Who gets them:** only the main characters. Background extras (soldiers in a row, crowds, hands) have none.

**Composition and captions:**
- The caption is always at about 52 % of the frame height.
- Shots are framed so the main face sits above it (roughly 20–45 % down), so the caption lands on the **chest or below the face**.
- The caption never moves; the framing does the work.

**Wiggle and motion:**
- The background barely moves: 1–2 px of slow drift over 0.75 s, or none at all.
- The characters move independently, 40–100 px within half a second.
- The heatmaps show only the characters' outlines and props changing, not the scene. So this is **not AI video**. It's **2D cut-out puppetry**:
  1. **Pose swaps** every ~0.3–1 s: the same character in a different pose image, e.g. a chimp's hand going from the floor to holding the tube.
  2. **Pop-in and bounce:** a character jumps in, overshoots and settles.
  3. **Small drifts and bobs:** floating astronauts sway; a prop (the floating turd) slides across.
  4. **A slow push on the background plate.**
- The cheapest way for us is to animate the same cut-outs in our own renderer: spring-bounce in, a 2–4 px sine bob, a ±1.5° tilt, a pose swap on a key word, and a slow plate push. It needs no AI video, only more pose images per character.

## 3. Captions

- **One word at a time**, perfectly synced to the voice. No phrases, no colour highlighting, no emojis.
- **Font:** a rounded, heavy sans-serif (looks like Nunito Black/ExtraBold or similar), in lowercase except names and sentence starts. Punctuation is kept ("nothing.", "Huang,").
- **Colour:** pure white with a soft dark drop shadow or glow, not a hard stroke.
- **Size:** about 60 px letter height on a 1920 px tall frame, so a word is roughly 25–30 % of the frame width. Readable, but it never covers the faces.
- **Position:** centred horizontally, **just below the middle (about 52 % down)**, in the same place on every shot.
- The captions use British spellings ("colour", "favourite").

## 4. Voice and audio

- **Speed: about 207 words per minute.** It's very consistent (203–212) and quick, with almost no pauses between sentences.
- **Tone:** dry, deadpan storyteller, like a friend telling you something unbelievable over a drink. Jokes are understated asides ("which is a weird thing to not be sure about", "and to be fair, one of those things was true"). The vocabulary is British ("reckoned", "out the back", "favourite"), so the narrator is likely British *(verify by ear)*.
- **Script tricks:**
  - plain words
  - "So …", "But …", "See, …" as connectors
  - real quotes from historical people woven in ("quote, lost a device")
  - direct address only at the very end ("all the way to you")
- **Music:** YouTube's captions flag `[music]` throughout the middle and end of every video. Music sits under the voice for the whole story and seems to rise around the escalation and twist *(verify by ear)*.
- **Sound effects:** likely small hits on whip-pans and impacts *(verify by ear)*.
- **Loudness:** −14 LUFS integrated on every video.

## 5. Titles and topics: what wins and what flops

Views across all 62 Shorts:

| Tier | Examples |
|---|---|
| **Huge (2M–8.4M)** | Julius and the Pirates (8.4M), The Spy Who Made Up His Spies (8.0M), Mike the Headless Chicken (4.9M), Operation Mincemeat (3.0M), They Taught a Horse Math (2.7M), The Last Soviet Citizen (2.6M), The Man Who Sold The Eiffel Tower (2.5M), The Man Who Bought the Roman Empire (2.4M), The King's Ship Sucks (2.4M), They Brought Slugs Into War (2.4M), The Last Soldier (2.3M), The Soviet Space Lie (2.2M) |
| **Solid (0.5M–1.8M)** | The Chimp Who Fooled the Art Critics, Henry's Favourite Rock, The Ghost Army, Jack the Signalman Baboon, The Pastry War, Who Pooped in Space?, The Emperor Who Hunted a Giant Fish |
| **Flops (under 100K, not counting the newest days)** | The Dog They Sent to Space (51K after 9 days), Friendly Fire (79K), Flying High (90K), How a Monkey Bite Lost a War (75K), The Time an Entire Lake Got Flushed Like a Toilet (71K), How a Fat Joke Killed William the Conqueror (18K), and all 14 of the oldest uploads (8K–15K) |

**What the hits have in common:**
1. **A trickster or a scheme.** Someone fools powerful people (the spy who invented spies, selling the Eiffel Tower, Mincemeat, the Ghost Army, the chimp fooling critics, the Soviet space lie, Caesar mocking his pirates). Most of the biggest hits are about deception.
2. **An animal doing a human thing** (horse doing maths, chimp painter, baboon signalman, headless chicken, slugs in war).
3. **One person and one ridiculous premise you can picture from the title alone.** "The Man Who Bought the Roman Empire" needs no explanation.
4. **The tone is funny and amazed, not grim.** Even violent stories are told as absurd.

**What the flops have in common:**
1. **Sad or grim at heart**: the dog left to die in orbit, a nuke falling on a family, beheadings. Viewers seem to avoid stories that are mostly tragic.
2. **Vague or punny titles** that don't promise a picture ("Flying High", "Friendly Fire", "A Little Late…").
3. **"How X caused Y" titles** that explain instead of tease ("How a Fat Joke Killed…", "How a Monkey Bite Lost a War").
4. **The early-channel style.** The first 14 uploads (lowercase, loose titles like "How to turn a cat into a spy") all stayed under 15K. The format got much better later.

**Title formulas that work:**
- **"The [Person/Animal] Who [Impossible Thing]"**
- **"They [Did Absurd Thing]"**
- **"The [Adjective] [Noun] War/Lie/Army"**

Titles are short (3–7 words), use Title Case, and never give away the twist.

## 6. Ten rules for a video in this style

1. **True, verifiable story, built around a trick, a scheme or an animal acting human.** Avoid stories that are mostly tragic. Check every claim against two sources and put the real names and date in the description.
2. **Title:** 3–7 words, Title Case, one picture you can see, twist hidden. Use the "The ___ Who ___" or "They ___" formulas.
3. **First sentence = the most absurd moment, in the middle of the action, with no name** ("The ___ was ___ when ___"). About 10 words, said within the first 3 seconds.
4. **Rewind with a "See," turn by about 20 %**, then reveal the real name and date.
5. **Escalate in short "But… / So…" steps**, each one a single image, with concrete numbers.
6. **Twist at 70–85 %, end on one dry ironic line that echoes the hook**, then cut. No moral, no subscribe ask. Sometimes cut mid-sentence to get comments and rewatches.
7. **Script of 250–550 words read at about 205 WPM, deadpan.** Target 80–160 s.
8. **A new shot every 2–3 s, all moving** (image-to-video or animated camera). The picture always shows the word being said. Keep each character recognisable with one signature prop or costume item, and use a map with a pin for every journey.
9. **One-word captions**: heavy rounded white font with a soft shadow, centred just below the middle, synced to the voice.
10. **Music under the whole story, rising at the twist, with small hits on transitions. Master to −14 LUFS.** Post daily if possible.

**Make it yours:** copying a format gets you started, not noticed. Pick a signature that is *yours*, not cartoon eyes on photoreal people. Options:
- your own mascot narrating or reacting in the corner
- a different face treatment
- a distinct art style (painted, clay or toy-like)
