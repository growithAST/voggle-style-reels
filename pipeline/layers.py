"""Layer compositor for v2: background plate + cut-out characters + Voggle-style eyes + caption.
Import from the v2 renderer, or run directly for still test frames:
  python layers.py <v2_dir> <frames.json> <out_dir>
frames.json: [{"name":..., "bg":"B01", "bg_zoom":1.05, "caption":"word",
               "chars":[{"id":"ADM-A", "x":0.5, "face_y":0.27, "height":1.3, "flip":false,
                         "gaze":[0.4,-0.1], "mouth":0.0, "tilt":0, "bob":[0,0]}]}]
Character face data (eyes/mouth in cut-out pixels) lives in <v2_dir>/chars/faces.json.
"""
import json, math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import alive

W, H = 1080, 1920


def _flip_face(f, ww):
    """faces.json entry mirrored for a flipped cut-out (arms swap sides)"""
    m = lambda p: [ww - p[0], p[1]]
    g = dict(f, le=m(f["le"]), re=m(f["re"]))
    if f.get("mouth"): g["mouth"] = m(f["mouth"])
    if f.get("arms"):
        a = f["arms"]; g["arms"] = {k: v for k, v in a.items() if k == "r"}
        if a.get("L"): g["arms"]["R"] = [m(p) for p in a["L"]]
        if a.get("R"): g["arms"]["L"] = [m(p) for p in a["R"]]
    return g
CAP_FONT = config.CAPTION_FONT


# ---------- background ----------
def plate(path, zoom=1.0, pan=(0.0, 0.0), blur=1.2):
    im = cv2.imread(path)
    s = max(W / im.shape[1], H / im.shape[0]) * zoom
    cx, cy = im.shape[1] / 2 + pan[0] * im.shape[1], im.shape[0] / 2 + pan[1] * im.shape[0]
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return cv2.GaussianBlur(out, (0, 0), blur) if blur else out


# ---------- eyes / mouth (our own simple almond style) ----------
def _blob(cx, cy, rx, ry, ang, seed, n=48):
    rnd = np.random.default_rng(seed)
    ph, amp = rnd.uniform(0, 6.28), rnd.uniform(0.02, 0.05)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = 1 + amp * np.sin(2 * t + ph) + 0.02 * np.sin(3 * t + ph * 2)
    x, y = rx * r * np.cos(t), ry * r * np.sin(t)
    ca, sa = math.cos(ang), math.sin(ang)
    return np.stack([cx + x * ca - y * sa, cy + x * sa + y * ca], 1).astype(np.int32)


def face_scale(le, re, mouth):
    """eye-size reference: eye distance, but never smaller than the eye-to-mouth distance allows
    (profile faces have their eyes close together)"""
    le, re = np.array(le, float), np.array(re, float)
    D = np.linalg.norm(re - le)
    if mouth is not None:
        D = max(D, 0.8 * np.linalg.norm((le + re) / 2 - np.array(mouth, float)))
    return D


