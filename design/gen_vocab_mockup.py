# -*- coding: utf-8 -*-
"""单词模块 · 界面效果图（手机三屏：首页 / 学习卡片 / 计划设置）"""
from PIL import Image, ImageDraw, ImageFont

S = 2
WHITE = (255, 255, 255)
BG = (245, 247, 250)
CARD = (255, 255, 255)
INK = (30, 36, 48)
SUB = (100, 116, 139)
MUTED = (148, 163, 184)
LINE = (238, 242, 246)
TEAL = (14, 165, 164)
TEAL_DEEP = (11, 127, 126)
MINT = (230, 246, 244)
GREEN = (22, 163, 74)
ORANGE = (245, 158, 11)
RED = (239, 68, 68)

F_CN = r"C:\Windows\Fonts\msyh.ttc"
F_CNB = r"C:\Windows\Fonts\msyhbd.ttc"
F_EN = r"C:\Windows\Fonts\segoeui.ttf"
F_ENB = r"C:\Windows\Fonts\segoeuib.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(
        [int(box[0] * S), int(box[1] * S), int(box[2] * S), int(box[3] * S)],
        radius=int(r * S), fill=fill, outline=outline, width=max(1, int(width * S)),
    )


def text(d, xy, s, f, fill, anchor="la"):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, anchor=anchor)


def tw(d, s, f):
    return d.textlength(s, font=f) / S


def bar(d, x, y, w, h, pct, color=TEAL, track=(237, 241, 245)):
    rr(d, (x, y, x + w, y + h), h / 2, fill=track)
    if pct > 0:
        rr(d, (x, y, x + max(h, w * pct / 100), y + h), h / 2, fill=color)


def pill(d, x, y, s, f, fg, bg, h=20, padx=8):
    w = tw(d, s, f) + padx * 2
    rr(d, (x, y, x + w, y + h), h / 2, fill=bg)
    text(d, (x + w / 2, y + h / 2), s, f, fg, anchor="mm")
    return w


def card(d, x, y, w, h, r=16):
    rr(d, (x, y, x + w, y + h), r, fill=CARD, outline=(242, 245, 248), width=1)


def phone(d, x, y):
    rr(d, (x, y, x + 390, y + 844), 28, fill=WHITE, outline=(225, 231, 238), width=2)
    rr(d, (x + 2, y + 2, x + 388, y + 842), 26, fill=BG)
    # 状态栏
    text(d, (x + 22, y + 14), "19:53", font(F_ENB, 12), SUB)
    for i in range(3):
        rr(d, (x + 344 + i * 5, y + 15, x + 347 + i * 5, y + 25 - i * 2), 1, fill=(120, 130, 145))
    rr(d, (x + 362, y + 14, x + 374, y + 24), 2, fill=(120, 130, 145))
    rr(d, (x + 375, y + 18, x + 377, y + 22), 1, fill=(120, 130, 145))


def tabbar(d, x, y, active):
    rr(d, (x + 2, y + 774, x + 388, y + 842), 0, fill=WHITE)
    d.line([(x + 2) * S, (y + 774) * S, (x + 388) * S, (y + 774) * S], fill=LINE, width=1 * S)
    items = [("今日", "sun"), ("单词", "book"), ("周矩阵", "grid"), ("统计", "chart")]
    for i, (label, icon) in enumerate(items):
        cx = x + 390 / 8 * (2 * i + 1)
        col = TEAL_DEEP if label == active else MUTED
        if icon == "sun":
            d.ellipse([(cx - 7) * S, (y + 793) * S, (cx + 7) * S, (y + 807) * S], outline=col, width=2 * S)
        elif icon == "book":
            rr(d, (cx - 9, y + 793, cx + 9, y + 808), 3, outline=col, width=2)
            d.line([(cx - 4) * S, (y + 797) * S, (cx + 4) * S, (y + 797) * S], fill=col, width=1 * S)
        elif icon == "grid":
            rr(d, (cx - 9, y + 793, cx + 9, y + 808), 3, outline=col, width=2)
            d.line([(cx - 9) * S, (y + 800) * S, (cx + 9) * S, (y + 800) * S], fill=col, width=1 * S)
        else:
            d.line([(cx - 8) * S, (y + 808) * S, (cx - 8) * S, (y + 800) * S], fill=col, width=2 * S)
            d.line([(cx) * S, (y + 808) * S, (cx) * S, (y + 795) * S], fill=col, width=2 * S)
            d.line([(cx + 8) * S, (y + 808) * S, (cx + 8) * S, (y + 798) * S], fill=col, width=2 * S)
        text(d, (cx, y + 818), label, font(F_CN, 10), col, anchor="mt")


