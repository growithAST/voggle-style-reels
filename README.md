# voggle-style-reels

A Claude Code skill that makes "voggle" story Shorts: 9:16, ~2.5 min true-story explainers told by your own voice-over over layered photoreal
cut-out scenes, with cartoon googly eyes and our own mouths drawn on every face, one big word at a time as captions, blur-behind pairs,
body motion, typed-on props and a moving clock. Free and local (Python/OpenCV renderer, whisper.cpp, ffmpeg).

- `SKILL.md`: the instructions Claude follows (start questions, plan-first workflow, image prompt rules, visual rules, motion rules).
- `references/`: measured style bible, default image style, production plan template, the other style study.
- `pipeline/`: cut-outs, face detection, renderer with `--check` gate, whisper word timing, Gemini prompt/import helpers.
- `setup.sh`: one-time setup (face model + pip packages). Edit the `PY` path in it and in SKILL.md for your machine.

Pipeline code derives from voggleskillv2 (MIT, hachinalabs): see `LICENSE-voggleskillv2-MIT`. Format only: never reuse another channel's
characters, art or branding.