# expression presets: lid = fraction of the eye covered from the top (0 open .. 1 shut), ps = pupil size,
# rs = eye height scale, brow = brow tilt in degrees (+ = inner ends down/angry, - = inner ends up/sad),
# bh = brow height (eye radii above the eye), mouth = (kind, base opening, wobble amplitude);
# mouth kinds: open (D mouth + tongue), grin (wide, teeth + tongue), o (round), tongue (smile with the tongue hanging out).
# EVERY face always gets one of our mouths (the real mouth is painted out of the cut-out): never a bare line or dot. The mouth MOVES
# only while that character is talking (`talk`, voice-driven); otherwise it is a still, clearly visible shape (open / grin / tongue out).
EXPR = {
    "neutral": dict(lid=0.0, ps=1.0, rs=1.0, brow=0, bh=0, mouth=None),
    "shock":   dict(lid=0.0, ps=0.45, rs=1.18, brow=-6, bh=0.55, mouth=("o", 1.0, 0.0)),
    "smug":    dict(lid=0.42, ps=1.0, rs=0.9, brow=4, bh=0.15, mouth=("tongue", 0.7, 0.25)),
    "panic":   dict(lid=0.0, ps=0.5, rs=1.2, brow=-14, bh=0.5, mouth=("open", 0.75, 0.25)),
    "deadpan": dict(lid=0.5, ps=0.9, rs=0.85, brow=0, bh=0.05, mouth=("line", 0.0, 0.0)),
    "sad":     dict(lid=0.22, ps=1.0, rs=1.0, brow=-18, bh=0.3, mouth=("line", 0.0, 0.0)),
    "angry":   dict(lid=0.32, ps=0.85, rs=0.95, brow=24, bh=0.05, mouth=("open", 0.9, 0.12)),
    "joy":     dict(lid=0.1, ps=1.05, rs=0.92, brow=-4, bh=0.35, mouth=("grin", 0.85, 0.12)),
    "puzzled": dict(lid=0.15, ps=0.9, rs=1.0, brow=-10, bh=0.3, mouth=None),
    "proud":   dict(lid=0.3, ps=1.0, rs=0.95, brow=-2, bh=0.2, mouth=None),
}
BOXLOG = None    # set to [] by render2.py --check to record each cut-out's frame box
EYE_LOG = []     # (shot-agnostic) eye positions of the last frame, for render2.py --check


def _rot(c, ang, x, y):
    ca, sa = math.cos(ang), math.sin(ang)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def draw_eyes(img, le, re, gaze=(0.0, 0.0), seed=1, size=1.0, blink=False, D=None, expr="neutral", bw=0.0):
    """le/re: eye centres in img pixels. Blink = closed lid over the eye. `expr` = key of EXPR (lids, pupil size, brows).
    bw = brow wiggle (-1..1) added to the brow height/tilt so the brows keep moving."""
    le, re = np.array(le, float), np.array(re, float)
    D = D or np.linalg.norm(re - le)
    ang = math.atan2(re[1] - le[1], re[0] - le[0])
    E = EXPR.get(expr, EXPR["neutral"])
    g = config.EYE_STYLE == 'googly'   # measured on the 10 references: big white eyes, heavy outline, big pupils
    for k, c in enumerate((le, re)):
        sc = size * (1.0 if k == 0 else 0.93)
        rx, ry = (0.40 if g else 0.30) * D * sc, (0.42 if g else 0.31) * D * sc * E["rs"]
        lw = max(2, int(round((0.13 if g else 0.09) * rx)))
        sy, sx = int(min(img.shape[0] - 1, c[1] + ry * 1.6)), int(min(img.shape[1] - 1, max(0, c[0])))
        skin = tuple(int(v) for v in cv2.blur(img, (9, 9))[sy, sx])
        p = _blob(c[0], c[1], rx, ry, ang, seed + k)
        if blink:
            cv2.fillPoly(img, [p], skin, cv2.LINE_AA)
            cv2.polylines(img, [p], True, (18, 18, 18), lw, cv2.LINE_AA)
            arc = [_rot(c, ang, x, ry * 0.25 * math.sin(math.pi * (x + rx) / (2 * rx))) for x in np.linspace(-rx * 0.9, rx * 0.9, 12)]
            cv2.polylines(img, [np.array(arc, np.int32)], False, (18, 18, 18), lw, cv2.LINE_AA)
            continue
        cv2.fillPoly(img, [p], (246, 246, 246), cv2.LINE_AA)
        pr = (0.30 if g else 0.34) * rx * E["ps"]   # references: small solid dot, no glint
        px = c[0] + gaze[0] * (rx - pr * 1.15)
        py = c[1] + gaze[1] * (ry - pr * 1.15)
        cv2.circle(img, (int(px), int(py)), max(2, int(pr)), (12, 12, 12), -1, cv2.LINE_AA)
        sgn = 1.0 if k == 0 else -1.0
        tilt = math.radians(E["brow"] + 5 * bw) * sgn
        if E["lid"] > 0.02:   # heavy lid: skin-coloured cap over the top of the eye + a straight dark lid line (tilted by the brow)
            ly = -ry + 2 * ry * E["lid"]
            mask = np.zeros(img.shape[:2], np.uint8)
            cv2.fillPoly(mask, [p], 255)
            cap = np.zeros(img.shape[:2], np.uint8)
            poly = [_rot(c, ang + tilt, x, y) for x, y in ((-rx * 1.3, -ry * 1.6), (rx * 1.3, -ry * 1.6), (rx * 1.3, ly), (-rx * 1.3, ly))]
            cv2.fillPoly(cap, [np.array(poly, np.int32)], 255)
            m = cv2.bitwise_and(mask, cap)
            img[m > 0] = skin
            a1, a2 = _rot(c, ang + tilt, -rx * 1.05, ly), _rot(c, ang + tilt, rx * 1.05, ly)
            cv2.line(img, (int(a1[0]), int(a1[1])), (int(a2[0]), int(a2[1])), (18, 18, 18), lw + 1, cv2.LINE_AA)
        cv2.polylines(img, [p], True, (18, 18, 18), lw, cv2.LINE_AA)
        if abs(E["brow"]) >= 18:   # eyebrow only for angry / sad; the references show none on most faces (the lid line acts)
            by = -ry * (1.35 + E["bh"] + 0.35 * bw) - (ry * E["lid"] * 0.2)
            pts = [_rot(c, ang + tilt, x, by - 0.18 * ry * (1 - (x / (rx * 1.15)) ** 2)) for x in np.linspace(-rx * 1.15, rx * 1.15, 10)]
            cv2.polylines(img, [np.array(pts, np.int32)], False, (22, 18, 16), max(3, int(lw * 1.7)), cv2.LINE_AA)


