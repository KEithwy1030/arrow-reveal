#!/usr/bin/env python3
"""Slice 4 generated 3x3 sheets -> 36 pics (360x480 jpg) + blurred bg.
Sheets in assets-src/ renamed sheet-1..4.webp in PICS order."""
import base64, io, json, os
from PIL import Image, ImageFilter, ImageEnhance
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "assets-src"); OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)
pics = []
for s in range(4):
    im = Image.open(os.path.join(SRC, f"sheet-{s+1}.webp")).convert("RGB")
    W, H = im.size; cw, ch = W // 3, H // 3
    for i in range(9):
        cx, cy = (i % 3) * cw, (i // 3) * ch
        cell = im.crop((cx + 5, cy + 5, cx + cw - 5, cy + ch - 5))
        # center crop to 3:4
        w, h = cell.size; tw = int(h * 0.75)
        cell = cell.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
        cell = cell.resize((300, 400), Image.LANCZOS)
        idx = s * 9 + i
        cell.save(os.path.join(OUT, f"pic-{idx:02d}.jpg"), quality=62, optimize=True)
        buf = io.BytesIO(); cell.save(buf, "JPEG", quality=62, optimize=True)
        pics.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
# background: galaxy cell (pic 35 source) blurred + darkened, portrait
im = Image.open(os.path.join(SRC, "sheet-4.webp")).convert("RGB")
W, H = im.size; cell = im.crop((2 * W // 3, 2 * H // 3, W, H))
bg = cell.resize((360, 640), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
bg = ImageEnhance.Brightness(bg).enhance(0.55)
bg.save(os.path.join(OUT, "bg.jpg"), quality=60, optimize=True)
buf = io.BytesIO(); bg.save(buf, "JPEG", quality=60, optimize=True)
bg_uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
with open(os.path.join(ROOT, "art-data.js"), "w") as f:
    f.write("const PIC_ART=" + json.dumps(pics) + ";\n")
    f.write("const BG_ART=" + json.dumps(bg_uri) + ";\n")
total = sum(len(p) for p in pics) + len(bg_uri)
print(f"36 pics + bg, embedded bytes={total} ({total/1024:.0f}KB)")
for i, p in enumerate(pics):
    print(i, len(p) // 1024, "KB")
