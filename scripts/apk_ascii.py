# -*- coding: utf-8 -*-
"""APK 资产名 ASCII 化（只动包内副本，站点仍用中文名）。

原因：WebView 从 file:///android_asset/ 读中文文件名的图，在部分机型/OEM WebView 上
会静默失败（页面上只剩 alt 文字）。站内 HTML 引用随之改写为 ASCII 名，包内不再出现非 ASCII 路径。

用法：python3 scripts/apk_ascii.py <assets 目录>
"""
import hashlib
import os
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "dist/apk-tangshi/app/src/main/assets"
fig = os.path.join(root, "fig")

mapping = {}
for name in sorted(os.listdir(fig)):
    if name.isascii():
        continue
    stem, ext = os.path.splitext(name)
    new = "f" + hashlib.md5(name.encode("utf-8")).hexdigest()[:10] + ext.lower()
    mapping[name] = new
    os.rename(os.path.join(fig, name), os.path.join(fig, new))

pages = [p for p in os.listdir(root) if p.endswith(".html")]
total = 0
for p in pages:
    path = os.path.join(root, p)
    s = open(path, encoding="utf-8").read()
    orig = s
    for old, new in mapping.items():
        s = s.replace("fig/" + old, "fig/" + new)
    if s != orig:
        open(path, "w", encoding="utf-8").write(s)
        total += 1

left = [n for n in os.listdir(fig) if not n.isascii()]
print(f"renamed {len(mapping)} files, rewrote {total} pages, leftover non-ascii: {len(left)}")