# -*- coding: utf-8 -*-
"""把首页封面内嵌为 data URI（只动包内副本）。

封面是整本书的门面，一旦机型对 file:///android_asset/ 的图片路径挑剔，掉的就是它。
内嵌后不依赖任何文件路径，断网、改名都不影响。主图 99 张仍走文件（体积原因）。

用法：python3 scripts/apk_inline_cover.py <assets 目录>
"""
import base64
import os
import re
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "dist/apk-tangshi/app/src/main/assets"
page = os.path.join(root, "index.html")
s = open(page, encoding="utf-8").read()

m = re.search(r'<img src="(fig/[^"]+)" alt="([^"]*封面[^"]*)"', s)
if not m:
    sys.exit("未找到封面 img")

src, alt = m.group(1), m.group(2)
path = os.path.join(root, src)
b64 = base64.b64encode(open(path, "rb").read()).decode()
ext = os.path.splitext(src)[1].lower()
mime = "image/png" if ext == ".png" else "image/jpeg"

s = s[:m.start()] + f'<img src="data:{mime};base64,{b64}" alt="{alt}"' + s[m.end():]
open(page, "w", encoding="utf-8").write(s)
print(f"cover inlined: {src} → {len(b64)//1024} KB base64")