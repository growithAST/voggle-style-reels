"""Key characters/props shot on a solid backdrop (green, blue or magenta) into trimmed RGBA PNGs.
Usage: python cutout.py <in.png> <out.png> [more in/out pairs...]

- backdrop colour is measured from the image border (works for any screen colour)
- a pixel is backdrop if its colour direction (Lab a/b hue) matches the backdrop, so shadowed
  backdrop counts too; this applies EVERYWHERE, including closed gaps (arm-to-body, sleeves)
- GrabCut settles uncertain pixels (dark clothing vs. dark shadow) from colour + edges
- only tiny specks are refilled; nothing backdrop-coloured is put back
- despill: inside a thin band around the edge, backdrop colour is pulled out so edges don't glow
Characters whose clothes share the backdrop colour must be shot on another colour (blue/magenta).
"""
import sys
import numpy as np
import cv2


def cut(src, dst):
    img = cv2.imread(src)
    H, W = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[:, :, 0], lab[:, :, 1] - 128, lab[:, :, 2] - 128
    band = np.concatenate([lab[:6].reshape(-1, 3), lab[-6:].reshape(-1, 3), lab[:, :6].reshape(-1, 3), lab[:, -6:].reshape(-1, 3)])
    a0, b0 = np.median(band[:, 1]) - 128, np.median(band[:, 2]) - 128
    c0 = max(1.0, float(np.hypot(a0, b0)))
    u = np.array([a0, b0]) / c0                      # backdrop hue direction
    chroma = np.hypot(a, b)
    proj = a * u[0] + b * u[1]                         # how much of the pixel's colour points at the backdrop hue
    cosang = proj / np.maximum(chroma, 1e-3)
    L0 = float(np.median(band[:, 0]))
    # bright tinted details (eye whites, paper) are protected, but only when enclosed:
    # bright backdrop that reaches the image edge (a lit green floor) is still backdrop
    raw = (cosang > 0.80) & (chroma > 0.15 * c0) & (L > L0 + 45)
    nr, lr, sr, _ = cv2.connectedComponentsWithStats(raw.astype(np.uint8), 8)
    bright = np.zeros_like(raw)
    for k in range(1, nr):
        x, y, w_, h_, _a = sr[k]
        if not (x == 0 or y == 0 or x + w_ >= W or y + h_ >= H):
            bright |= lr == k
    # clearly backdrop: lit backdrop needs strong colour; shadowed (darker) backdrop may be less saturated
    strong = (cosang > 0.93) & (chroma > 0.35 * c0) & ~bright
    # bright + only lightly tinted (paper, shirt, eye white) is never "uncertain": it stays foreground
    tinted_bright = (L > L0 + 45) & (chroma < 0.18 * c0)
    maybe = (cosang > 0.80) & (chroma > 0.15 * c0) & ~strong & ~bright & ~tinted_bright

    gc = np.full((H, W), cv2.GC_PR_FGD, np.uint8)
    gc[maybe] = cv2.GC_PR_BGD
    gc[strong] = cv2.GC_BGD
    core = cv2.erode((~(strong | maybe)).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    gc[core] = cv2.GC_FGD
    try:
        bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
        cv2.grabCut(img, gc, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        pass
    fg = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8) * 255
    fg[strong] = 0                                     # backdrop is removed everywhere, gaps included
    fg[bright & (fg == 0) & ~strong] = 255             # GrabCut must not eat bright tinted details
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # keep the main body (+ big detached parts like a raised hand), drop crumbs
    n, lab_, st, _ = cv2.connectedComponentsWithStats(fg, 8)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 0.03 * big]
        fg = np.isin(lab_, keep).astype(np.uint8) * 255
    # refill only tiny specks (noise), never real gaps
    nb, labb, stb, _ = cv2.connectedComponentsWithStats((fg == 0).astype(np.uint8), 4)
    for k in range(1, nb):
        if stb[k, cv2.CC_STAT_AREA] < 40:
            fg[labb == k] = 255
    alpha = cv2.GaussianBlur(cv2.erode(fg, np.ones((3, 3), np.uint8)), (5, 5), 0)

    # despill in a band around the edge: remove the backdrop-hue component of the colour
    edge = cv2.dilate(255 - fg, np.ones((9, 9), np.uint8)) & fg
    sp = ((edge > 0) | ((alpha > 0) & (alpha < 250)))
    k = np.clip(proj, 0, None) * 0.95
    a2 = np.where(sp, a - k * u[0], a); b2 = np.where(sp, b - k * u[1], b)
    lab2 = np.dstack([L, a2 + 128, b2 + 128]).clip(0, 255).astype(np.uint8)
    rgb = cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)
    out = np.dstack([rgb, alpha])
    ys, xs = np.where(alpha > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cv2.imwrite(dst, out[y0:y1, x0:x1])
    print(f"{dst}: {x1 - x0}x{y1 - y0} backdrop a={a0:.0f} b={b0:.0f}")


args = sys.argv[1:]
for i in range(0, len(args), 2):
    cut(args[i], args[i + 1])
