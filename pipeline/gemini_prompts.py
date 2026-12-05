"""Gemini alternative to gen_images.py: turn a gen_*/shots.json into prompts you paste into the Gemini app.
Usage: python gemini_prompts.py <gen_dir>
Writes <gen_dir>/gemini_prompts.txt. Save every Gemini image as <name>.png (e.g. ADM-B.png, B03.png)
into one folder, then run gemini_import.py <gen_dir> <that folder>.

Same shots.json as the local path (style, negative, shots[id, name, seed, prompt]).
Characters of the same person (same name prefix, e.g. ADM-*) get a "same person as the reference" line,
so Gemini keeps the face and costume consistent; upload <PREFIX>-ref (or the first pose) with each prompt.
"""
import json, os, sys

gen = sys.argv[1]
cfg = json.load(open(os.path.join(gen, "shots.json"), encoding="utf-8"))
style, neg = cfg.get("style", ""), cfg.get("negative", "")
avoid = "no mouth, " + ", ".join(x.strip() for x in neg.split(",") if x.strip() and x.strip() not in ("text", "watermark"))[:300]

VERT = "Generate a VERTICAL PORTRAIT image, 9:16 aspect ratio (1080x1920), taller than wide. Never landscape or square."
out, first = [], {}
for s in cfg["shots"]:
    name, p = s["name"], s["prompt"].strip().rstrip(".")
    bg = name.startswith("B")
    prefix = name.split("-")[0]
    lines = [f"### {s['id']:02d}  →  save as {name}.png"]
    if not bg and prefix not in ("X", "P"):
        ref = first.setdefault(prefix, name)
        if ref != name:
            lines.append(f"(upload {prefix}-ref.png or {ref}.png first)")
            p = "This is the same person as in the image. Keep the face, hair, beard and clothes exactly identical. " + p
    lines.append(VERT)
    lines.append(f"{p}. {style}." if style else f"{p}.")
    if bg:
        lines.append("Empty scene, no people, no text. Vertical portrait 9:16 image, NOT 16:9 and NOT square.")
    else:
        if not name.startswith("P-") or name in ("P-medals", "P-newspaper"):
            lines.append("NO MOUTH: the lower face is smooth skin or beard with no lips, no teeth, no tongue and no mouth line, the mouth area is blank "
                         "(a cartoon mouth is drawn on later). The eyes are normal.")
        lines.append("Full figure on a plain, solid, flat backdrop exactly as described, even lighting, no shadow, "
                     "no floor, no other objects, no text. Vertical portrait 9:16 image, NOT 16:9 and NOT square.")
    if avoid:
        lines.append(f"Avoid: {avoid}.")
    out.append("\n".join(lines))

head = ("GEMINI PROMPTS — paste ONE prompt per message. Download each image and save it with the file name shown.\n"
        "If Gemini returns a square image, reply: make it vertical 9:16.\n"
        "Then run: python gemini_import.py " + gen + " <folder with the saved images>\n\n")
open(os.path.join(gen, "gemini_prompts.txt"), "w", encoding="utf-8").write(head + "\n\n".join(out) + "\n")
print(f"gemini_prompts.txt: {len(out)} prompts")
