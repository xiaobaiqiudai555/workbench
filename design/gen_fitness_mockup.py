# -*- coding: utf-8 -*-
"""健身模块 · 效果图（健身记录页 + AI 分析页）"""
from PIL import Image, ImageDraw, ImageFont

S = 2
WHITE = (255, 255, 255)
BG = (245, 247, 250)
INK = (30, 36, 48)
SUB = (100, 116, 139)
MUTED = (148, 163, 184)
LINE = (238, 242, 246)
TEAL = (14, 165, 164)
TEAL_DEEP = (11, 127, 126)
MINT = (230, 246, 244)
GREEN = (22, 163, 74)
ORANGE = (245, 158, 11)

F_CN = r"C:\Windows\Fonts\msyh.ttc"
F_CNB = r"C:\Windows\Fonts\msyhbd.ttc"
F_EN = r"C:\Windows\Fonts\segoeui.ttf"
F_ENB = r"C:\Windows\Fonts\segoeuib.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([int(v * S) for v in box], radius=int(r * S), fill=fill, outline=outline, width=max(1, int(width * S)))


def text(d, xy, s, f, fill=INK, anchor="la"):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, anchor=anchor)


def tw(d, s, f):
    return d.textlength(s, font=f) / S


def bar(d, x, y, w, h, pct, color=TEAL):
    rr(d, (x, y, x + w, y + h), h / 2, fill=(237, 241, 245))
    if pct > 0:
        rr(d, (x, y, x + max(h, w * pct / 100), y + h), h / 2, fill=color)


def card(d, x, y, w, h, r=16):
    rr(d, (x, y, x + w, y + h), r, fill=WHITE, outline=(242, 245, 248), width=1)


def phone(d, x, y):
    rr(d, (x, y, x + 390, y + 844), 28, fill=WHITE, outline=(225, 231, 238), width=2)
    rr(d, (x + 2, y + 2, x + 388, y + 842), 26, fill=BG)
    text(d, (x + 22, y + 14), "19:53", font(F_ENB, 12), SUB)
    for i in range(3):
        rr(d, (x + 344 + i * 5, y + 15, x + 347 + i * 5, y + 25 - i * 2), 1, fill=(120, 130, 145))
    rr(d, (x + 362, y + 14, x + 374, y + 24), 2, fill=(120, 130, 145))
    rr(d, (x + 375, y + 18, x + 377, y + 22), 1, fill=(120, 130, 145))


def wrap(d, s, f, maxw):
    lines, cur = [], ""
    for ch in s:
        if tw(d, cur + ch, f) > maxw and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def screen_record(d, x, y):
    phone(d, x, y)
    f_h1 = font(F_CNB, 25)
    f_h2 = font(F_CNB, 15)
    f_t = font(F_CN, 13)
    f_s = font(F_CN, 11)
    f_en = font(F_EN, 12)

    text(d, (x + 20, y + 26), "‹ 返回", font(F_CNB, 12), TEAL_DEEP)
    text(d, (x + 20, y + 58), "健身", f_h1, INK)
    text(d, (x + 20, y + 94), "2026年12月1日 周二", font(F_CN, 12), MUTED)
    w = tw(d, "连续 5 天", font(F_CNB, 11)) + 20
    rr(d, (x + 370 - w, y + 58, x + 370, y + 82), 12, fill=(255, 247, 230))
    text(d, (x + 370 - w / 2, y + 70), "连续 5 天", font(F_CNB, 11), (180, 83, 9), anchor="mm")

    # 今日训练
    card(d, x + 16, y + 116, 358, 286)
    text(d, (x + 32, y + 130), "今日训练", f_h2)
    text(d, (x + 358, y + 132), "60 分钟", f_s, MUTED, anchor="ra")
    text(d, (x + 32, y + 154), "4 个动作 · 总重量 1,840 kg", f_s, SUB)
    rows = [
        ("胸", "卧推", "60 kg × 4 组"),
        ("腿", "深蹲", "80 kg × 5 组"),
        ("背", "硬拉", "100 kg × 3 组"),
        ("肩", "推举", "20 kg × 3 组"),
    ]
    for i, (part, name, detail) in enumerate(rows):
        ry = y + 184 + i * 38
        ww = tw(d, part, font(F_CNB, 10)) + 14
        rr(d, (x + 32, ry, x + 32 + ww, ry + 20), 6, fill=MINT)
        text(d, (x + 32 + ww / 2, ry + 10), part, font(F_CNB, 10), TEAL_DEEP, anchor="mm")
        text(d, (x + 32 + ww + 10, ry + 2), name, f_t, INK)
        text(d, (x + 358, ry + 2), detail, f_s, SUB, anchor="ra")
    rr(d, (x + 32, y + 344, x + 358, y + 386), 10, fill=(251, 252, 254), outline=(216, 224, 232), width=1)
    text(d, (x + 195, y + 365), "+ 记录动作", font(F_CNB, 13), TEAL_DEEP, anchor="mm")
    text(d, (x + 32, y + 318), "训练时长", f_s, MUTED)
    text(d, (x + 358, y + 318), "60 分钟（可修改）", f_s, MUTED, anchor="ra")

    # 本周统计
    card(d, x + 16, y + 414, 358, 196)
    text(d, (x + 32, y + 428), "本周统计", f_h2)
    stats = [("训练天数", "3", "天"), ("总重量", "6,240", "kg"), ("训练时长", "180", "分钟")]
    for i, (k, v, u) in enumerate(stats):
        cx = x + 32 + i * 108
        text(d, (cx, y + 452), k, f_s, MUTED)
        text(d, (cx, y + 470), v, font(F_ENB, 20), INK)
        text(d, (cx + tw(d, v, font(F_ENB, 20)) + 4, y + 478), u, f_s, MUTED)
    parts = [("胸", 6, 60), ("背", 5, 50), ("腿", 5, 50), ("肩", 3, 30)]
    for i, (name, sets, pct) in enumerate(parts):
        py = y + 510 + i * 22
        text(d, (x + 32, py), name, f_s, SUB)
        bar(d, x + 70, py + 3, 220, 6, pct)
        text(d, (x + 358, py - 1), str(sets) + " 组", f_s, MUTED, anchor="ra")

    # AI
    card(d, x + 16, y + 622, 358, 190)
    text(d, (x + 32, y + 636), "AI 训练分析", f_h2)
    ww = tw(d, "联网", font(F_CNB, 10)) + 14
    rr(d, (x + 150, y + 638, x + 150 + ww, y + 656), 9, fill=MINT)
    text(d, (x + 150 + ww / 2, y + 647), "联网", font(F_CNB, 10), TEAL_DEEP, anchor="mm")
    lines = wrap(d, "根据最近 14 天训练，分析训练成果、部位均衡和恢复情况，并给出下周建议。", font(F_CN, 11), 300)
    for i, line in enumerate(lines):
        text(d, (x + 32, y + 668 + i * 18), line, font(F_CN, 11), SUB)
    rr(d, (x + 32, y + 744, x + 358, y + 786), 12, fill=TEAL)
    text(d, (x + 195, y + 765), "生成分析", font(F_CNB, 14), WHITE, anchor="mm")
    text(d, (x + 195, y + 796), "首次使用需填写 DeepSeek API Key，仅存本机", font(F_CN, 9), MUTED, anchor="ma")


