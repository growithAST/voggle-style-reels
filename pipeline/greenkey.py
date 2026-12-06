"""Fallback keyer for a plain green backdrop when cutout.py fails (green left around the person, or parts of the body eaten).
Usage: python greenkey.py <in.png> <out.png> [more pairs...]
Removes only green that is CONNECTED TO THE IMAGE BORDER (so green inside the figure, e.g. a tie, stays), despills the edge, trims.
Seen failing in cutout.py: R21 POI-shush (cap removed), R22 BRIT-* (green kept), R22 GLAS-group (legs removed)."""
import sys
import numpy as np, cv2


def key(src, dst):
    im = cv2.imread(src)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    b, g, r = cv2.split(im.astype(np.int16))
    green = ((h > 35) & (h < 90) & (s > 70) & (v > 35) & (g > r + 18) & (g > b + 18)).astype(np.uint8)
    n, lab = cv2.connectedComponents(green, connectivity=8)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(edge)).astype(np.uint8)
    # backdrop seen through gaps (arm-body, between legs) is often darker and less saturated: take any clearly green-dominant
    # patch that touches the backdrop or is bigger than 0.05 % of the image
    loose = ((g > r + 12) & (g > b + 6) & (h > 35) & (h < 95)).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(loose, connectivity=8)
    near = cv2.dilate(bg, np.ones((5, 5), np.uint8))
    for k in range(1, n2):
        m = lab2 == k
        if st2[k, cv2.CC_STAT_AREA] > 0.0005 * im.shape[0] * im.shape[1] or (near[m] > 0).any():
            bg[m] = 1
    bg = cv2.morphologyEx(bg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = ((1 - bg) * 255).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 1.1).clip(0, 255).astype(np.uint8)
    g2 = np.minimum(g, np.maximum(r, b) + 8)          # despill: no pixel greener than its red/blue
    out = np.dstack([cv2.merge([b, g2, r]).clip(0, 255).astype(np.uint8), a])
    ys, xs = np.where(a > 40)
    out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(dst, out)


if __name__ == "__main__":
    a = sys.argv[1:]
    for i in range(0, len(a), 2):
        key(a[i], a[i + 1]); print("keyed", a[i + 1])
