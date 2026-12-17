"""从手绘稿 design/sketch-source.png 生成 App / PWA / 关于页图片。

只保留最大的墨迹连通块（手绘主体），去掉纸纹、箭头、手写字和杂线，
再以浅蓝渐变圆角底 + 深色墨线合成图标。APK 启动图标复用 icon-1024。
"""
from pathlib import Path
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "sketch-source.png"
ICONS = ROOT / "icons"
DESIGN = ROOT / "design"

INK = (27, 35, 48)          # 墨线颜色（深蓝黑）
BG_TOP = (237, 246, 255)    # #EDF6FF
BG_BOTTOM = (212, 231, 255) # #D4E7FF


def largest_ink_component(gray: np.ndarray, thresh: int = 90) -> np.ndarray:
    """返回最大墨迹连通块的布尔掩码（8 邻域）。"""
    h, w = gray.shape
    mask = gray < thresh
    seen = np.zeros((h, w), dtype=bool)
    best = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            q = deque([(y, x)])
            seen[y, x] = True
            pts = []
            while q:
                cy, cx = q.popleft()
                pts.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
            if len(pts) > len(best):
                best = pts
    out = np.zeros((h, w), dtype=bool)
    for y, x in best:
        out[y, x] = True
    return out


def build_alpha(scale: int = 8) -> Image.Image:
    """提取主体墨迹，放大并生成抗锯齿 alpha。"""
    im = Image.open(SRC).convert("L")
    gray = np.array(im)
    comp = largest_ink_component(gray)

    ys, xs = np.where(comp)
    pad = 3
    y0, y1 = max(0, ys.min() - pad), min(gray.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(gray.shape[1], xs.max() + pad + 1)
    crop_mask = comp[y0:y1, x0:x1]
    crop_gray = gray[y0:y1, x0:x1].astype(np.float32)

    # 主体掩码外 1px 以内保留，其余（箭头/字/杂线）直接抹掉
    big = Image.fromarray(crop_gray, mode="F").resize(
        (crop_gray.shape[1] * scale, crop_gray.shape[0] * scale), Image.LANCZOS
    )
    big_arr = np.array(big)
    gate = Image.fromarray((crop_mask * 255).astype(np.uint8)).resize(
        (crop_mask.shape[1] * scale, crop_mask.shape[0] * scale), Image.BILINEAR
    )
    gate_arr = np.array(gate).astype(np.float32) / 255.0
    gate_arr = np.clip(gate_arr * 3.0, 0.0, 1.0)

    # 亮度 -> 墨迹 alpha：纸 ~110-140，墨 ~25-60
    alpha = (96.0 - big_arr) / 38.0
    alpha = np.clip(alpha, 0.0, 1.0) * gate_arr
    alpha = (alpha * 255).astype(np.uint8)
    return Image.fromarray(alpha, mode="L")


def ink_rgba(alpha: Image.Image, color=INK) -> Image.Image:
    layer = Image.new("RGBA", alpha.size, color + (0,))
    layer.putalpha(alpha)
    return layer


def gradient_bg(size: int, rounded: bool) -> Image.Image:
    grad = np.zeros((size, size, 4), dtype=np.uint8)
    for y in range(size):
        t = y / max(1, size - 1)
        grad[y, :, 0] = round(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        grad[y, :, 1] = round(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        grad[y, :, 2] = round(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        grad[y, :, 3] = 255
    bg = Image.fromarray(grad, mode="RGBA")
    if rounded:
        mask = Image.new("L", (size * 4, size * 4), 0)
        d = ImageDraw.Draw(mask)
        r = round(size * 0.22 * 4)
        d.rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=r, fill=255)
        mask = mask.resize((size, size), Image.LANCZOS)
        bg.putalpha(mask)
    return bg


def make_icon(ink: Image.Image, size: int, *, rounded: bool, content_width: float, circle: bool) -> Image.Image:
    bg = gradient_bg(size, rounded)
    if circle:
        disc = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(disc)
        rr = round(size * 0.42 * 4)
        cx = size * 2
        d.ellipse([cx - rr, cx - rr, cx + rr, cx + rr], fill=(255, 255, 255, 110))
        bg = Image.alpha_composite(bg, disc.resize((size, size), Image.LANCZOS))

    target_w = round(size * content_width)
    scale = target_w / ink.width
    target_h = round(ink.height * scale)
    art = ink.resize((target_w, target_h), Image.LANCZOS)
    out = bg.copy()
    out.alpha_composite(art, ((size - target_w) // 2, (size - target_h) // 2))
    return out


def main():
    alpha = build_alpha()
    ink = ink_rgba(alpha)
    # 记录主体裁切尺寸，便于预览
    print("ink size:", ink.size)

    icon = make_icon(ink, 1024, rounded=True, content_width=0.74, circle=True)
    icon.save(ICONS / "icon-1024.png")
    icon.resize((512, 512), Image.LANCZOS).save(ICONS / "icon-512.png")
    icon.resize((192, 192), Image.LANCZOS).save(ICONS / "icon-192.png")
    icon.resize((180, 180), Image.LANCZOS).save(ICONS / "apple-touch-icon.png")

    maskable = make_icon(ink, 1024, rounded=False, content_width=0.64, circle=True)
    maskable.resize((512, 512), Image.LANCZOS).save(ICONS / "maskable-512.png")

    # 关于页插图：透明底、只用墨线
    about = ink_rgba(alpha)
    about.save(ICONS / "mascot-sketch.png")

    # 预览图（浅灰底，方便看边）
    preview = Image.new("RGBA", (1024 + 512 + 36 + 40, 1024 + 40), (233, 239, 246, 255))
    preview.alpha_composite(icon, (20, 20))
    preview.alpha_composite(maskable.resize((512, 512), Image.LANCZOS), (1024 + 36, 20))
    preview.save(DESIGN / "sketch-icon-preview.png")
    print("icons written")


if __name__ == "__main__":
    main()
