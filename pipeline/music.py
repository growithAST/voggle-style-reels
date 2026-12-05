"""Original synth score + voice mix, mastered to -14 LUFS. Run after render.py wrote cuts.json.
Usage: python music.py <project_dir>
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from audio_lib import Mix, chord, note

proj = sys.argv[1]
os.chdir(proj)
cuts = json.load(open("cuts.json"))
DUR = cuts[-1]["t1"]
BPM = 104
bar = 4 * 60 / BPM
t = {c["id"]: c["t0"] for c in cuts}

m = Mix(duration=DUR, bpm=BPM, seed=7)
prog = ["Dm", "Bb", "F", "A"]
# light sneaky pizzicato arp all the way, pad underneath
b = 0.0; k = 0
while b < DUR:
    ch = prog[k % 4]
    end = min(DUR, b + bar)
    m.pad(chord(ch, 3), b, end, 0.022)
    m.arp(b, end, chord(ch, 4, bass=False), step=60 / BPM / 2, amp=0.05, voice="pluck", order="updown")
    b += bar; k += 1
# soft beat once the "See," rewind starts, out for the twist, back for the ending
# (works for partial cuts too: missing shot ids are skipped / fall back to the end)
if 8 in t:
    m.beat(t[8], t.get(30, DUR - 0.5), 73.42, kick=0.12, bass=0.06, hat=0.012, snare=0.03, sixteenths=False, pattern="four")
if 32 in t:
    m.beat(t[32], DUR - 1.0, 73.42, kick=0.14, bass=0.07, hat=0.014, snare=0.035, sixteenths=False, pattern="four")
# hits
for c in cuts:
    if c["whip"]: m.whoosh(c["t0"], dur=0.5, amp=0.08)
if 31 in t: m.riser(t[31], dur=1.2, amp=0.08); m.boom(t[31], 0.22)
if 34 in t: m.boom(t[34], 0.25); m.chord_hit(t[34], chord("D", 4), voice="piano", amp=0.08, dur=2.0)
if 7 in t: m.boom(t[7], 0.15)
m.render("music.wav", rms=0.075)

subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "music.wav", "-i", "voice.wav", "-filter_complex",
    f"[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={DUR},volume=1.6,asplit[v1][v2];"
    "[0:a][v1]sidechaincompress=threshold=0.03:ratio=8:attack=10:release=300:makeup=1[m];"
    "[m][v2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[o]",
    "-map", "[o]", "-ar", "48000", "-c:a", "pcm_s16le", "audio.wav"], check=True)
print("audio.wav ready")