def screen_analysis(d, x, y):
    phone(d, x, y)
    f_h1 = font(F_CNB, 25)
    f_h2 = font(F_CNB, 14)
    f_t = font(F_CN, 13)
    f_s = font(F_CN, 11)

    text(d, (x + 20, y + 26), "‹ 返回健身", font(F_CNB, 12), TEAL_DEEP)
    text(d, (x + 20, y + 58), "训练分析", f_h1, INK)
    text(d, (x + 20, y + 94), "生成于 12月1日 19:53 · 最近 14 天", font(F_CN, 11), MUTED)

    card(d, x + 16, y + 116, 358, 560)
    sections = [
        ("本周成果", [
            "本周训练 3 天，总重量 6,240 kg，比上周增加 12%。",
            "胸、背、腿都有覆盖，训练频率稳定。",
        ]),
        ("需要注意", [
            "下肢训练偏少，腿部只有 1 次；肩部动作集中在推举。",
            "卧推重量连续 3 周停在 60 kg，缺少渐进超负荷。",
        ]),
        ("下周建议", [
            "增加 1 次腿部训练，深蹲尝试 82.5 kg × 4 组。",
            "卧推下一次加 2.5 kg，或增加 1 组。",
            "同一部位间隔至少 48 小时，保证恢复。",
        ]),
    ]
    cy = y + 136
    for title, items in sections:
        text(d, (x + 36, cy), title, f_h2, TEAL_DEEP)
        cy += 26
        for item in items:
            lines = wrap(d, item, f_t, 300)
            for line in lines:
                text(d, (x + 36, cy), line, f_t, INK)
                cy += 21
            cy += 4
        cy += 8
    rr(d, (x + 36, y + 620, x + 354, y + 660), 12, fill=MINT)
    text(d, (x + 195, y + 640), "重新生成", font(F_CNB, 13), TEAL_DEEP, anchor="mm")
    text(d, (x + 195, y + 690), "分析结果只保存在本机，可随时清空", font(F_CN, 9), MUTED, anchor="ma")


def main():
    W, H = 900, 1000
    img = Image.new("RGB", (W * S, H * S), (240, 243, 247))
    d = ImageDraw.Draw(img)
    text(d, (28, 20), "健身模块 · 效果图", font(F_CNB, 26), INK)
    text(d, (28, 58), "记录页 + AI 分析页    手机 390×844，青绿主色", font(F_CN, 12), SUB)
    screen_record(d, 28, 92)
    screen_analysis(d, 470, 92)
    text(d, (28, 952), "健身记录页", font(F_CNB, 12), SUB, anchor="ma")
    text(d, (470, 952), "AI 分析页", font(F_CNB, 12), SUB, anchor="ma")
    text(d, (28, 982), "注：训练时间按分钟记录；重量 × 组数计总重量；AI 仅发送训练数据。", font(F_CN, 11), MUTED)
    img.save(r"G:\DSH-工作台\design\fitness-overview.png")
    print("saved")


if __name__ == "__main__":
    main()



