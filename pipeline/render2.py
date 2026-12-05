"""v2 renderer: layered 2D cut-out puppetry, Voggle-format.
Usage: python render2.py <v2_dir> [--preview t1,t2,...] [--fps 30] [--only 1-12]
Needs: shots2.json, bg/*.png, chars/*.png (+ chars/faces.json), words.json, voice.wav [, audio.wav]

shots2.json: {"shots": [ {
   "id": 1, "cue": "The admiral lined", "bg": "B01",
   "zoom": [1.0, 1.08], "pan": [[0,0],[0.02,0]], "blur": 1.2, "whip": false, "punch": false, "cap_y": 0.52,
   "chars": [ {"pose": "ADM-A", "swap": [["word cue", "ADM-B"]], "expr": "neutral|shock|smug|panic|deadpan|sad|angry|joy|puzzled|proud", "expr_swap": [["word cue", "angry"]], "mouth_on": true, "motion": [["jump",0.3],["shake",0.9],["lunge",0.2,1],["recoil",0.6,-1],["hop",0.2],["sway",0],["nod",0.3],["stomp",0.2],["wobble",0.4],["slap_hit",0.5,-1],["fall",1.0]] (body moves: type, start seconds, optional direction +1/-1),
   "blur": 6 (sigma) + "blur_ramp": 0.3 (sharp first, then blurs over 0.3 s while the next character pops on top), "label_full": "typed text\\nline 2", "label_dur": 2.0, "clock_dur": 3.0 (watch prop: hands sweep an hour), "x": 0.5, "face_y": 0.27, "height": 1.3,
               "enter": "pop|slide_l|slide_r|slide_up|drop|none", "delay": 0.0, "exit_x": null,
               "gaze": [0.4, -0.1], "talk": false, "eyes": true, "bob": 6, "tilt": 0, "flip": false,
               "anchor": "top|center|bottom", "drift": [0, 0],
               "edge": "left|right|bottom (flat-cut side pinned outside the frame)", "fill": false,
               "label": "typed text on a prop", "eye_size": 1.0} ] } ] }
"""
import json, math, os, re, subprocess, sys
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import layers as L

v2 = sys.argv[1]; args = sys.argv[2:]
FPS = int(args[args.index("--fps") + 1]) if "--fps" in args else 30
preview = [float(x) for x in args[args.index("--preview") + 1].split(",")] if "--preview" in args else None
W, H = L.W, L.H

spec = json.load(open(os.path.join(v2, "shots2.json"), encoding="utf-8"))
shots = spec["shots"]
words = json.load(open(os.path.join(v2, "words.json"), encoding="utf-8"))
faces = json.load(open(os.path.join(v2, "chars", "faces.json")))


def norm(s): return re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
wn = [norm(w["w"]) for w in words]


def find(cue, start=0):
    c = [norm(x) for x in cue.split()]
    for j in range(start, len(wn) - len(c) + 1):
        if wn[j:j + len(c)] == c:
            return j
    raise SystemExit(f"cue not found: {cue!r} after word {start}")


pos = 0
for i, s in enumerate(shots):
    j = find(s["cue"], pos)
    s["t0"] = 0.0 if i == 0 else max(0.0, words[j]["s"] - 0.04)
    s["w0"] = j; pos = j + 1
END = words[-1]["e"] + 1.3
for i, s in enumerate(shots):
    s["t1"] = shots[i + 1]["t0"] if i + 1 < len(shots) else END
    for c in s.get("chars", []):
        c["_swaps"] = [(words[find(w, s["w0"])]["s"], p) for w, p in c.get("swap", [])]
        c["_eswaps"] = [(words[find(w, s["w0"])]["s"], e) for w, e in c.get("expr_swap", [])]
NF = int(END * FPS)

# voice envelope for talking mouths
v, sr = sf.read(os.path.join(v2, "voice.wav"))
if v.ndim > 1: v = v.mean(1)
hop = sr // FPS
env = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(v) else 0 for i in range(NF + 2)])
env = np.clip(np.convolve(env / (np.percentile(env[env > 0], 95) + 1e-9), [0.25, 0.5, 0.25], "same"), 0, 1)

vig = L.vignette()


