# -*- coding: utf-8 -*-
"""
润泽说 道可道之唐诗 · 蒙学读本
吟诵谱生成器：五线谱（一字一音）+ 拼音 + 田字格，三者上下对齐。

用法：
    from yinsong_score import build
    build(title="春晓", lesson="〇〇一", phrases=[[("春","chūn","G4"),...]], out="xx.svg")

音高写法：C4 D4 E4 F4 G4 A4 B4 C5 ... A5（E4 为五线谱底线，A5 上加一线）。
生成后用 cairosvg 渲染 PNG 目检。
"""
import os

W = 1000
SP = 16            # 线距
STEP = SP / 2      # 半格
ROW_H = 330
TOP = 152
M_L, M_R = 62, 972
COL_X0, COL_DX = 222, 170

PITCH = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3, "B4": 4,
         "C5": 5, "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

CN = '"Noto Serif CJK SC","Songti SC",serif'
MUSIC = '"Noto Music"'
PYF = '"Noto Serif","DejaVu Serif",serif'


def _t(x, y, s, size, fill="#1f2328", anchor="middle", ls=2, font=CN):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-family=\'{font}\' letter-spacing="{ls}">{s}</text>')


def build(title, lesson, phrases, out, subtitle="吟 诵 谱 · 田 字 格 · 拼 音", trace=False,
          hint="一 字 一 音 ， 缓 读 缓 唱 ； 先 念 后 唱 ， 唱 熟 再 写",
          footer_right="吟 诵 谱 · 五 声 宫 调 式"):
    n = len(phrases)
    H = TOP + ROW_H * n + 86
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'width="{W}" height="{H}" role="img" aria-label="{title} 吟诵谱 田字格 拼音">',
         f'<rect width="{W}" height="{H}" fill="#f7f4ec"/>']

    o.append(_t(W / 2, 72, "　".join(title), 42, ls=16))
    o.append(_t(W / 2, 106, subtitle, 18, "#5b5f66", ls=3))
    o.append(_t(W / 2, 132, hint, 16, "#5b5f66", ls=1))
    o.append(f'<line x1="70" y1="144" x2="{W-70}" y2="144" stroke="#b9b0a0" stroke-width="1"/>')

    for r, row in enumerate(phrases):
        base = TOP + r * ROW_H
        st = base + 16
        bot = st + 4 * SP
        for i in range(5):
            o.append(f'<line x1="{M_L}" y1="{st+i*SP}" x2="{M_R}" y2="{st+i*SP}" '
                     f'stroke="#a89e8c" stroke-width="1.1"/>')
        o.append(f'<line x1="{M_L}" y1="{st}" x2="{M_L}" y2="{bot}" stroke="#8f8677" stroke-width="1.8"/>')
        o.append(f'<line x1="{M_R}" y1="{st}" x2="{M_R}" y2="{bot}" stroke="#8f8677" stroke-width="1.8"/>')
        o.append(f'<text x="{M_L+4}" y="{bot+6}" font-size="96" font-family=\'{MUSIC}\' fill="#1f2328">\U0001D11E</text>')

        for i, (ch, py, pitch) in enumerate(row):
            cx = COL_X0 + i * COL_DX
            step = PITCH[pitch]
            y = bot - step * STEP
            # 加线
            if step >= 10:
                for s in range(10, step + 1, 2):
                    yy = bot - s * STEP
                    o.append(f'<line x1="{cx-14}" y1="{yy}" x2="{cx+14}" y2="{yy}" stroke="#1f2328" stroke-width="1.4"/>')
            if step <= -2:
                for s in range(-2, step - 1, -2):
                    yy = bot - s * STEP
                    o.append(f'<line x1="{cx-14}" y1="{yy}" x2="{cx+14}" y2="{yy}" stroke="#1f2328" stroke-width="1.4"/>')
            # 符头
            o.append(f'<ellipse cx="{cx}" cy="{y:.1f}" rx="7.2" ry="5" fill="#1f2328" '
                     f'transform="rotate(-22 {cx} {y:.1f})"/>')
            # 符干
            if step >= 4:
                o.append(f'<line x1="{cx-6.6}" y1="{y:.1f}" x2="{cx-6.6}" y2="{y+44:.1f}" '
                         f'stroke="#1f2328" stroke-width="1.6"/>')
            else:
                o.append(f'<line x1="{cx+6.6}" y1="{y:.1f}" x2="{cx+6.6}" y2="{y-44:.1f}" '
                         f'stroke="#1f2328" stroke-width="1.6"/>')
            # 拼音
            o.append(f'<text x="{cx}" y="{base+134}" font-size="21" fill="#4a4f57" '
                     f'text-anchor="middle" font-family=\'{PYF}\'>{py}</text>')
            # 田字格
            bx, by = cx - 64, base + 152
            o.append(f'<rect x="{bx}" y="{by}" width="128" height="128" fill="none" stroke="#c4baa6" stroke-width="1.2"/>')
            o.append(f'<line x1="{cx}" y1="{by+3}" x2="{cx}" y2="{by+125}" stroke="#cfc6b4" stroke-width="1" stroke-dasharray="6 5"/>')
            o.append(f'<line x1="{bx+3}" y1="{by+64}" x2="{bx+125}" y2="{by+64}" stroke="#cfc6b4" stroke-width="1" stroke-dasharray="6 5"/>')
            o.append(_t(cx, by + 97, ch, 76, "#ddd4c2" if trace else "#1f2328", ls=0))

    o.append(f'<line x1="70" y1="{H-62}" x2="{W-70}" y2="{H-62}" stroke="#b9b0a0" stroke-width="1"/>')
    o.append(_t(70, H - 32, f"润 泽 说 · 道 可 道 之 唐 诗 · 第 {lesson} 课 · {title}", 15, "#5b5f66", "start", 1))
    o.append(_t(W - 70, H - 32, footer_right, 15, "#5b5f66", "end", 1))
    o.append('</svg>')

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(o))
    return out


if __name__ == "__main__":
    phrases = [
        [("春", "chūn", "G4"), ("眠", "mián", "E5"), ("不", "bù", "D5"), ("觉", "jué", "C5"), ("晓", "xiǎo", "A4")],
        [("处", "chù", "C5"), ("处", "chù", "D5"), ("闻", "wén", "E5"), ("啼", "tí", "D5"), ("鸟", "niǎo", "C5")],
        [("夜", "yè", "A4"), ("来", "lái", "G4"), ("风", "fēng", "E5"), ("雨", "yǔ", "D5"), ("声", "shēng", "C5")],
        [("花", "huā", "D5"), ("落", "luò", "C5"), ("知", "zhī", "A4"), ("多", "duō", "G4"), ("少", "shǎo", "E4")],
    ]
    print(build("春晓", "〇〇一", phrases, "图/春晓-吟诵谱样张.svg"))