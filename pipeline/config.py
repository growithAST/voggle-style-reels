"""Mac paths for the voggle pipeline (ported from voggleskillv2, MIT). Optional override: $VOGGLE_CONFIG (json).
Keys: face_model, caption_font, prop_font, ui_font, ui_font_bold, eye_style ("googly" | "almond")."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
cfg = {}
p = os.environ.get("VOGGLE_CONFIG", "")
if p and os.path.exists(p):
    cfg = json.load(open(p, encoding="utf-8-sig"))
SUP = "/System/Library/Fonts/Supplemental"

def path(key, default=""):
    return os.path.expandvars(os.path.expanduser(cfg.get(key) or default))

def need(key, default, what):
    f = path(key, default)
    if not os.path.exists(f):
        raise SystemExit(f"{what} not found: {f}\nRun {SKILL}/setup.sh (downloads the 230 KB YuNet face model).")
    return f

def font(key, fallbacks):
    for f in [path(key)] + fallbacks:
        if f and os.path.exists(f):
            return f
    raise SystemExit(f"no usable font for {key}")

FACE_MODEL = lambda: need("face_model", os.path.join(SKILL, "models", "face_detection_yunet_2023mar.onnx"), "YuNet face model")
CAPTION_FONT = font("caption_font", [os.path.join(SKILL, "fonts", "Nunito-wght.ttf"), SUP + "/Arial Rounded Bold.ttf", SUP + "/Arial Bold.ttf", "/System/Library/Fonts/SFNSRounded.ttf"])
PROP_FONT = font("prop_font", [SUP + "/Courier New Bold.ttf", SUP + "/Arial Bold.ttf"])
UI_FONT = font("ui_font", [SUP + "/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"])
UI_FONT_BOLD = font("ui_font_bold", [SUP + "/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"])
EYE_STYLE = cfg.get("eye_style", "googly")

MOUTH_INPAINT = bool(cfg.get("mouth_inpaint", False))   # references keep the real face; our solid mouth covers the lips
