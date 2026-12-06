"""Puppet-pin body motion for cut-outs (2026-12-05): makes a still photo of a person look alive the way the reference films do
(arms that wave and bend, a body that sways like a reed with the feet planted, breathing, a head that bobs on the neck).

How: a smooth displacement field in cut-out pixels, `off(p)` = where the pixel shown at p is taken from (p + off). layers.place_char
folds it into the same single remap as the placement affine, so the picture is resampled once and the alpha bends with the body.

Spec keys on a character (all optional):
  "alive": true (default: sway + breathe + head, + idle arms if arms are marked) | "breathe" (groups: only the gentle stretch) | false
  "alive_amt": 1.0      strength multiplier
  "gesture": [["wave", t0, t1], ["raise", t0, t1, "L"|"R"|"both"], ["pump", t0, t1, side], ["shrug", t0, t1]]   (seconds in the shot)
Arm points live in chars/faces.json per pose (cut-out pixels, as seen in the unflipped image; "L" = viewer's left):
  "arms": {"L": [[sx,sy],[ex,ey],[wx,wy]], "R": [...], "r": 40}   shoulder, elbow, wrist; r = arm half-width (default 4 % of figure height)
"""
import math
import numpy as np
import cv2

_GRID = {}


def _grid(h, w):
    k = (h, w)
    if k not in _GRID:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _GRID.clear(); _GRID[k] = (xx, yy)
    return _GRID[k]


def _smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _env(t, t0, t1, ramp=0.18):
    """0 -> 1 -> 0 envelope for a gesture between t0 and t1"""
    if t < t0 or t > t1: return 0.0
    a = min(1.0, (t - t0) / ramp, (t1 - t) / ramp)
    return a * a * (3 - 2 * a)


def _capsule(xx, yy, a, b, r, feather):
    """soft weight 1 inside the segment a-b of half-width r, 0 beyond r + feather"""
    ax, ay = a; bx, by = b
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy + 1e-6
    u = np.clip(((xx - ax) * vx + (yy - ay) * vy) / L2, 0, 1)
    d = np.hypot(xx - (ax + u * vx), yy - (ay + u * vy))
    return 1 - _smooth((d - r) / feather)


def _rot_src(xx, yy, c, ang):
    """source position for a rotation by `ang` (radians, + = clockwise on screen) about c: inverse rotation of p"""
    ca, sa = math.cos(-ang), math.sin(-ang)
    dx, dy = xx - c[0], yy - c[1]
    return c[0] + ca * dx - sa * dy - xx, c[1] + sa * dx + ca * dy - yy


def _arm_angles(c, t, side, idle):
    """(upper-arm angle, forearm angle) in degrees for one arm at shot time t; + = arm swings outward/up for 'L' after sign fix"""
    up = fo = 0.0
    ph = 0.0 if side == "L" else 1.3
    if idle:
        up += 1.6 * math.sin(2 * math.pi * 0.45 * t + ph)
        fo += 2.2 * math.sin(2 * math.pi * 0.6 * t + ph + 0.7)
    for g in c.get("gesture", []):
        name, t0, t1 = g[0], float(g[1]), float(g[2])
        who = g[3] if len(g) > 3 else "both"
        if who not in ("both", side): continue
        e = _env(t, t0, t1); u = t - t0
        if e <= 0: continue
        if name == "wave":     # both arms raised and waving (excited)
            up += e * (6 + 4 * math.sin(2 * math.pi * 1.6 * u + ph))
            fo += e * 7 * math.sin(2 * math.pi * 1.6 * u + ph + 0.6)
        elif name == "raise":  # lift the arm and hold
            up += e * 16; fo += e * 8
        elif name == "pump":   # offering / explaining: forearm pumps from the elbow
            fo += e * 9 * math.sin(2 * math.pi * 2.0 * u)
            up += e * 3 * math.sin(2 * math.pi * 2.0 * u - 0.5)
        elif name == "shrug":
            up += e * 6 * math.sin(math.pi * min(1, u / max(0.2, t1 - t0)))
    return up, fo