def spring(t, k=9.0, w=13.0):
    """0 -> 1 with a small overshoot (pop / bounce)."""
    if t <= 0: return 0.0
    return 1 - math.exp(-k * t) * math.cos(w * t)


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def frame_at(fi):
    t = fi / FPS
    i = next(k for k, s in enumerate(shots) if s["t0"] <= t < s["t1"] or k == len(shots) - 1)
    s = shots[i]; lt = t - s["t0"]; p = ease(lt / max(0.4, s["t1"] - s["t0"]))
    z0, z1 = s.get("zoom", [1.0, 1.04]); zoom = z0 + (z1 - z0) * p
    if s.get("punch") and lt < 0.3: zoom *= 1 + 0.16 * (1 - lt / 0.3) ** 2
    (px0, py0), (px1, py1) = s.get("pan", [[0, 0], [0, 0]])
    fr = L.plate(os.path.join(v2, "bg", s["bg"] + ".png"), zoom, (px0 + (px1 - px0) * p, py0 + (py1 - py0) * p), s.get("blur", 1.2))
    for k, c in enumerate(s.get("chars", [])):
        ct = lt - c.get("delay", 0.0)
        if ct < 0: continue
        pose = c["pose"]
        for wt, pz in c["_swaps"]:
            if t >= wt: pose = pz
        expr = c.get("expr", "neutral")
        for wt, ez in c["_eswaps"]:
            if t >= wt: expr = ez
        e = spring(ct); en = c.get("enter", "pop")
        x, fy, hgt = c.get("x", 0.5), c.get("face_y", 0.28), c.get("height", 1.2) * (zoom ** 0.5)
        dx = dy = 0.0
        if en == "pop": dy = (1 - e) * 0.35 * H; hgt *= 0.9 + 0.1 * e
        elif en == "slide_l": dx = -(1 - e) * 0.9 * W
        elif en == "slide_r": dx = (1 - e) * 0.9 * W
        elif en == "slide_up": dy = (1 - e) * 0.8 * H
        elif en == "drop": dy = -(1 - e) * 0.8 * H
        dr = c.get("drift", [0, 0]); dx += dr[0] * W * p; dy += dr[1] * H * p
        # body motion presets (engagement: people must MOVE, not just stand): c["motion"] = [[type, start_s, (dir)], ...]
        for mo in c.get("motion", []):
            mt, m0 = mo[0], float(mo[1]); mu = ct - m0; sg = float(mo[2]) if len(mo) > 2 else 1.0
            if mu < 0: continue
            if mt == "jump" and mu < 0.55: dy -= 0.07 * H * math.sin(math.pi * mu / 0.55)
            elif mt == "shake" and mu < 0.9: dx += sg * 16 * math.sin(48 * mu) * math.exp(-mu * 3.2)
            elif mt == "lunge" and mu < 0.6: dx += sg * 0.10 * W * math.sin(math.pi * mu / 0.6) ** 1.5
            elif mt == "recoil" and mu < 0.8: dx -= sg * 0.12 * W * math.exp(-mu * 4.0) * (1 - math.exp(-mu * 30))
            elif mt == "hop" and mu < 1.2: dy -= 0.035 * H * abs(math.sin(math.pi * mu / 0.3)) * math.exp(-mu * 1.5)
            elif mt == "sway" : dx += sg * 0.025 * W * math.sin(2 * math.pi * 0.9 * mu)
            elif mt == "nod" and mu < 0.8: dy += 0.02 * H * math.sin(2 * math.pi * 2.2 * mu) * math.exp(-mu * 2.5)
            elif mt == "stomp" and mu < 0.5: dy += 0.025 * H * math.sin(math.pi * mu / 0.5)
        ph = k * 1.7 + s["id"]
        bob = c.get("bob", 5)
        dy += bob * math.sin(2 * math.pi * 1.4 * t + ph)
        tilt = c.get("tilt", 0.0) + 1.3 * math.sin(2 * math.pi * 0.8 * t + ph)
        for mo in c.get("motion", []):
            mt, m0 = mo[0], float(mo[1]); mu = ct - m0; sg = float(mo[2]) if len(mo) > 2 else 1.0
            if mu < 0: continue
            if mt == "wobble": tilt += sg * 7 * math.sin(2 * math.pi * 2.0 * mu) * math.exp(-mu * 1.2)
            elif mt == "fall" : tilt += sg * 80 * min(1.0, mu / 0.45) ** 2     # topples over (use at the end of a shot)
            elif mt == "slap_hit" and mu < 0.7: tilt += sg * 16 * math.exp(-mu * 5) * math.sin(2 * math.pi * 3 * mu)
            elif mt == "lunge" and mu < 0.6: tilt += sg * 6 * math.sin(math.pi * mu / 0.6)
        blink = ((t + ph) % 2.9) < 0.09
        gaze = c.get("gaze", [0, 0])
        if ((t * 0.7 + ph) % 3.0) > 2.0: gaze = [-gaze[0] * 0.6, gaze[1]]
        lab = None
        if c.get("label_full"):
            n = len(c["label_full"]); k0 = (ct - c.get("label_delay", 0.3)) / max(0.3, c.get("label_dur", 2.0))
            lab = c["label_full"][:int(n * min(1.0, max(0.0, k0)))]
        clk = min(1.0, ct / max(0.3, c["clock_dur"])) if c.get("clock_dur") else None
        bl = float(c.get("blur", 0) or 0)
        if c.get("blur_ramp"): bl *= ease(ct / c["blur_ramp"])   # sharp first, then blurs as the next character comes on top
        cc = dict(c, id=pose, expr=expr, _t=t, label=lab, clock=clk, blur=bl, x=x, face_y=fy, height=hgt, tilt=tilt, bob=(dx, dy), blink=blink, gaze=gaze,
                  mouth=float(env[min(fi, len(env) - 1)]) if c.get("talk") else 0.0)
        L.place_char(fr, v2, faces, cc)
    # whip-pan around cuts into shots flagged whip
    WHF = 4 / FPS
    for j in (i, i + 1):
        if j < len(shots) and shots[j].get("whip") and abs(t - shots[j]["t0"]) < WHF:
            kk = 1 - abs(t - shots[j]["t0"]) / WHF
            fr = cv2.blur(np.roll(fr, int((1 if t < shots[j]["t0"] else -1) * -kk * W * 0.18), axis=1), (int(9 + kk * 70), 1))
    fr = (fr.astype(np.float32) * vig).clip(0, 255).astype(np.uint8)
    for wi, w in enumerate(words):
        nxt = words[wi + 1]["s"] if wi + 1 < len(words) else w["e"] + 0.5
        if w["s"] - 0.02 <= t < min(nxt, w["e"] + 0.6):
            L.caption(fr, w["w"], s.get("cap_y", 0.52)); break
    return fr