def screen_today(img, d, x, y):
    phone(d, x, y)
    f_h1 = font(F_CNB, 25)
    f_h2 = font(F_CNB, 15)
    f_t = font(F_CN, 13)
    f_s = font(F_CN, 11)
    f_num = font(F_ENB, 15)

    text(d, (x + 20, y + 44), "背单词", f_h1, INK)
    text(d, (x + 20, y + 80), "2026年12月1日 周二", font(F_CN, 12), MUTED)
    w = pill(d, x + 305, y + 48, "连续 12 天", font(F_CNB, 11), (180, 83, 9), (255, 247, 230), h=24, padx=10)

    # 今日计划
    card(d, x + 16, y + 112, 358, 152)
    text(d, (x + 32, y + 128), "今日计划", f_h2, INK)
    text(d, (x + 358, y + 130), "每日新词 20", f_s, MUTED, anchor="ra")
    text(d, (x + 32, y + 154), "新词", f_t, SUB)
    text(d, (x + 190, y + 154), "20 / 20", f_num, GREEN, anchor="ma")
    bar(d, x + 32, y + 176, 300, 6, 100, GREEN)
    text(d, (x + 32, y + 194), "随机复习", f_t, SUB)
    text(d, (x + 190, y + 194), "2 次 · 36 词", font(F_CNB, 12), TEAL_DEEP, anchor="ma")
    bar(d, x + 32, y + 214, 300, 6, 60, TEAL)
    text(d, (x + 32, y + 232), "今日已复习 2 次，可继续再来", f_s, MUTED)
    pill(d, x + 276, y + 230, "+1 次", font(F_CNB, 10), TEAL_DEEP, MINT, h=18, padx=8)

    # 总进度 + 词库
    card(d, x + 16, y + 276, 358, 236)
    text(d, (x + 32, y + 290), "词库进度", f_h2, INK)
    text(d, (x + 358, y + 292), "已学 2,340 / 15,000", f_s, MUTED, anchor="ra")
    bar(d, x + 32, y + 316, 326, 8, 16)
    rows = [
        ("四级", "1,200 / 4,500", 27),
        ("六级", "600 / 5,500", 11),
        ("雅思", "300 / 8,000", 4),
        ("工业", "240 / 1,200", 20),
    ]
    for i, (name, ratio, pct) in enumerate(rows):
        ry = y + 338 + i * 42
        text(d, (x + 32, ry + 2), name, f_t, INK)
        text(d, (x + 90, ry + 4), ratio, f_s, MUTED)
        bar(d, x + 180, ry + 7, 110, 6, pct, TEAL if i != 3 else (13, 148, 136))
        text(d, (x + 358, ry + 1), f"{pct}%", font(F_ENB, 11), SUB, anchor="ra")

    # 操作按钮
    rr(d, (x + 16, y + 528, x + 16 + 358, y + 576), 14, fill=TEAL)
    text(d, (x + 195, y + 552), "学习今日新词", font(F_CNB, 15), WHITE, anchor="mm")
    rr(d, (x + 16, y + 586, x + 16 + 358, y + 634), 14, fill=MINT)
    text(d, (x + 195, y + 610), "随机复习  ·  20 词", font(F_CNB, 15), TEAL_DEEP, anchor="mm")

    # 设置行
    card(d, x + 16, y + 648, 358, 70, r=14)
    text(d, (x + 32, y + 662), "每次复习数量", f_t, SUB)
    text(d, (x + 32, y + 684), "20 词（可调）", font(F_CNB, 13), INK)
    text(d, (x + 358, y + 672), "修改 ›", font(F_CNB, 12), TEAL_DEEP, anchor="ra")

    tabbar(d, x, y, "单词")


