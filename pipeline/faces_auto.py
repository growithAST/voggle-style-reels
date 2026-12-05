"""Find every visible face (eyes + mouth) on cut-outs in <v2>/chars with OpenCV YuNet -> chars/faces.json.
Usage: python faces_auto.py <v2_dir> [ids...]     (no ids = redo all)
Per cut-out: {"le","re","mouth"} for the main (largest) face, plus "more": [ {...}, ... ] for other faces.
Skips faces that are tiny (< 35 % of the largest) — background crowds/blur — as Voggle does.
Each eye centre is snapped to the darkest spot (iris) near the detector's guess.
Writes chars/faces_check.jpg (every face crop with the final points) for a visual check.
"""
import json, os, sys, glob
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

v2 = sys.argv[1]; only = set(sys.argv[2:])
fj = os.path.join(v2, "chars", "faces.json")
faces = json.load(open(fj)) if (os.path.exists(fj) and only) else {}
det = cv2.FaceDetectorYN.create(config.FACE_MODEL(),"", (320, 320), 0.55, 0.3, 50)


def snap(gray, p, D):
    """move an eye point onto the iris: darkest blurred spot within 0.22*D, biased to the guess"""
    r = max(3, int(0.22 * D)); x, y = int(p[0]), int(p[1])
    x0, y0 = max(0, x - r), max(0, y - r)
    win = gray[y0:y + r + 1, x0:x + r + 1].astype(np.float32)
    if win.size < 9: return p
    win = cv2.GaussianBlur(win, (0, 0), max(1, r / 5))
    yy, xx = np.mgrid[0:win.shape[0], 0:win.shape[1]]
    win += 40 * (((xx + x0 - x) ** 2 + (yy + y0 - y) ** 2) / (r * r))   # prefer close to the guess
    my, mx = np.unravel_index(np.argmin(win), win.shape)
    return [x0 + mx, y0 + my]


tiles = []
for p in sorted(glob.glob(os.path.join(v2, "chars", "*.png"))):
    cid = os.path.splitext(os.path.basename(p))[0]
    if only and cid not in only: continue
    if cid.startswith("P-") and cid not in only: continue   # props have no faces unless named explicitly (a prop image that shows a person)
    rgba = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    a = rgba[:, :, 3:4].astype(np.float32) / 255
    img = (rgba[:, :, :3] * a + 128 * (1 - a)).astype(np.uint8)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    pad = 80
    big = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(128, 128, 128))
    s = max(1.0, 1000 / big.shape[0]); big = cv2.resize(big, None, fx=s, fy=s)
    det.setInputSize((big.shape[1], big.shape[0]))
    _, res = det.detect(big)
    if res is None or len(res) == 0:
        print(f"{cid}: no face"); faces.pop(cid, None); continue
    res = sorted(res, key=lambda r: -r[2] * r[3])
    biggest = res[0][2]
    found = []
    for r in res:
        if r[2] < 0.35 * biggest: continue
        pts = (r[4:14].reshape(5, 2) / s) - pad
        e = sorted([pts[0], pts[1]], key=lambda q: q[0]); m = (pts[3] + pts[4]) / 2
        D = max(np.linalg.norm(e[1] - e[0]), 0.8 * np.linalg.norm((e[0] + e[1]) / 2 - m))
        le, re = snap(gray, e[0], D), snap(gray, e[1], D)
        found.append({"le": [int(le[0]), int(le[1])], "re": [int(re[0]), int(re[1])], "mouth": [int(m[0]), int(m[1])]})
    main = dict(found[0]); main["more"] = found[1:]
    faces[cid] = main
    print(f"{cid}: {len(found)} face(s)")
    for fc in found:
        c = img.copy()
        for q in (fc["le"], fc["re"], fc["mouth"]): cv2.circle(c, tuple(q), 4, (0, 0, 255), -1)
        cx, cy = (fc["le"][0] + fc["re"][0]) // 2, (fc["le"][1] + fc["re"][1]) // 2
        D = max(20, abs(fc["re"][0] - fc["le"][0]), abs(fc["mouth"][1] - cy))
        h = int(D * 2.2); x0, y0 = max(0, cx - h), max(0, cy - h)
        crop = c[y0:cy + h, x0:cx + h]
        crop = cv2.resize(crop, (220, 220)) if crop.size else np.zeros((220, 220, 3), np.uint8)
        cv2.putText(crop, cid, (3, 14), 0, 0.42, (0, 255, 255), 1); tiles.append(crop)
json.dump(faces, open(fj, "w"), indent=1)
if tiles:
    rows = [np.hstack(tiles[i:i + 9] + [np.zeros((220, 220, 3), np.uint8)] * (9 - len(tiles[i:i + 9]))) for i in range(0, len(tiles), 9)]
    cv2.imwrite(os.path.join(v2, "chars", "faces_check.jpg"), np.vstack(rows))