def field(rgba, face, c, t):
    """displacement field (offx, offy) in cut-out pixels, or None. face = faces.json entry (already in flipped coords if flipped)"""
    mode = c.get("alive", False)
    if not mode or face is None: return None
    amt = float(c.get("alive_amt", 1.0))
    hh, ww = rgba.shape[:2]
    a = rgba[:, :, 3]
    rows = np.where(a.max(1) > 40)[0]
    if len(rows) < 10: return None
    y0, y1 = float(rows[0]), float(rows[-1])
    fh = max(1.0, y1 - y0)
    xx, yy = _grid(hh, ww)
    ph = sum(map(ord, c.get("id", "x"))) * 0.37
    h = np.clip((y1 - yy) / fh, 0, 1)                       # 0 at the feet / bottom edge, 1 at the top of the head
    le, re = np.array(face["le"], float), np.array(face["re"], float)
    mid = (le + re) / 2
    mo = np.array(face["mouth"], float) if face.get("mouth") else mid + [0, 0.9 * np.linalg.norm(re - le)]
    D = max(12.0, 1.25 * np.linalg.norm(mo - mid), np.linalg.norm(re - le))
    # breathing: chest/shoulders lift ~1 %, anchored at the feet
    br = 0.010 * amt * math.sin(2 * math.pi * 0.28 * t + ph)
    offy = (br * fh * h).astype(np.float32)
    offx = np.zeros_like(offy)
    if mode == "breathe":
        return offx, offy
    # reed sway: horizontal shift growing with height^2 (spine bends, feet stay)
    sw = amt * (0.012 * fh) * math.sin(2 * math.pi * 0.42 * t + ph) + amt * 0.004 * fh * math.sin(2 * math.pi * 1.1 * t + 2 * ph)
    offx += (sw * h * h).astype(np.float32)
    # head: rotates and nods on the neck
    neck = mo + (mo - mid) * 0.9
    hw = 1 - _smooth((np.abs(xx - mid[0]) - 1.3 * D) / (0.8 * D))
    hv = _smooth((neck[1] - yy) / (0.55 * D))
    w = (hw * hv).astype(np.float32)
    ang = math.radians(amt * (2.2 * math.sin(2 * math.pi * 0.55 * t + ph) + 1.2 * math.sin(2 * math.pi * 1.3 * t + 1.7 * ph)))
    rx, ry = _rot_src(xx, yy, neck, ang)
    nod = amt * 0.05 * D * math.sin(2 * math.pi * 0.9 * t + ph)
    offx += w * rx; offy += w * (ry + nod)
    # arms (only when marked in faces.json): puppet pins + moving-least-squares rigid warp
    arms = face.get("arms") or {}
    if arms.get("L") or arms.get("R"):
        ax, ay = _arm_field(a, arms, c, c.get("_ct", t), mid, fh, amt)
        offx += ax; offy += ay
    return offx, offy


def _rot(p, c, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    d = p - c
    return c + np.array([ca * d[0] - sa * d[1], sa * d[0] + ca * d[1]])


def _seg_dist(P, a, b):
    v = b - a; u = np.clip(((P - a) @ v) / (v @ v + 1e-6), 0, 1)
    return np.hypot(*(P - (a + u[:, None] * v)).T)


def _arm_field(alpha, arms, c, tt, mid, fh, amt, step=8):
    """inverse rigid MLS (Schaefer et al. 2006): fixed pins on the body, moving pins along each arm.
    Returns the source offset at every cut-out pixel; regions between body and arm stretch like a puppet mesh."""
    hh, ww = alpha.shape
    r = float(arms.get("r", 0.04 * fh))
    src, dst = [], []                      # pins: original position (p) and where it goes (q)
    segs = []
    for side in ("L", "R"):
        pts = arms.get(side)
        if not pts: continue
        S, E, Wr = (np.array(p, float) for p in pts)
        hand = Wr + (Wr - E) * 0.55
        segs += [(S, E), (E, hand)]
        up, fo = _arm_angles(c, tt, side, idle=True)
        sgn = 1.0 if S[0] < mid[0] else -1.0                # + = hand moves out and up on both sides
        ua, fa = math.radians(sgn * up * amt), math.radians(sgn * fo * amt)
        E2 = _rot(E, S, ua)
        for k in np.linspace(0.25, 1.0, 4):                 # upper arm (shoulder itself is a fixed pin)
            p = S + (E - S) * k; src.append(p); dst.append(_rot(p, S, ua))
        for k in np.linspace(0.25, 1.0, 5):                 # forearm + hand: rotate with the upper arm, then about the elbow
            p = E + (hand - E) * k; src.append(p); dst.append(_rot(_rot(p, S, ua), E2, fa))
        src.append(S); dst.append(S)
    if not src: return 0.0, 0.0
    # fixed pins: a lattice over the body, away from the arms
    ys, xs = np.where(alpha[::max(4, int(fh / 14)), ::max(4, int(fh / 14))] > 128)
    sp = max(4, int(fh / 14))
    B = np.stack([xs * sp, ys * sp], 1).astype(float)
    if len(B):
        dmin = np.min([_seg_dist(B, a_, b_) for a_, b_ in segs], 0)
        B = B[dmin > 2.2 * r]
    P = np.array(src + list(B)); Q = np.array(dst + list(B))
    # inverse map: for a destination v find its source, so interpolate with q -> p
    gy, gx = np.mgrid[0:hh:step, 0:ww:step].astype(float)
    V = gx.ravel() + 1j * gy.ravel()
    p = P[:, 0] + 1j * P[:, 1]; q = Q[:, 0] + 1j * Q[:, 1]
    w = 1.0 / (np.abs(V[:, None] - q[None, :]) ** 2 + 1.0)
    sw = w.sum(1)
    qs = (w * q).sum(1) / sw; ps = (w * p).sum(1) / sw
    qh = q[None, :] - qs[:, None]; ph = p[None, :] - ps[:, None]
    rot = (w * ph * np.conj(qh)).sum(1)
    rot = rot / (np.abs(rot) + 1e-9)
    f = rot * (V - qs) + ps
    off = (f - V).reshape(gx.shape)
    ox = cv2.resize(off.real.astype(np.float32), (ww, hh), interpolation=cv2.INTER_LINEAR)
    oy = cv2.resize(off.imag.astype(np.float32), (ww, hh), interpolation=cv2.INTER_LINEAR)
    return ox, oy
