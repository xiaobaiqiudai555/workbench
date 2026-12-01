# -*- coding: utf-8 -*-
"""生成工作台 App 图标（PWA / APK 共用）：青绿底 + 白色「台」。"""
from PIL import Image, ImageDraw, ImageFont

TEAL = (14, 165, 164)
WHITE = (255, 255, 255)
FONT = r"C:\Windows\Fonts\msyhbd.ttc"


def icon(size, maskable=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = 0 if maskable else int(size * 0.04)
    radius = int(size * 0.22)
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=TEAL)
    # 轻微深色底纹，增加层次
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, outline=(11, 140, 139), width=max(1, int(size * 0.02)))
    f = ImageFont.truetype(FONT, int(size * (0.50 if maskable else 0.56)))
    txt = "台"
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (size - tw) / 2 - bb[0]
    y = (size - th) / 2 - bb[1] - size * 0.01
    d.text((x, y), txt, font=f, fill=WHITE)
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
