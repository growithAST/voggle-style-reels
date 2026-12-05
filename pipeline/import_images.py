"""Copy user-supplied images into <project>/images/NN.png, cover-cropped to 1152x2048 (9:16).
Usage: python import_images.py <project_dir> <src_dir> id=filename id=filename ...
Then writes grid.jpg: face shots at half size with a 100px coordinate grid, for hand-placing faces.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

proj, src = sys.argv[1], sys.argv[2]
out = os.path.join(proj, "images"); os.makedirs(out, exist_ok=True)
W, H = 1152, 2048
for pair in sys.argv[3:]:
    sid, fn = pair.split("=")
    im = Image.open(os.path.join(src, fn)).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im.crop((x0, y0, x0 + W, y0 + H)).save(os.path.join(out, f"{int(sid):02d}.png"))
    print(sid, fn, "->", f"{int(sid):02d}.png")

cfg = json.load(open(os.path.join(proj, "shots.json"), encoding="utf-8"))
ids = [s["id"] for s in cfg["shots"] if s.get("face") and os.path.exists(os.path.join(out, f'{s["id"]:02d}.png'))]
f = ImageFont.truetype(config.UI_FONT, 22)
tiles = []
for sid in ids:
    im = Image.open(os.path.join(out, f"{sid:02d}.png"))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 100):
        d.line([(x, 0), (x, H)], fill=(255, 0, 0) if x % 500 == 0 else (255, 255, 0), width=2)
        d.text((x + 3, 3), str(x), font=f, fill=(255, 0, 0))
    for y in range(0, H, 100):
        d.line([(0, y), (W, y)], fill=(255, 0, 0) if y % 500 == 0 else (255, 255, 0), width=2)
        d.text((3, y + 3), str(y), font=f, fill=(255, 0, 0))
    d.text((W // 2, 40), f"SHOT {sid}", font=ImageFont.truetype(config.UI_FONT_BOLD, 60), fill=(0, 255, 255), anchor="mm")
    tiles.append(im.resize((W // 2, H // 2)))
sheet = Image.new("RGB", (W // 2 * len(tiles), H // 2))
for i, t in enumerate(tiles): sheet.paste(t, (i * W // 2, 0))
sheet.save(os.path.join(proj, "grid.jpg"), quality=85)
print("grid.jpg:", ids)
