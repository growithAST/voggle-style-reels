"""Word timings for the user's own voice-over -> <proj>/words.json ([{"w","s","e"}], the format render2.py reads).
Usage: python whisper_words.py <project_dir> <voice.(wav|mp3|m4a|mp4)> [lang=en]   (whisper.cpp, local, free)
Also copies/convert the voice to <project_dir>/voice.wav (mono 24 kHz isn't needed; 48 kHz stereo kept for the mix)."""
import json, os, subprocess, sys, tempfile
proj, src = sys.argv[1], sys.argv[2]
LANG = sys.argv[3] if len(sys.argv) > 3 else "en"   # whisper language code: en, hi, ...
MODEL = os.path.expanduser("~/.whisper-models/ggml-large-v3-turbo-q5_0.bin")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "48000", "-ac", "2", os.path.join(proj, "voice.wav")], check=True)
with tempfile.TemporaryDirectory() as t:
    w16 = os.path.join(t, "v.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", w16], check=True)
    subprocess.run(["whisper-cli", "-m", MODEL, "-f", w16, "-l", LANG, "-ml", "1", "-sow", "-oj", "-of", os.path.join(t, "o")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    data = json.load(open(os.path.join(t, "o.json"), encoding="utf-8"))["transcription"]
words = []
for x in data:
    tx = x["text"].strip()
    if not tx or tx.startswith("["):
        continue
    s, e = x["offsets"]["from"] / 1000, x["offsets"]["to"] / 1000
    if all(not c.isalnum() for c in tx) and words:      # punctuation glues to the previous word
        words[-1]["w"] += tx; continue
    words.append({"w": tx, "s": round(s, 3), "e": round(e, 3)})
json.dump(words, open(os.path.join(proj, "words.json"), "w", encoding="utf-8"), indent=0)
dur = words[-1]["e"] - words[0]["s"]
print(f"{len(words)} words, {len(words) / (dur / 60):.0f} wpm (target 195-205)")
