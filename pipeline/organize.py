"""Move generated images into v2/bg (names starting with B) or cut them out into v2/chars.
Usage: python organize.py <v2_dir> <gen_dir>
Also writes <gen_dir>/sheet.jpg: every result on magenta, labelled, for a visual check.
"""
import json, os, subprocess, sys, shutil
import numpy as np, cv2

v2, gen = sys.argv[1], sys.argv[2]
cfg = json.load(open(os.path.join(gen, "shots.json"), encoding="utf-8"))
here = os.path.dirname(__file__)
os.makedirs(os.path.join(v2, "bg"), exist_ok=True); os.makedirs(os.path.join(v2, "chars"), exist_ok=True)
pairs, tiles = [], []
for s in cfg["shots"]:
    src = os.path.join(gen, "images", f'{s["id"]:02d}.png')
    if not os.path.exists(src): print("missing", s["name"]); continue
    if s["name"].startswith("B"):
        shutil.copy(src, os.path.join(v2, "bg", s["name"] + ".png"))
    else:
        pairs += [src, os.path.join(v2, "chars", s["name"] + ".png")]
if pairs:
    subprocess.run([sys.executable, os.path.join(here, "cutout.py")] + pairs, check=True, stdout=subprocess.DEVNULL)
for s in cfg["shots"]:
    n = s["name"]
    p = os.path.join(v2, "bg" if n.startswith("B") else "chars", n + ".png")
    if not os.path.exists(p): continue
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 4:
        a = im[:, :, 3:4] / 255.0
        im = (im[:, :, :3] * a + np.array([255, 0, 255]) * (1 - a)).astype(np.uint8)
    sc = 360 / im.shape[0]
    t = cv2.resize(im, (max(1, int(im.shape[1] * sc)), 360))
    t = cv2.copyMakeBorder(t, 0, 0, 0, max(0, 230 - t.shape[1]), cv2.BORDER_CONSTANT)[:, :230]
    cv2.putText(t, n, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
    tiles.append(t)
rows = [np.hstack(tiles[i:i + 9] + [np.zeros((360, 230, 3), np.uint8)] * (9 - len(tiles[i:i + 9]))) for i in range(0, len(tiles), 9)]
cv2.imwrite(os.path.join(gen, "sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
print("done:", len(tiles))
