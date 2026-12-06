# voggle-style-reels

A Claude Code skill that makes "voggle" story Shorts: 9:16, ~2.5 min true-story explainers told by your own voice-over over layered photoreal
cut-out scenes, with cartoon googly eyes and our own mouths drawn on every face, one big word at a time as captions, blur-behind pairs,
body motion, typed-on props and a moving clock. Free and local (Python/OpenCV renderer, whisper.cpp, ffmpeg).

## Made with this skill

Click a GIF to watch the full reel (720p, with sound).

| The Students Who Fooled the Navy | The Man Who Sold the Eiffel Tower | The Spy Who Made Up His Spies |
|:---:|:---:|:---:|
| [<img src="examples/videos/students_who_fooled_the_navy.gif" width="240">](examples/videos/students_who_fooled_the_navy.mp4) | [<img src="examples/videos/man_who_sold_the_eiffel_tower.gif" width="240">](examples/videos/man_who_sold_the_eiffel_tower.mp4) | [<img src="examples/videos/spy_who_made_up_his_spies.gif" width="240">](examples/videos/spy_who_made_up_his_spies.mp4) |
| 2:44 · the 1910 Dreadnought hoax | 0:59 · Victor Lustig's Eiffel Tower sale | 1:37 · Garbo, the double agent |

## Start here: a prompt to paste

1. Put this folder at `~/.claude/skills/voggle-style-reels/` (Claude Code). Edit the `PY` path in `setup.sh` and `SKILL.md` for your machine, then run `./setup.sh` once.
2. Open Claude Code in an empty folder and paste this (change the topic, keep the rest):

```text
/voggle-style-reels

Language: English
Topic: <one line, e.g. "the 1910 Dreadnought hoax">  (or: propose 3 true stories with sources)
Script: write it from verified original facts, in paragraphs, with 3 title ideas
Voice: I will record my own voice-over after you show me the script
Length: depends on my voice-over
Images: Gemini route. First show me the production plan (beats, cast, every action pose like kicking or slapping,
        places, props with text, motion, who talks). Write image prompts ONLY after I say "go ahead".
Look: cinematic photoreal, you suggest the era and colour grade
Eyes: big googly eyes
```

What happens next: Claude shows the script, then the production plan, and waits for your "go ahead". Only then does it give the image
prompts in chat (9:16, no mouths, one image per named person and per action). You make the images in the Gemini app, save them with the
file names it gives you, and send the folder path. After that it cuts out the people, checks faces and sizes, shows test frames, and renders
only after you approve.

Short version, once you know the flow: `/voggle-style-reels  topic: <topic>, English, plan first`.

## What is inside

- `SKILL.md`: the instructions Claude follows (start questions, plan-first workflow, image prompt rules, visual rules, motion rules).
- `references/`: measured style bible, default image style, production plan template, the other style study.
- `pipeline/`: cut-outs, face detection, renderer with `--check` gate, whisper word timing, Gemini prompt/import helpers.
- `setup.sh`: one-time setup (face model + pip packages). Edit the `PY` path in it and in SKILL.md for your machine.

Pipeline code derives from voggleskillv2 (MIT, hachinalabs): see `LICENSE-voggleskillv2-MIT`. Format only: never reuse another channel's
characters, art or branding.