def screen_card(img, d, x, y):
    phone(d, x, y)
    f_h = font(F_CNB, 15)
    f_word = font(F_ENB, 38)
    f_phon = font(F_EN, 14)
    f_def = font(F_CN, 16)
    f_col = font(F_EN, 13)
    f_colc = font(F_CN, 12)

    # 顶栏
    text(d, (x + 20, y + 28), "‹ 返回", font(F_CNB, 12), TEAL_DEEP)
    text(d, (x + 195, y + 28), "复习 · 3 / 20", font(F_CNB, 12), SUB, anchor="ma")
    text(d, (x + 370, y + 28), "×", font(F_ENB, 20), MUTED, anchor="ma")
    bar(d, x + 16, y + 56, 358, 5, 15)

    # 卡片
    card(d, x + 16, y + 76, 358, 500, r=18)
    pill(d, x + 36, y + 96, "工业场景", font(F_CNB, 10), (11, 95, 94), MINT, h=20, padx=9)
    text(d, (x + 36, y + 130), "maintenance", f_word, INK)
    text(d, (x + 38, y + 184), "/ˈmeɪntənəns/", f_phon, MUTED)
    d.line([(x + 36) * S, (y + 214) * S, (x + 354) * S, (y + 214) * S], fill=LINE, width=1 * S)
    text(d, (x + 36, y + 228), "n. 维护；保养；维修", f_def, INK)
    text(d, (x + 36, y + 262), "常用搭配", font(F_CNB, 11), MUTED)
    pairs = [
        ("routine maintenance", "例行维护"),
        ("predictive maintenance", "预测性维护"),
        ("scheduled maintenance", "定期检修"),
    ]
    for i, (en, cn) in enumerate(pairs):
        py = y + 286 + i * 34
        text(d, (x + 36, py), en, f_col, TEAL_DEEP)
        text(d, (x + 240, py), cn, f_colc, SUB)
    d.line([(x + 36) * S, (y + 400) * S, (x + 354) * S, (y + 400) * S], fill=LINE, width=1 * S)
    text(d, (x + 36, y + 414), "The machine requires routine maintenance.", font(F_EN, 12), SUB)
    text(d, (x + 36, y + 438), "这台机器需要例行维护。", font(F_CN, 11), MUTED)
    text(d, (x + 36, y + 470), "今日第 2 次复习 · 随时可以再来", font(F_CN, 11), MUTED)

    # 评分按钮
    for i, (label, sub, col) in enumerate([
        ("不认识", "0 天后", RED), ("模糊", "1 天后", ORANGE), ("认识", "4 天后", GREEN),
    ]):
        bx = x + 16 + i * 124
        if i == 2:
            rr(d, (bx, y + 596, bx + 110, y + 656), 14, fill=GREEN)
            text(d, (bx + 55, y + 618), label, font(F_CNB, 15), WHITE, anchor="ma")
            text(d, (bx + 55, y + 638), sub, font(F_CN, 10), (220, 252, 231), anchor="ma")
        else:
            rr(d, (bx + 6, y + 596, bx + 104, y + 656), 14, outline=col, width=1.5)
            text(d, (bx + 55, y + 618), label, font(F_CNB, 15), col, anchor="ma")
            text(d, (bx + 55, y + 638), sub, font(F_CN, 10), MUTED, anchor="ma")

    text(d, (x + 195, y + 690), "连对 3 次后间隔拉长，随机复习会再抽到它", font(F_CN, 10), MUTED, anchor="ma")
    tabbar(d, x, y, "单词")


