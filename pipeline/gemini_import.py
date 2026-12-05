"""Bring Gemini images into the local pipeline: <src>/<name>.png -> <gen_dir>/images/NN.png (NN = id in shots.json),
so organize.py, cutout.py and faces_auto.py work exactly as with gen_images.py.
Usage: python gemini_import.py <gen_dir> <src_dir>

- Backgrounds (B*) are cover-cropped to 768x1344 (9:16).
- Characters/props are fitted inside 768x1344 and padded with their own backdrop colour,
  so a square Gemini image never loses feet or hands.
- Accepts .png/.jpg/.jpeg/.webp; matching is by file name, case-insensitive.
"""
import json, os, sys
import numpy as np
from PIL import Image

gen, src = sys.argv[1], sys.argv[2]
cfg = json.load(open(os.path.join(gen, "shots.json"), encoding="utf-8"))
out = os.path.join(gen, "images"); os.makedirs(out, exist_ok=True)
W, H = 768, 1344
files = {os.path.splitext(f)[0].lower(): os.path.join(src, f) for f in os.listdir(src)
         if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))}
done, missing = 0, []
for s in cfg["shots"]:
    f = files.get(s["name"].lower())
    if not f:
        missing.append(s["name"]); continue
    im = Image.open(f).convert("RGB")
    if s["name"].startswith("B"):
        k = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x0, y0, x0 + W, y0 + H))
    else:
        a = np.asarray(im)
        border = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
        fill = tuple(int(v) for v in np.median(border, 0))
        k = min(W / im.width, H / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        canvas = Image.new("RGB", (W, H), fill)
        canvas.paste(im, ((W - im.width) // 2, H - im.height))   # stand on the bottom edge
        im = canvas
    im.save(os.path.join(out, f'{s["id"]:02d}.png'))
    done += 1
print(f"imported {done}" + (f"; missing: {', '.join(missing)}" if missing else ""))
