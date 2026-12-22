# -*- coding: utf-8 -*-
"""Make a four-page A3 landscape preview PDF from the four cockpit screenshots."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SHOTS = HERE / "预览"
OUT = HERE / "零外品牌-创始人IP成长驾驶舱_v1.0.pdf"

# A3 landscape @ 150 dpi
PW, PH = 2481, 1754
BG = (250, 247, 240)
PAD_X, PAD_Y = 70, 55

shots = [
    ("01-成长坐标.png", "01 / 04 · 成长坐标"),
    ("02-增长引擎.png", "02 / 04 · 增长引擎"),
    ("03-数据缺口.png", "03 / 04 · 数据缺口"),
    ("04-本周动作.png", "04 / 04 · 本周动作"),
]
pages = []
for filename, _ in shots:
    img = Image.open(SHOTS / filename).convert("RGB")
    page = Image.new("RGB", (PW, PH), BG)
    # uniformish fit: use 1.08x on every page for consistent type size; upscale is acceptable at 150dpi
    scale = 1.08
    new_w, new_h = round(img.width * scale), round(img.height * scale)
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    x = (PW - new_w) // 2
    y = PAD_Y
    page.paste(img, (x, y))
    pages.append(page)

pages[0].save(OUT, "PDF", save_all=True, append_images=pages[1:], resolution=150.0)
print("wrote", OUT, OUT.stat().st_size)