def _clip(img, mask, draw):
    """run draw(tmp) on a copy and keep the result only where mask > 0"""
    tmp = img.copy(); draw(tmp); img[mask > 0] = tmp[mask > 0]


def draw_mouth(img, m, D, kind="open", amt=0.6, ang=0.0, t=0.0, seed=0):
    """Our own cartoon mouth (the real one is painted out). kinds: open, grin, o, tongue. amt 0..1 = how wide it is open."""
    amt = float(min(1.0, max(0.08, amt)))
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda x, y: (m[0] + x * ca - y * sa, m[1] + x * sa + y * ca)
    dark, pink, line = (14, 12, 14), (110, 120, 235), (10, 10, 10)   # near-black inside, salmon tongue (BGR), as in the references
    ow = max(2, int(0.045 * D))
    if kind == "line":     # thin hand-drawn line over the real mouth (deadpan / sad faces in the references)
        w = 0.42 * D
        pts = [R(u * w, 0.04 * D * math.sin(3 * u + seed) - 0.03 * D * (1 - u * u)) for u in np.linspace(-1, 1, 16)]
        cv2.polylines(img, [np.array(pts, np.int32)], False, line, max(2, int(ow * 0.8)), cv2.LINE_AA)
        return
    if kind == "tongue":   # solid open grin with the tongue hanging out and wobbling (comic); no thin line mouths
        mw, mh = 0.46 * D, (0.26 + 0.18 * amt) * D
        top = -mh * 0.15
        poly = np.array([R(-mw, top), R(mw, top)] + [R(mw * math.cos(a), top + mh * math.sin(a)) for a in np.linspace(0, math.pi, 24)], np.int32)
        cv2.fillPoly(img, [poly], dark, cv2.LINE_AA)
        teeth = np.array([R(-mw * 0.9, top), R(mw * 0.9, top), R(mw * 0.8, top + mh * 0.28), R(-mw * 0.8, top + mh * 0.28)], np.int32)
        mask = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(mask, [poly], 255)
        _clip(img, mask, lambda tmp: cv2.fillPoly(tmp, [teeth], (245, 245, 245), cv2.LINE_AA))
        L = (0.30 + 0.25 * amt) * D * (0.85 + 0.15 * math.sin(7 * t + seed))
        tw, cx = 0.20 * D, 0.05 * D * math.sin(4 * t + seed)
        y0 = top + mh * 0.6
        tongue = [R(cx - tw, y0), R(cx + tw, y0)] + [R(cx + tw * math.cos(a), y0 + L * 0.6 + L * 0.4 * math.sin(a)) for a in np.linspace(0, math.pi, 14)]
        cv2.fillPoly(img, [np.array(tongue, np.int32)], pink, cv2.LINE_AA)
        cv2.polylines(img, [np.array(tongue, np.int32)], True, line, max(2, ow - 1), cv2.LINE_AA)
        c0, c1 = R(cx, y0 + 0.05 * D), R(cx, y0 + L * 0.8)
        cv2.line(img, (int(c0[0]), int(c0[1])), (int(c1[0]), int(c1[1])), (70, 70, 170), max(1, ow // 2), cv2.LINE_AA)
        cv2.polylines(img, [poly], True, line, ow, cv2.LINE_AA)
        return
    if kind == "o":
        r = (0.14 + 0.20 * amt) * D
        ax = (max(2, int(r * 0.9)), max(2, int(r * 1.2)))
        cen = (int(m[0]), int(m[1]))
        mask = np.zeros(img.shape[:2], np.uint8); cv2.ellipse(mask, cen, ax, 0, 0, 360, 255, -1)
        cv2.ellipse(img, cen, ax, 0, 0, 360, dark, -1, cv2.LINE_AA)
        _clip(img, mask, lambda tmp: cv2.ellipse(tmp, (cen[0], cen[1] + int(ax[1] * 0.55)), (int(ax[0] * 0.8), int(ax[1] * 0.5)), 0, 0, 360, pink, -1, cv2.LINE_AA))
        cv2.ellipse(img, cen, ax, 0, 0, 360, line, ow, cv2.LINE_AA)
        return
    mw = (0.48 if kind == "grin" else 0.44) * D
    mh = (0.24 + 0.40 * amt) * D   # never thinner than 0.24 D: a solid shape that covers the painted-out mouth
    top = -mh * 0.12
    pts = [R(-mw, top), R(mw, top)] + [R(mw * math.cos(a), top + mh * math.sin(a)) for a in np.linspace(0, math.pi, 24)]
    poly = np.array(pts, np.int32)
    mask = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(mask, [poly], 255)
    cv2.fillPoly(img, [poly], dark, cv2.LINE_AA)
    def inner(tmp):
        if kind == "grin":
            teeth = np.array([R(-mw, top), R(mw, top), R(mw * 0.85, top + mh * 0.30), R(-mw * 0.85, top + mh * 0.30)], np.int32)
            cv2.fillPoly(tmp, [teeth], (245, 245, 245), cv2.LINE_AA)
        tg = _blob(m[0] + (R(0, 0)[0] - m[0]), m[1] + mh * 0.58 * ca, mw * 0.58, mh * 0.30, ang, 7)
        cv2.fillPoly(tmp, [tg], pink, cv2.LINE_AA)
    _clip(img, mask, inner)
    cv2.polylines(img, [poly], True, line, ow, cv2.LINE_AA)


# ---------- characters ----------
_cache = {}


def remove_mouth(rgba, fc):
    """paint the real mouth out of a cut-out (inpaint) so our own moving mouth replaces it"""
    mo = fc.get("mouth")
    if not mo or not config.MOUTH_INPAINT: return   # off by default: the references keep the real face under the drawn mouth
    le, re = np.array(fc["le"], float), np.array(fc["re"], float)
    D = max(np.linalg.norm(re - le), 0.8 * np.linalg.norm((le + re) / 2 - np.array(mo, float)))
    if D < 12: return
    mask = np.zeros(rgba.shape[:2], np.uint8)
    cv2.ellipse(mask, (int(mo[0]), int(mo[1])), (max(3, int(0.36 * D)), max(3, int(0.16 * D))), 0, 0, 360, 255, -1)   # stays under our mouth
    mask[rgba[:, :, 3] < 128] = 0
    bgr = np.ascontiguousarray(rgba[:, :, :3])
    out = cv2.inpaint(bgr, mask, max(3, int(0.12 * D)), cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), max(1.0, 0.05 * D))[:, :, None]
    rgba[:, :, :3] = (bgr * (1 - soft) + out * soft).astype(np.uint8)


def char_layer(v2, cid, faces=None):
    if cid not in _cache:
        rgba = cv2.imread(os.path.join(v2, "chars", cid + ".png"), cv2.IMREAD_UNCHANGED)
        f = (faces or {}).get(cid)
        if f is not None and rgba is not None:
            for fc in [f] + f.get("more", []):
                remove_mouth(rgba, fc)
        _cache[cid] = rgba
    return _cache[cid]


_CLOCK = dict(cx=350, cy=626, r=232)
def clock_overlay(rgba, p):
    """repaint the watch dial with our own numerals and hands: p = 0..1 = the minute hand sweeps an hour (3:00 -> 3:55)"""
    pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA))
    d = ImageDraw.Draw(pil)
    cx, cy, r = _CLOCK["cx"], _CLOCK["cy"], _CLOCK["r"]
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 229, 205, 255))
    fonts = ["/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf", config.UI_FONT_BOLD]
    fp = next(f for f in fonts if os.path.exists(f))
    fnt = ImageFont.truetype(fp, 74)
    for n in range(1, 13):
        a = math.radians(n * 30 - 90)
        d.text((cx + 182 * math.cos(a), cy + 182 * math.sin(a)), str(n), font=fnt, fill=(25, 20, 18, 255), anchor="mm")
    for i in range(60):
        a = math.radians(i * 6 - 90); l = 16 if i % 5 == 0 else 8
        d.line([(cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a)), (cx + (r - 4 - l) * math.cos(a), cy + (r - 4 - l) * math.sin(a))], fill=(25, 20, 18, 255), width=4 if i % 5 == 0 else 2)
    def hand(angle_deg, length, width):
        a = math.radians(angle_deg - 90); ca, sa = math.cos(a), math.sin(a)
        tip = (cx + length * ca, cy + length * sa)
        tail = (cx - 0.18 * length * ca, cy - 0.18 * length * sa)
        nx, ny = -sa * width / 2, ca * width / 2
        d.polygon([(cx + nx, cy + ny), tip, (cx - nx, cy - ny), tail], fill=(18, 14, 14, 255))
    hand(90 + p * 27.5, 128, 22)
    hand(p * 330, 196, 13)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(150, 110, 40, 255), outline=(18, 14, 14, 255), width=3)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGBA2BGRA)