CHECK = "--check" in args
if CHECK:
    # gate (his rules): no small face, none under the caption, none too low, no character cut off at the sides or the head cut off at the top
    bad = []
    for s in shots:
        for tt in (s["t0"] + 0.25, (s["t0"] + s["t1"]) / 2, s["t1"] - 0.15):
            if not (s["t0"] <= tt < s["t1"]): continue
            L.EYE_LOG.clear(); L.BOXLOG = []; frame_at(int(round(tt * FPS)))
            for cid, k, le, re, D, blur, multi in L.EYE_LOG:
                cy = (le[1] + re[1]) / 2 / H; cx = (le[0] + re[0]) / 2 / W
                dist = ((le[0] - re[0]) ** 2 + (le[1] - re[1]) ** 2) ** 0.5
                if blur or not (-0.05 < cx < 1.05) or not (-0.05 < cy < 1.05): continue
                if 0.455 <= cy <= 0.585 and 0.12 <= cx <= 0.88: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}#{k}: face under the caption (y={cy:.2f})")
                if k == 0 and dist < (52 if multi else 62): bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: face too small (eye distance {dist:.0f}px)")
                if cy > 0.40 and k == 0: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: main face too low (y={cy:.2f})")
            for cid, x0, x1, y0, y1, hasface, blur, moving in L.BOXLOG:
                if moving and tt < s["t0"] + 0.9: continue   # still sliding in
                if x0 < -0.03 * W or x1 > 1.03 * W: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: cut off at the side (x {x0}..{x1})")
                if hasface and y0 < -0.02 * H: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: head cut off at the top")
    L.BOXLOG = None
    bad = sorted(set(bad))
    print("CHECK:", "OK" if not bad else f"{len(bad)} problems")
    for b in bad[:60]: print(" ", b)
    sys.exit(1 if bad else 0)

if preview:
    TW = int(args[args.index("--tile") + 1]) if "--tile" in args else 270
    TH, PER = TW * 16 // 9, max(1, 2160 // TW)
    tiles = []
    for t in preview:
        im = cv2.resize(frame_at(int(round(t * FPS))), (TW, TH))
        cv2.putText(im, f"{int(t // 60)}:{t % 60:05.2f}", (6, 24), 0, 0.7, (0, 255, 255), 2)
        tiles.append(im)
    rows = [np.hstack(tiles[r:r + PER] + [np.zeros((TH, TW, 3), np.uint8)] * (PER - len(tiles[r:r + PER]))) for r in range(0, len(tiles), PER)]
    cv2.imwrite(os.path.join(v2, "preview.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("shot starts:", " ".join(f'{s["id"]}:{s["t0"]:.1f}' for s in shots)); sys.exit()

json.dump([{"id": s["id"], "t0": s["t0"], "t1": s["t1"], "whip": bool(s.get("whip"))} for s in shots], open(os.path.join(v2, "cuts.json"), "w"))
silent = os.path.join(v2, "video_silent.mp4")
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(frame_at(fi).tobytes())
    if fi % 300 == 0: print(f"frame {fi}/{NF}", flush=True)
ff.stdin.close(); ff.wait()
print("video_silent.mp4 written")
