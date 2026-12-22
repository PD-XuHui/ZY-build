# -*- coding: utf-8 -*-
"""Make one A3 landscape PDF page from the 2x-rendered 人货场 framework."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "_build" / "framework_2x.png"
OUT = HERE / "零外品牌-人货场工作SOP_v0.1_框架.pdf"
PW, PH = 2481, 1754  # A3 landscape @ 150dpi
BG = (250, 247, 240)

img = Image.open(SRC).convert("RGB")
scale = min((PW - 120) / img.width, (PH - 110) / img.height)
img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
page = Image.new("RGB", (PW, PH), BG)
page.paste(img, ((PW - img.width) // 2, (PH - img.height) // 2))
page.save(OUT, "PDF", save_all=True, resolution=150.0)
print("wrote", OUT, OUT.stat().st_size)
