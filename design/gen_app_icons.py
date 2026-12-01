# -*- coding: utf-8 -*-
"""生成「肥鱼工作台」App 图标：青绿底 + 圆滚滚的大肥鱼。"""
from PIL import Image, ImageDraw, ImageFont

TEAL_TOP = (22, 184, 182)
TEAL_BOTTOM = (10, 138, 137)
CREAM = (255, 244, 214)
CREAM_DARK = (255, 226, 166)
INK = (8, 74, 73)
PINK = (246, 156, 160)
WHITE = (255, 255, 255)


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def icon(size, maskable=False):
    s = size * 4
    img = Image.new("RGB", (s, s), TEAL_BOTTOM)
    d = ImageDraw.Draw(img)

    # 青绿渐变底
    for y in range(s):
        t = y / max(1, s - 1)
        c = tuple(int(TEAL_TOP[i] * (1 - t) + TEAL_BOTTOM[i] * t) for i in range(3))
        d.line([(0, y), (s, y)], fill=c + (255,))

    # 背景大圆，增加层次
    d.ellipse([s * 0.05, s * 0.02, s * 1.05, s * 1.02], fill=(28, 194, 191))

    # 鱼尾
    d.polygon([(s * 0.64, s * 0.54), (s * 0.86, s * 0.40), (s * 0.86, s * 0.72)], fill=CREAM_DARK)
    # 背鳍 / 腹鳍
    d.polygon([(s * 0.42, s * 0.39), (s * 0.51, s * 0.25), (s * 0.58, s * 0.40)], fill=CREAM_DARK)
    d.polygon([(s * 0.44, s * 0.76), (s * 0.50, s * 0.87), (s * 0.57, s * 0.76)], fill=CREAM_DARK)

    # 圆滚滚的身体
    d.ellipse([s * 0.14, s * 0.31, s * 0.70, s * 0.79], fill=CREAM)
    # 肚皮
    d.ellipse([s * 0.22, s * 0.52, s * 0.65, s * 0.77], fill=(255, 250, 235, 255))

    # 鳃线
    d.arc([s * 0.46, s * 0.38, s * 0.60, s * 0.70], start=250, end=110, fill=(242, 210, 150, 255), width=max(2, int(s * 0.008)))

    # 眼睛
    ex, ey, er = s * 0.33, s * 0.50, s * 0.035
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=INK)
    d.ellipse([ex - er * 0.38, ey - er * 0.55, ex + er * 0.12, ey + er * 0.02], fill=WHITE)

    # 腮红
    d.ellipse([s * 0.22, s * 0.60, s * 0.30, s * 0.67], fill=PINK)

    # 嘴巴：小微笑
    d.arc([s * 0.26, s * 0.55, s * 0.36, s * 0.65], start=15, end=150, fill=INK, width=max(2, int(s * 0.010)))

    # 泡泡
    d.ellipse([s * 0.74, s * 0.26, s * 0.79, s * 0.31], fill=(225, 252, 250))
    d.ellipse([s * 0.80, s * 0.20, s * 0.835, s * 0.235], fill=(205, 245, 243))

    img = img.convert("RGBA")
    if not maskable:
        img.putalpha(rounded_mask(s, int(s * 0.22)))
    img = img.resize((size, size), Image.LANCZOS)
    return img


def main():
    import os
    out = r"G:\DSH-工作台\icons"
    os.makedirs(out, exist_ok=True)
    for size, name in [(192, "icon-192.png"), (512, "icon-512.png"), (180, "apple-touch-icon.png")]:
        icon(size).save(os.path.join(out, name))
    icon(512, maskable=True).save(os.path.join(out, "maskable-512.png"))
    print("icons saved")


if __name__ == "__main__":
    main()

