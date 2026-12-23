#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
import json

build = Path(__file__).resolve().parent
out = build.parent
data = json.loads((out / "数据" / "review_data.json").read_text(encoding="utf-8"))
tpl = (build / "index.template.tpl").read_text(encoding="utf-8")
html = tpl.replace("__REVIEW_DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(out / "index.html").write_text(html, encoding="utf-8")
print("wrote index.html", len(html))
