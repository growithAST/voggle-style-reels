"""v2 renderer: layered 2D cut-out puppetry, Voggle-format.
Usage: python render2.py <v2_dir> [--preview t1,t2,...] [--fps 24] [--only 1-12]
Needs: shots2.json, bg/*.png, chars/*.png (+ chars/faces.json), words.json, voice.wav [, audio.wav]

shots2.json: {"shots": [ {
   "id": 1, "cue": "The admiral lined", "bg": "B01",
   "zoom": [1.0, 1.08], "pan": [[0,0],[0.02,0]], "blur": 1.2, "whip": false, "punch": false, "cap_y": 0.52, "hold": false (allow an empty plate > 1.5 s, the one deliberate reveal),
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
FPS = int(args[args.index("--fps") + 1]) if "--fps" in args else 24   # references are 24 fps
CLEAN = "--keyframes" in args   # clean stills for image-to-video: no googly eyes, no caption, no drawn mouths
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
        c["_swaps"] = [(words[find(w[0], s["w0"])]["s"] + (w[2] if len(w) > 2 else 0.0), w[1]) for w in c.get("swap", [])]   # [cue, pose, (+seconds)]
        c["_eswaps"] = [(words[find(w, s["w0"])]["s"], e) for w, e in c.get("expr_swap", [])]
    s["_bgsw"] = [(words[find(w, s["w0"])]["s"] - 0.04, b) for w, b in s.get("bg_swap", [])]   # hard picture change inside a shot (closed > open box)
    s["_jolts"] = [words[find(w if isinstance(w, str) else w[0], s["w0"])]["s"] + (0.0 if isinstance(w, str) else w[1]) for w in s.get("jolt", [])]                     # 2-frame camera jolt on a hit
NF = int(END * FPS)


def enter_off(en, e):
    if en == "slide_l": return -(1 - e) * 0.9 * W, 0.0
    if en == "slide_r": return (1 - e) * 0.9 * W, 0.0
    if en == "slide_up": return 0.0, (1 - e) * 0.8 * H
    if en == "drop": return 0.0, -(1 - e) * 0.8 * H
    return 0.0, 0.0


def move_off(c, ct):
    """slide-in (spring) + optional slide-out ("exit": [seconds in shot, "r"|"l"|"u"|"d"]) offsets in px"""
    en = c.get("enter", "pop"); sp = c.get("speed", 1.0)
    dx, dy = enter_off(en, spring(ct * sp)) if en != "pop" else (0.0, 0.0)
    ex = c.get("exit")
    if ex and ct > ex[0]:
        u = ease((ct - ex[0]) / 0.22); d = {"r": (1, 0), "l": (-1, 0), "u": (0, -1), "d": (0, 1)}[ex[1] if len(ex) > 1 else "r"]
        dx += d[0] * u * 1.0 * W; dy += d[1] * u * 1.0 * H
    return dx, dy


def draw_items(fr, s, k, ct):
    """drawings that ride on char k (cut-out coords 0..1): growing lines/arrows, pencil strokes, typed text. Sets s["_tip"]"""
    MM = L.LAST_M[0]
    if MM is None: return
    M, ww, hh = MM
    for it in s.get("draw", []):
        if it.get("on", 0) != k: continue
        u = (ct - it["t0"]) / max(0.05, it.get("dur", 1.0))
        if u <= 0: continue
        if "text" in it:     # typewriter: letters appear one by one
            n = int(len(it["text"]) * min(1.0, u)); txt = it["text"][:n]
            if not txt: continue
            p = M @ np.array([it["at"][0] * ww, it["at"][1] * hh, 1.0]); sc = math.hypot(M[0, 0], M[1, 0])
            from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
            fnt = _F.truetype(L.config.PROP_FONT, max(10, int(it.get("size", 0.09) * ww * sc)))
            pil = _I.fromarray(fr[:, :, ::-1]); dd = _D.Draw(pil)
            for li, ln in enumerate(txt.split("\n")):
                dd.text((p[0], p[1] + li * fnt.size * 1.25), ln, font=fnt, fill=tuple(it.get("ink", (32, 26, 22))), anchor="lm")
            fr[:] = np.asarray(pil)[:, :, ::-1]
            s["_tip"] = None; continue
        pts = np.array([M @ np.array([x * ww, y * hh, 1.0]) for x, y in it["pts"]])
        seg = np.hypot(*np.diff(pts, axis=0).T); tot = seg.sum(); want = tot * min(1.0, ease(u) if it.get("ease", True) else u)
        out = [pts[0]]; acc = 0.0
        for a, b, L_ in zip(pts[:-1], pts[1:], seg):
            if acc + L_ >= want: out.append(a + (b - a) * ((want - acc) / max(L_, 1e-6))); break
            out.append(b); acc += L_
        q = np.array(out, np.int32); col = tuple(int(v) for v in it.get("color", (30, 30, 205))); wd = int(it.get("w", 14))
        if len(q) > 1:
            if it.get("outline", False): cv2.polylines(fr, [q], False, (20, 15, 60), wd + 6, cv2.LINE_AA)
            cv2.polylines(fr, [q], False, col, wd, cv2.LINE_AA)
            if it.get("head") and len(q) > 1:
                tip = q[-1].astype(float); dv = tip - q[-2].astype(float); dv /= max(1e-6, np.linalg.norm(dv)); nv = np.array([-dv[1], dv[0]])
                hl = wd * 2.6
                tri = np.array([tip + dv * hl * 0.6, tip - dv * hl * 0.7 + nv * hl * 0.75, tip - dv * hl * 0.7 - nv * hl * 0.75], np.int32)
                cv2.fillPoly(fr, [tri], col, cv2.LINE_AA)
        s["_tip"] = (out[-1][0] / W, out[-1][1] / H) if u < 1.0 or it.get("keep_tip") else s.get("_tip")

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
    for jt in s["_jolts"]:
        if 0 <= t - jt < 2.5 / FPS: zoom *= 1.035
    bgn = s["bg"]
    for wt, b in s["_bgsw"]:
        if t >= wt: bgn = b
    s["_tip"] = None
    fr = L.plate(os.path.join(v2, "bg", bgn + ".png"), zoom, (px0 + (px1 - px0) * p, py0 + (py1 - py0) * p), s.get("blur", 1.2))
    if s.get("draw"):      # drawings on the plate itself (on: -1), e.g. a red arrow growing across a map
        L.LAST_M[0] = (np.array([[1.0, 0, 0], [0, 1.0, 0]]), W, H); draw_items(fr, s, -1, lt)
    for k, c in enumerate(s.get("chars", [])):
        ct = lt - c.get("delay", 0.0)
        if ct < 0: continue
        if c.get("show") and not (c["show"][0] <= lt < c["show"][1]): continue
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
        dx, dy = (dx, dy) if en == "pop" else (0.0, 0.0)
        ox, oy = move_off(c, ct); ox0, oy0 = move_off(c, ct - 1 / FPS); dx += ox; dy += oy
        if c.get("follow") and s.get("_tip"):
            x, fy = s["_tip"]; x += c.get("follow_off", [0, 0])[0]; fy += c.get("follow_off", [0, 0])[1]
        dr = c.get("drift", [0, 0]); dx += dr[0] * W * p; dy += dr[1] * H * p
        # "steps": the reference walk/climb (02 @5 s) = move ~5 frames, hold ~6 frames, then the MIRROR image (or the next pose) moves on
        stp = c.get("steps"); sflip = False; mbl = (0.0, 0.0)
        if stp:
            def _st(tt):
                mv, hd, n = stp.get("move", 0.2), stp.get("hold", 0.25), int(stp.get("n", 4))
                T = mv + hd; k = min(n - 1, int(max(0.0, tt) // T)); u = min(1.0, max(0.0, (tt - k * T) / mv))
                if tt >= n * T: k, u = n - 1, 1.0
                pr = (k + ease(u)) / n; x1, y1, h1 = stp["to"]
                return (x + (x1 - x) * pr, fy + (y1 - fy) * pr, c.get("height", 1.2) + (h1 - c.get("height", 1.2)) * pr,
                        stp.get("lift", 0.012) * H * math.sin(math.pi * u) if u < 1 else 0.0, k)
            sx, sy, sh, lift, kk = _st(ct); px_, py_, _, lift0, _ = _st(ct - 1 / FPS)
            mbl = ((sx - px_) * W, (sy - py_) * H - (lift - lift0))
            x, fy, hgt = sx, sy, sh * (zoom ** 0.5); dy -= lift
            if stp.get("poses"): pose = stp["poses"][kk % len(stp["poses"])]
            elif stp.get("mirror", True): sflip = kk % 2 == 1
        if c.get("mblur_on", True): mbl = (mbl[0] + ox - ox0, mbl[1] + oy - oy0)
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
        cc = dict(c, id=pose, flip=bool(c.get("flip")) ^ sflip, mblur=mbl, expr=expr, _t=t, _ct=ct, label=lab, clock=clk, blur=bl, x=x, face_y=fy, height=hgt, tilt=tilt, bob=(dx, dy), blink=blink, gaze=gaze,
                  mouth=float(env[min(fi, len(env) - 1)]) if c.get("talk") else 0.0)
        cc["_falling"] = any(mo[0] == "fall" and ct >= float(mo[1]) for mo in c.get("motion", []))   # a topple may leave the frame
        if CLEAN: cc["eyes"] = False
        L.place_char(fr, v2, faces, cc)
        if s.get("draw"): draw_items(fr, s, k, lt)
    # whip-pan around cuts into shots flagged whip
    WHF = 4 / FPS
    for j in (i, i + 1):
        if j < len(shots) and shots[j].get("whip") and abs(t - shots[j]["t0"]) < WHF:
            kk = 1 - abs(t - shots[j]["t0"]) / WHF
            fr = cv2.blur(np.roll(fr, int((1 if t < shots[j]["t0"] else -1) * -kk * W * 0.18), axis=1), (int(9 + kk * 70), 1))
    fr = (fr.astype(np.float32) * vig).clip(0, 255).astype(np.uint8)
    for wi, w in enumerate([] if CLEAN else words):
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
                if k == 0 and dist < (30 if multi else 40): bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: face too small (eye distance {dist:.0f}px)")
                if cy > 0.42 and k == 0: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: main face too low (y={cy:.2f})")
            for cid, x0, x1, y0, y1, hasface, blur, moving in L.BOXLOG:
                if moving and tt < s["t0"] + 0.9: continue   # still sliding in
                if x0 < -0.03 * W or x1 > 1.03 * W: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: cut off at the side (x {x0}..{x1})")
                if hasface and y0 < -0.02 * H: bad.append(f"shot {s['id']} @{tt:.1f}s {cid}: head cut off at the top")
    L.BOXLOG = None
    # pacing gate (measured on the references: median shot 2.0 s, 23-25 picture changes/min; our R20/R21 failed with
    # median 3.3-3.8 s and 10-14/min because one plate ran 3-5 shots in a row and empty plates were held)
    durs = [s["t1"] - s["t0"] for s in shots]
    for a in range(len(shots) - 2):
        if shots[a]["bg"] == shots[a + 1]["bg"] == shots[a + 2]["bg"]:
            bad.append(f"shots {shots[a]['id']}-{shots[a + 2]['id']}: same plate {shots[a]['bg']} 3 shots in a row (max 2; change plate or camera angle)")
    for s, d in zip(shots, durs):
        if not s.get("chars") and d > 1.5 and not s.get("hold") and not s.get("insert"):   # insert = a full-frame close-up (hand / prop)
            bad.append(f"shot {s['id']}: empty plate held {d:.1f}s (max 1.5 s unless \"hold\": true)")
        if d > 10: bad.append(f"shot {s['id']}: {d:.1f}s long (max 10 s)")
    if sum(d > 6 for d in durs) > 1: bad.append(f"{sum(d > 6 for d in durs)} shots longer than 6 s (max one held reveal)")
    med = sorted(durs)[len(durs) // 2]
    if med > 2.3: bad.append(f"median shot {med:.2f}s (references 1.6-2.2 s)")
    bad = sorted(set(bad))
    print("CHECK:", "OK" if not bad else f"{len(bad)} problems")
    for b in bad[:60]: print(" ", b)
    sys.exit(1 if bad else 0)

if CLEAN:
    # one clean 1080x1920 still per shot, taken when every character has landed: upload each with its motion prompt to an image-to-video tool
    kd = os.path.join(v2, "keyframes"); os.makedirs(kd, exist_ok=True)
    for s in shots:
        land = max([c.get("delay", 0.0) for c in s.get("chars", [])] + [0.0]) + 0.9
        t = min(s["t0"] + land, (s["t0"] + s["t1"]) / 2 + 0.3, s["t1"] - 0.1)
        cv2.imwrite(os.path.join(kd, f"S{s['id']:02d}.png"), frame_at(int(round(t * FPS))))
    print("keyframes:", len(shots), "->", kd); sys.exit()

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

UNTIL = float(args[args.index("--until") + 1]) if "--until" in args else None   # sample render: first N seconds -> video_sample.mp4
if UNTIL: NF = min(NF, int(UNTIL * FPS))
json.dump([{"id": s["id"], "t0": s["t0"], "t1": s["t1"], "whip": bool(s.get("whip"))} for s in shots], open(os.path.join(v2, "cuts.json"), "w"))
silent = os.path.join(v2, "video_sample.mp4" if UNTIL else "video_silent.mp4")
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(frame_at(fi).tobytes())
    if fi % 300 == 0: print(f"frame {fi}/{NF}", flush=True)
ff.stdin.close(); ff.wait()
print("video_silent.mp4 written")