def screen_settings(img, d, x, y):
    phone(d, x, y)
    f_h1 = font(F_CNB, 25)
    f_h2 = font(F_CNB, 15)
    f_t = font(F_CN, 13)
    f_s = font(F_CN, 11)
    f_num = font(F_ENB, 18)

    text(d, (x + 20, y + 44), "学习计划", f_h1, INK)
    text(d, (x + 20, y + 80), "调完随时生效，不用重启", font(F_CN, 12), MUTED)

    # 每日新词
    card(d, x + 16, y + 112, 358, 120)
    text(d, (x + 32, y + 126), "每日新词数量", f_h2, INK)
    text(d, (x + 32, y + 152), "5 – 100 个", f_s, MUTED)
    text(d, (x + 300, y + 148), "20", font(F_ENB, 30), TEAL_DEEP, anchor="ma")
    bar(d, x + 32, y + 196, 262, 6, 16)
    d.ellipse([(x + 32 + 262 * 0.16 - 8) * S, (y + 194) * S, (x + 32 + 262 * 0.16 + 8) * S, (y + 206) * S], fill=TEAL, outline=WHITE, width=2 * S)
    text(d, (x + 310, y + 190), "个", f_t, SUB)

    # 每次复习
    card(d, x + 16, y + 244, 358, 120)
    text(d, (x + 32, y + 258), "每次随机复习数量", f_h2, INK)
    text(d, (x + 32, y + 284), "10 – 100 个", f_s, MUTED)
    text(d, (x + 300, y + 280), "20", font(F_ENB, 30), TEAL_DEEP, anchor="ma")
    bar(d, x + 32, y + 328, 262, 6, 16)
    d.ellipse([(x + 32 + 262 * 0.16 - 8) * S, (y + 326) * S, (x + 32 + 262 * 0.16 + 8) * S, (y + 338) * S], fill=TEAL, outline=WHITE, width=2 * S)
    text(d, (x + 310, y + 322), "词", f_t, SUB)

    # 复习节奏
    card(d, x + 16, y + 376, 358, 110)
    text(d, (x + 32, y + 390), "一天复习次数", f_h2, INK)
    text(d, (x + 32, y + 412), "复习完计划后还能无限次随机抽背", f_s, MUTED)
    opts = [("不限次数", True), ("每天 1 次", False), ("关闭复习", False)]
    ox = x + 32
    for label, active in opts:
        w = pill(d, ox, y + 436, label, font(F_CNB, 11), WHITE if active else SUB, TEAL if active else (241, 245, 249), h=26, padx=12) if active else 0
        if not active:
            w = tw(d, label, font(F_CNB, 11)) + 24
            rr(d, (ox, y + 436, ox + w, y + 462), 13, fill=(241, 245, 249))
            text(d, (ox + w / 2, y + 449), label, font(F_CNB, 11), SUB, anchor="mm")
        ox += w + 10

    # 词库开关
    card(d, x + 16, y + 498, 358, 208)
    text(d, (x + 32, y + 512), "参与学习的词库", f_h2, INK)
    text(d, (x + 358, y + 514), "全部开启", f_s, MUTED, anchor="ra")
    banks = [("CET-4 四级", "≈4,500 词", True), ("CET-6 六级", "≈5,500 词", True),
             ("IELTS 雅思", "≈8,000 词", True), ("工业场景", "1,200+ 词", True)]
    for i, (name, cnt, on) in enumerate(banks):
        by = y + 538 + i * 40
        text(d, (x + 32, by), name, f_t, INK)
        text(d, (x + 150, by + 2), cnt, f_s, MUTED)
        rr(d, (x + 300, by, x + 340, by + 20), 10, fill=TEAL if on else (226, 232, 240))
        cx = x + 330 if on else x + 310
        d.ellipse([(cx - 8) * S, (by + 2) * S, (cx + 8) * S, (by + 18) * S], fill=WHITE)

    rr(d, (x + 16, y + 720, x + 374, y + 768), 14, fill=TEAL)
    text(d, (x + 195, y + 744), "保存设置", font(F_CNB, 15), WHITE, anchor="mm")
    tabbar(d, x, y, "单词")


def main():
    W, H = 1290, 930
    img = Image.new("RGB", (W * S, H * S), (240, 243, 247))
    d = ImageDraw.Draw(img)

    text(d, (28, 22), "单词模块 · 界面效果图", font(F_CNB, 26), INK)
    text(d, (28, 62), "三屏：单词首页 / 学习卡片 / 学习计划    手机 390×844，青绿主色", font(F_CN, 12), SUB)

    xs = [28, 450, 872]
    screen_today(img, d, xs[0], 92)
    screen_card(img, d, xs[1], 92)
    screen_settings(img, d, xs[2], 92)

    labels = ["单词首页", "学习卡片（新学 / 随机复习）", "学习计划"]
    for x, label in zip(xs, labels):
        text(d, (x + 195, 948), label, font(F_CNB, 14), SUB, anchor="ma")

    text(d, (28, 986), "注：词库数量为示意，最终以导入去重后的真实词表为准；工业词条带常用搭配。", font(F_CN, 11), MUTED)

    img.save(r"G:\DSH-工作台\design\vocab-overview.png")
    for name, fn in [("vocab-today.png", screen_today), ("vocab-card.png", screen_card), ("vocab-settings.png", screen_settings)]:
        one = Image.new("RGB", (430 * S, 900 * S), (240, 243, 247))
        dd = ImageDraw.Draw(one)
        fn(one, dd, 20, 20)
        one.save(r"G:\DSH-工作台\design\screens" + "\\" + name)
    print("saved")


if __name__ == "__main__":
    main()