def _label(rgba, text):
    """typed text on a prop (telegram), multi-line, typewriter ink"""
    hh, ww = rgba.shape[:2]
    pil = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA))
    d = ImageDraw.Draw(pil)
    fnt = ImageFont.truetype(config.PROP_FONT, max(12, int(ww * 0.062)))
    lines = text.split("\n"); lh = int(ww * 0.085)
    y0 = hh * 0.42 - lh * (len(lines) - 1) / 2
    for i, ln in enumerate(lines):
        d.text((ww * 0.17, y0 + i * lh), ln, font=fnt, fill=(35, 28, 22, 255), anchor="lm")
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGBA2BGRA)


LAST_M = [None]   # (affine, w, h) of the cut-out placed last: drawings / typed text ride on it


def place_char(frame, v2, faces, c, t=0.0):
    rgba = char_layer(v2, c["id"], faces).copy()
    f = faces.get(c["id"])
    if c.get("flip"):
        rgba = rgba[:, ::-1].copy()
    hh, ww = rgba.shape[:2]
    if c.get("label"):
        rgba = _label(rgba, c["label"])
    if c.get("clock") is not None:
        rgba = clock_overlay(rgba, float(c["clock"]))
    base = frame.copy() if float(c.get("blur", 0) or 0) > 0.8 else None
    # scale so the whole cut-out is `height` x frame height, face at face_y
    s = c.get("height", 1.0) * H / hh
    anchor_y = {"top": 0.12, "center": 0.5, "bottom": 1.0}[c.get("anchor", "top")]
    fy = (f["le"][1] + f["re"][1]) / 2 if f else hh * anchor_y
    fx = (f["le"][0] + f["re"][0]) / 2 if f else ww / 2
    if c.get("flip") and f: fx = ww - fx
    if c.get("pin"): fx, fy = float(c["pin"][0]), float(c["pin"][1])   # this cut-out pixel lands on (x, face_y): hands, pencil tips, pins
    ang = c.get("tilt", 0.0)
    bx, by = c.get("bob", (0, 0))
    tx = c.get("x", 0.5) * W - fx * s + bx
    ty = c.get("face_y", 0.28) * H - fy * s + by
    if c.get("fill"):  # full-scene layer (no keying): cover the frame, keep its own faces
        s = max(W / ww, H / hh) * c.get("height", 1.0)
        tx, ty = (W - ww * s) / 2 + bx, (H - hh * s) / 2 + by
    edge = c.get("edge")
    if edge == "left": tx = -0.04 * W + bx
    elif edge == "right": tx = 1.04 * W - ww * s + bx
    elif edge == "bottom": ty = 1.04 * H - hh * s + by
    M = cv2.getRotationMatrix2D((fx, fy), ang, s)
    M[0, 2] += tx + fx * s - fx; M[1, 2] += ty + fy * s - fy
    LAST_M[0] = (M.copy(), ww, hh)
    # puppet-pin body motion (alive.py): bend the cut-out in the same single resample as the placement
    fld = None
    if f and not c.get("fill") and not c.get("edge") and c.get("alive", False):
        ff = _flip_face(f, ww) if c.get("flip") else f
        cc_ = dict(c)
        if cc_.get("alive") is True and f.get("more"): cc_["alive"] = "breathe"   # groups: one picture, many bodies
        fld = alive.field(rgba, ff, cc_, c.get("_t", t))
    if fld is None:
        lay = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    else:
        offx, offy = fld
        corners = M @ np.array([[0, 0, 1], [ww, 0, 1], [0, hh, 1], [ww, hh, 1]], float).T
        pad = 0.15 * s * max(ww, hh)
        X0, X1 = int(max(0, corners[0].min() - pad)), int(min(W, corners[0].max() + pad))
        Y0, Y1 = int(max(0, corners[1].min() - pad)), int(min(H, corners[1].max() + pad))
        lay = np.zeros((H, W, 4), np.uint8)
        if X1 > X0 and Y1 > Y0:
            Mi = cv2.invertAffineTransform(M)
            gy, gx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
            px = (Mi[0, 0] * gx + Mi[0, 1] * gy + Mi[0, 2]).astype(np.float32)
            py = (Mi[1, 0] * gx + Mi[1, 1] * gy + Mi[1, 2]).astype(np.float32)
            ox = cv2.remap(offx, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            oy = cv2.remap(offy, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            lay[Y0:Y1, X0:X1] = cv2.remap(rgba, px + ox, py + oy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    mb = c.get("mblur") or (0.0, 0.0)
    if math.hypot(*mb) > 1.5:      # motion blur along the move (premultiplied, so the edge doesn't go dark)
        n = int(min(61, max(3, math.hypot(*mb) * 1.2))) | 1
        k = np.zeros((n, n), np.float32); cxk = n // 2; ang = math.atan2(mb[1], mb[0])
        cv2.line(k, (int(cxk - math.cos(ang) * cxk), int(cxk - math.sin(ang) * cxk)), (int(cxk + math.cos(ang) * cxk), int(cxk + math.sin(ang) * cxk)), 1.0, 1)
        k /= k.sum(); af = lay[:, :, 3:4].astype(np.float32) / 255
        pm = cv2.filter2D(lay[:, :, :3].astype(np.float32) * af, -1, k); ab = cv2.filter2D(af[:, :, 0], -1, k)[:, :, None]
        lay = np.dstack([(pm / np.maximum(ab, 1e-4)).clip(0, 255), ab * 255]).astype(np.uint8)
    if BOXLOG is not None and not c.get("fill") and not c.get("edge") and not c.get("prop") and not c.get("_falling"):
        ys, xs = np.where(rgba[:, :, 3] > 40)      # real extent of the cut-out BEFORE the frame crops it
        if len(xs):
            pts = np.array([[xs.min(), ys.min(), 1], [xs.max(), ys.min(), 1], [xs.min(), ys.max(), 1], [xs.max(), ys.max(), 1]], float)
            q = (M @ pts.T).T
            BOXLOG.append((c["id"], int(q[:, 0].min()), int(q[:, 0].max()), int(q[:, 1].min()), int(q[:, 1].max()), bool(f), float(c.get("blur", 0) or 0) > 0.8, c.get("enter", "none") in ("slide_l", "slide_r", "drop", "slide_up")))
    a = lay[:, :, 3:4].astype(np.float32) / 255
    col = lay[:, :, :3].astype(np.float32)
    mean_bg = frame.reshape(-1, 3).mean(0)
    col = col * 0.92 + mean_bg * 0.08
    frame[:] = (frame * (1 - a) + col * a).clip(0, 255).astype(np.uint8)
    if f and c.get("eyes", True):
        def tp(p):
            x = ww - p[0] if c.get("flip") else p[0]
            y = p[1]
            if fld is not None:          # the face moved with the body warp: follow it (content at q shows at ~q - off(q))
                xi, yi = int(min(ww - 1, max(0, x))), int(min(hh - 1, max(0, y)))
                x, y = x - float(fld[0][yi, xi]), y - float(fld[1][yi, xi])
            return M @ np.array([x, y, 1.0])
        for k, fc in enumerate([f] + f.get("more", [])):
            le, re = tp(fc["le"]), tp(fc["re"])
            if c.get("flip"): le, re = re, le
            mo = tp(fc["mouth"]) if fc.get("mouth") else None
            D = face_scale(le, re, mo)
            if np.linalg.norm(re - le) < 0.45 * D:
                mid = (le + re) / 2
                dirx = 1.0 if (mo is None or mo[0] >= mid[0] - 1) else -1.0
                back, front = mid - np.array([dirx * 0.12 * D, 0]), mid + np.array([dirx * 0.42 * D, 0])
                le, re = (back, front) if dirx > 0 else (front, back)
            ph = sum(map(ord, c["id"])) * 0.37 + 1.9 * k
            tt = c.get("_t", t)
            gb = c.get("gaze", (0, 0))
            # lively eyes: the pupils wander all the time, blinks every ~2 s, brows wiggle
            g = (max(-1, min(1, 0.5 * gb[0] + 0.7 * math.sin(2 * math.pi * 0.55 * tt + ph))),
                 max(-1, min(1, 0.5 * gb[1] + 0.45 * math.sin(2 * math.pi * 0.41 * tt + ph * 1.7))))
            blink = ((tt + ph) % 2.1) < 0.11
            bw = math.sin(2 * math.pi * 1.1 * tt + ph)
            ex = c.get("expr", "neutral") if k == 0 else c.get("expr_extra", c.get("expr", "neutral"))
            draw_eyes(frame, le, re, gaze=g, seed=sum(map(ord, c["id"])) + 7 * k, size=c.get("eye_size", 1.0),
                      blink=blink, D=D, expr=ex, bw=bw)
            EYE_LOG.append((c["id"], k, tuple(le), tuple(re), float(D), float(c.get("blur", 0) or 0) > 0.8, bool(f.get("more"))))
            em = EXPR.get(ex, EXPR["neutral"])["mouth"]
            talking = bool(c.get("talk")) and k == 0
            if mo is not None and c.get("mouth_on", True) and (em is not None or talking):
                # references: a quiet face keeps its real mouth (em None); big reactions get a solid black mouth; talking follows the voice
                if talking:
                    kind, amt, mt, msd = "open", 0.12 + 0.88 * c.get("mouth", 0.0), tt, ph
                else:
                    kind, amt, mt, msd = em[0], em[1], 0.0, 0.0
                draw_mouth(frame, mo, D, kind, amt, ang=math.radians(-c.get("tilt", 0.0)), t=mt, seed=msd)
    if base is not None:     # a character behind another one: blur it (depth of field)
        sig = float(c["blur"]) * (W / 1080)
        diff = (cv2.absdiff(frame, base).sum(2) > 0).astype(np.float32)
        m = cv2.GaussianBlur(cv2.dilate(diff, np.ones((5, 5), np.uint8)), (0, 0), sig * 0.35)[:, :, None]
        bl = cv2.GaussianBlur(frame, (0, 0), sig)
        frame[:] = (frame * (1 - m) + bl * m).clip(0, 255).astype(np.uint8)


# ---------- caption ----------
_CF = []
def _capfont():
    """Nunito Black (variable font set to its Black instance) = the references' caption font; any other font as is"""
    if not _CF:
        f = ImageFont.truetype(CAP_FONT, 86)
        try: f.set_variation_by_name("Black")
        except Exception: pass
        _CF.append(f)
    return _CF[0]


def caption(frame, word, y=0.52):
    pil = Image.fromarray(frame[:, :, ::-1])
    f = _capfont()
    cx, cy = W // 2, int(H * y)
    sh = Image.new("L", pil.size, 0)
    ImageDraw.Draw(sh).text((cx, cy), word, font=f, fill=255, anchor="mm", stroke_width=7, stroke_fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    pil = Image.composite(Image.new("RGB", pil.size, (0, 0, 0)), pil, sh.point(lambda v: int(v * 0.8)))
    ImageDraw.Draw(pil).text((cx, cy), word, font=f, fill=(255, 255, 255), anchor="mm")
    frame[:] = np.asarray(pil)[:, :, ::-1]


def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.38 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
    return np.clip(v, 0.55, 1)[..., None].astype(np.float32)


def render_still(v2, spec, faces, vig):
    fr = plate(os.path.join(v2, "bg", spec["bg"] + ".png"), spec.get("bg_zoom", 1.0), spec.get("bg_pan", (0, 0)), spec.get("bg_blur", 1.2))
    for c in spec.get("chars", []):
        place_char(fr, v2, faces, c)
    fr = (fr.astype(np.float32) * vig).clip(0, 255).astype(np.uint8)
    if spec.get("caption"):
        caption(fr, spec["caption"], spec.get("cap_y", 0.52))
    return fr


if __name__ == "__main__":
    v2, fj, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    faces = json.load(open(os.path.join(v2, "chars", "faces.json")))
    vig = vignette()
    for spec in json.load(open(fj, encoding="utf-8")):
        cv2.imwrite(os.path.join(out, spec["name"] + ".jpg"), render_still(v2, spec, faces, vig), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(spec["name"])
