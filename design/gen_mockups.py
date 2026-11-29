# -*- coding: utf-8 -*-
"""个人工作台 · 界面效果图生成器
三个手机页面（今日/周矩阵/统计）+ 一个电脑端布局 + 总览拼图。
风格：简洁清爽，浅色底、白色圆角卡片、青绿主色。
"""
from PIL import Image, ImageDraw, ImageFont
import os

SCALE = 2
PW, PH = 390, 844
W, H = int(PW * SCALE), int(PH * SCALE)

BG      = (245, 247, 250)
CARD    = (255, 255, 255)
INK     = (30, 36, 48)
SUB     = (100, 116, 139)
MUTED   = (148, 163, 184)
LINE    = (232, 236, 241)
PRIMARY = (14, 165, 164)      # 青绿
PRIMSFT = (230, 247, 246)
GREEN   = (22, 163, 74)
GREENSF = (230, 250, 240)
AMBER   = (245, 158, 11)
AMBERSF = (255, 247, 224)
RED     = (239, 68, 68)

BASE = r"C:\Windows\Fonts"
FONTS = {}

def F(size, bold=False):
    key = (size, bold)
    if key not in FONTS:
        path = os.path.join(BASE, "msyhbd.ttc" if bold else "msyh.ttc")
        FONTS[key] = ImageFont.truetype(path, int(size * SCALE))
    return FONTS[key]

def wrap(txt, font, maxw):
    lines, cur = [], ""
    for ch in txt:
        if font.getlength(cur + ch) / SCALE > maxw:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


class S:
    def __init__(self, w=PW, h=PH):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (int(w * SCALE), int(h * SCALE)), BG)
        self.d = ImageDraw.Draw(self.img)

    def _c(self, v):
        return v * SCALE

    def rect(self, xy, r=12, fill=None, outline=None, width=1):
        w = int(width * SCALE) if outline else 1
        self.d.rounded_rectangle(
            [self._c(xy[0]), self._c(xy[1]), self._c(xy[2]), self._c(xy[3])],
            radius=self._c(r), fill=fill, outline=outline, width=w)

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        w = int(width * SCALE) if outline else 1
        self.d.ellipse(
            [self._c(cx - r), self._c(cy - r), self._c(cx + r), self._c(cy + r)],
            fill=fill, outline=outline, width=w)

    def line(self, xy, fill=LINE, width=1):
        self.d.line(
            [self._c(xy[0]), self._c(xy[1]), self._c(xy[2]), self._c(xy[3])],
            fill=fill, width=max(1, int(width * SCALE)))

    def polyline(self, pts, fill=INK, width=2):
        self.d.line([(self._c(x), self._c(y)) for x, y in pts],
                    fill=fill, width=int(width * SCALE), joint="curve")

    def arc(self, cx, cy, r, a1, a2, color=PRIMARY, width=3):
        self.d.arc(
            [self._c(cx - r), self._c(cy - r), self._c(cx + r), self._c(cy + r)],
            start=a1, end=a2, fill=color, width=int(width * SCALE))

    def tw(self, txt, size, bold=False):
        return F(size, bold).getlength(txt) / SCALE

    def text(self, xy, txt, size=12, color=INK, bold=False, anchor="la"):
        self.d.text((self._c(xy[0]), self._c(xy[1])), txt,
                    font=F(size, bold), fill=color, anchor=anchor)

    def chip(self, x, yc, label, fg, bg, size=10, padx=8, h=19):
        w = self.tw(label, size, True) + padx * 2
        self.rect((x, yc - h / 2, x + w, yc + h / 2), r=h / 2, fill=bg)
        self.text((x + padx, yc), label, size=size, color=fg, bold=True, anchor="lm")
        return x + w

    def chip_c(self, cx, yc, label, fg, bg, size=10, padx=8, h=19):
        w = self.tw(label, size, True) + padx * 2
        self.rect((cx - w / 2, yc - h / 2, cx + w / 2, yc + h / 2), r=h / 2, fill=bg)
        self.text((cx, yc), label, size=size, color=fg, bold=True, anchor="mm")

    def bar(self, x, y, w, pct, h=7, fg=PRIMARY, bg=LINE):
        self.rect((x, y, x + w, y + h), r=h / 2, fill=bg)
        if pct > 0:
            self.rect((x, y, x + w * pct, y + h), r=h / 2, fill=fg)

    # ---------- 状态栏 ----------
    def status(self):
        self.text((22, 14), "8:12", 13, INK, True)
        for i, hgt in enumerate([3, 5, 7, 9]):
            x = 316 + i * 5
            self.rect((x, 28 - hgt, x + 3, 28), r=1, fill=INK if i == 3 else (60, 66, 80))
        for r in (3.5, 6, 8.5):
            self.arc(344, 26, r, 225, 315, color=INK, width=1.4)
        self.circle(344, 27, 1.1, fill=INK)
        self.rect((352, 19, 372, 30), r=3, outline=INK, width=1.2)
        self.rect((355, 22, 369, 28), r=1.4, fill=GREEN)
        self.rect((372, 23, 374, 27), r=1, fill=INK)

    # ---------- 底部导航（3 tab） ----------
    def nav(self, active):
        self.rect((0, 770, 390, 844), r=0, fill=CARD)
        self.line((0, 770, 390, 770), LINE, 1)
        tabs = [("today", "今日"), ("week", "周矩阵"), ("stats", "统计")]
        for i, (ic, label) in enumerate(tabs):
            cx = 65 + i * 130
            col = PRIMARY if i == active else MUTED
            self.icon(ic, cx, 792, col)
            self.text((cx, 816), label, 10, col, i == active, anchor="mm")

    def icon(self, name, cx, cy, col):
        w = 1.8
        if name == "today":
            self.circle(cx, cy, 7, outline=col, width=w)
            for a in (0, 45, 90, 135, 180, 225, 270, 315):
                import math
                x1 = cx + 9.5 * math.cos(math.radians(a))
                y1 = cy + 9.5 * math.sin(math.radians(a))
                x2 = cx + 12 * math.cos(math.radians(a))
                y2 = cy + 12 * math.sin(math.radians(a))
                self.line((x1, y1, x2, y2), col, 1.5)
        elif name == "week":
            self.rect((cx - 8, cy - 7, cx + 8, cy + 8), r=2.5, outline=col, width=w)
            self.line((cx - 8, cy - 2, cx + 8, cy - 2), col, w)
            self.line((cx - 4, cy + 2, cx - 2, cy + 2), col, 1.4)
            self.line((cx, cy + 2, cx + 2, cy + 2), col, 1.4)
            self.line((cx + 4, cy + 2, cx + 6, cy + 2), col, 1.4)
        elif name == "stats":
            self.line((cx - 9, cy - 8, cx - 9, cy + 9), col, w)
            self.line((cx - 9, cy + 9, cx + 9, cy + 9), col, w)
            self.rect((cx - 6, cy + 1, cx - 2, cy + 9), r=1, fill=col)
            self.rect((cx - 1, cy - 3, cx + 3, cy + 9), r=1, fill=col)
            self.rect((cx + 4, cy - 7, cx + 8, cy + 9), r=1, fill=col)


# ================= 今日页 =================
def phone_today():
    s = S()
    s.status()
    s.text((16, 50), "早上好，小柿", 11, MUTED)
    s.text((16, 64), "11月29日 周六", 21, INK, True)
    s.chip(300, 72, "今日 67%", PRIMARY, PRIMSFT)

    # 进度卡
    s.rect((16, 98, 374, 152), r=14, fill=CARD)
    s.text((32, 110), "今日进度", 11, SUB, True)
    s.text((358, 110), "3 / 5 完成", 10, MUTED, anchor="ra")
    s.bar(32, 126, 310, 0.6, 8)
    s.text((32, 140), "还剩 2 项，加油", 9, MUTED)

    # 待办清单（简化：勾选 + 文字 + 时间，无标签/无分段）
    s.rect((16, 160, 374, 356), r=14, fill=CARD)
    s.text((32, 172), "待办清单", 14, INK, True)
    s.text((358, 172), "已完成 2 / 5", 10, MUTED, anchor="ra")
    rows = [
        ("写周报", True, ""),
        ("背单词 30 个", True, ""),
        ("客户电话", False, "14:00"),
        ("健身 45 分钟", False, "18:00"),
        ("读书 20 页", False, "21:00"),
    ]
    y = 200
    for txt, done, tm in rows:
        if done:
            s.circle(40, y, 8.5, fill=GREEN)
            s.polyline([(36.5, y), (39, y + 2.5), (43.5, y - 3)], CARD, 1.8)
        else:
            s.circle(40, y, 8.5, outline=MUTED, width=1.5)
        s.text((56, y), txt, 12, MUTED if done else INK, anchor="lm")
        if tm:
            s.text((358, y), tm, 10, MUTED, anchor="rm")
        y += 31

    # 灵感
    s.rect((16, 364, 374, 434), r=14, fill=CARD)
    s.text((32, 376), "灵感", 12, INK, True)
    s.rect((32, 390, 358, 418), r=9, fill=BG)
    s.text((42, 404), "一闪而过的念头…", 10.5, MUTED, anchor="lm")

    # 读书笔记
    s.rect((16, 442, 374, 512), r=14, fill=CARD)
    s.text((32, 454), "读书笔记", 12, INK, True)
    s.rect((32, 468, 358, 496), r=9, fill=BG)
    s.text((42, 482), "今天读到…", 10.5, MUTED, anchor="lm")

    # 热搜（国内 / 国际）
    s.rect((16, 520, 374, 694), r=14, fill=CARD)
    s.text((32, 532), "热搜", 12, INK, True)
    s.chip(78, 538, "实时", SUB, BG, 9, 6, 16)
    x = 32
    for label, on in [("国内热搜", True), ("国际新闻", False)]:
        w = s.tw(label, 10, True) + 14
        s.rect((x, 552, x + w, 570), r=9, fill=PRIMARY if on else BG)
        s.text((x + w / 2, 561), label, 10, CARD if on else SUB, True, anchor="mm")
        x += w + 6
    hots = [
        ("冬日第一杯奶茶", "82.1万"),
        ("周末去哪儿", "74.3万"),
        ("年度好用 App", "61.5万"),
        ("早起打卡挑战", "55.0万"),
    ]
    y = 584
    for i, (t, m) in enumerate(hots):
        s.text((32, y), str(i + 1), 12, PRIMARY if i < 3 else MUTED, True)
        s.text((52, y), t, 11.5, INK)
        s.text((358, y), m, 9.5, MUTED, anchor="ra")
        y += 22

    # 导出
    s.rect((16, 704, 374, 748), r=12, fill=PRIMSFT)
    s.text((195, 726), "导出数据", 12.5, PRIMARY, True, anchor="mm")

    s.nav(0)
    return s


# ================= 周矩阵页 =================
def phone_week():
    s = S()
    s.status()
    s.text((16, 52), "周矩阵", 21, INK, True)
    s.text((16, 80), "11/24 - 11/30", 11, MUTED)

    # 汇总卡
    s.rect((16, 96, 374, 176), r=14, fill=CARD)
    s.text((32, 108), "本周完成率", 11, SUB)
    s.text((32, 124), "78%", 30, INK, True)
    s.chip(270, 128, "打卡 6 / 7 天", AMBER, AMBERSF)
    s.bar(32, 158, 310, 0.78, 8)

    # 7 天矩阵
    s.rect((16, 184, 374, 404), r=14, fill=CARD)
    s.text((32, 196), "7 天完成率", 13, INK, True)
    s.text((358, 196), "点击可查看", 9, MUTED, anchor="ra")
    data = [("一", 0.6), ("二", 0.8), ("三", 1.0), ("四", 0.4), ("五", 0.9), ("六", 0.7), ("日", 0.6)]
    cell_w, gap = 44, 5
    x0 = 24
    for i, (label, pct) in enumerate(data):
        x = x0 + i * (cell_w + gap)
        # 强度色
        alpha = 0.25 + 0.75 * pct
        col = (int(230 - 150 * alpha), int(247 - 80 * alpha), int(246 - 90 * alpha))
        s.text((x + cell_w / 2, 230), label, 10, SUB, anchor="mm")
        s.rect((x, 244, x + cell_w, 314), r=9, fill=col)
        s.text((x + cell_w / 2, 270), f"{int(pct*100)}%", 11, INK, True, anchor="mm")
        s.text((x + cell_w / 2, 294), f"{int(pct*5)}/5", 9, SUB, anchor="mm")
    # 图例
    s.text((32, 332), "低", 9, MUTED)
    for i in range(5):
        v = 0.3 + i * 0.175
        col = (int(230 - 150 * v), int(247 - 80 * v), int(246 - 90 * v))
        s.rect((50 + i * 20, 330, 66 + i * 20, 340), r=3, fill=col)
    s.text((160, 332), "高", 9, MUTED)
    s.text((32, 356), "本周共完成 39 / 50 项 · 达标 5 天", 9.5, MUTED)

    # 每日明细
    s.rect((16, 412, 374, 690), r=14, fill=CARD)
    s.text((32, 420), "每日完成", 13, INK, True)
    detail = [
        ("周一", 3, 5, 0.6), ("周二", 4, 5, 0.8), ("周三", 5, 5, 1.0),
        ("周四", 2, 5, 0.4), ("周五", 5, 6, 0.83), ("周六", 4, 6, 0.67),
        ("周日", 3, 5, 0.6),
    ]
    y = 452
    for label, done, total, pct in detail:
        s.text((32, y), label, 10.5, SUB, anchor="lm")
        s.bar(70, y - 3, 150, pct, 7)
        s.text((240, y), f"{done}/{total}", 10, MUTED, anchor="ra")
        s.text((358, y), f"{int(pct*100)}%", 10, INK, True, anchor="ra")
        y += 30

    s.nav(1)
    return s


# ================= 统计页 =================
def flame(s, cx, cy):
    outer = [(cx, cy - 15), (cx + 9, cy - 2), (cx + 11, cy + 6), (cx + 5, cy + 14),
             (cx, cy + 16), (cx - 5, cy + 14), (cx - 11, cy + 6), (cx - 9, cy - 2)]
    s.d.polygon([(s._c(x), s._c(y)) for x, y in outer], fill=AMBER)
    inner = [(cx, cy - 4), (cx + 4, cy + 3), (cx + 4, cy + 11), (cx - 4, cy + 11), (cx - 4, cy + 3)]
    s.d.polygon([(s._c(x), s._c(y)) for x, y in inner], fill=AMBERSF)


def phone_stats():
    s = S()
    s.status()
    s.text((16, 52), "统计", 21, INK, True)

    # 连续打卡
    s.rect((16, 90, 374, 190), r=14, fill=CARD)
    s.circle(54, 140, 26, fill=AMBERSF)
    flame(s, 54, 140)
    s.text((94, 112), "连续打卡", 11, SUB, True)
    s.text((94, 128), "12 天", 26, INK, True)
    s.text((94, 160), "历史最长 21 天", 10, MUTED)

    # 本周完成率
    s.rect((16, 198, 374, 290), r=14, fill=CARD)
    s.text((32, 210), "本周完成率", 11, SUB, True)
    s.text((32, 226), "78%", 28, PRIMARY, True)
    s.text((32, 262), "已完成 39 / 50 项", 10, MUTED)
    s.arc(300, 244, 30, 130, 410, color=LINE, width=5)
    s.arc(300, 244, 30, -90, -90 + 360 * 0.78, color=PRIMARY, width=5)

    # 自定义业务数据
    s.rect((16, 298, 374, 560), r=14, fill=CARD)
    s.text((32, 304), "自定义数据", 13, INK, True)
    s.text((358, 304), "＋ 添加", 10, PRIMARY, True, anchor="ra")
    metrics = [
        ("背单词", "120", "个", "+12 今日"),
        ("阅读", "3.5", "小时", "本周"),
        ("健身", "4", "次", "本周"),
        ("喝水", "1.8", "L", "今日"),
    ]
    y = 344
    for name, val, unit, sub in metrics:
        s.rect((32, y - 14, 358, y + 30), r=10, fill=BG)
        s.text((44, y - 6), name, 11, SUB, True)
        s.text((44, y + 10), sub, 9, MUTED)
        s.text((356, y + 2), f"{val} {unit}", 16, INK, True, anchor="rm")
        y += 56

    # 备忘
    s.rect((16, 568, 374, 640), r=14, fill=CARD)
    s.text((32, 580), "数据导出", 12, INK, True)
    s.text((32, 600), "本地自动保存，可导出 JSON 备份", 9.5, MUTED)
    s.text((358, 606), "导出 →", 10, PRIMARY, True, anchor="ra")

    s.nav(2)
    return s


# ================= 电脑端 =================
def desktop():
    w, h = 1280, 800
    s = S(w, h)
    s.img = Image.new("RGB", (int(w * SCALE), int(h * SCALE)), BG)
    s.d = ImageDraw.Draw(s.img)

    # 浏览器外框
    s.rect((0, 0, w, 40), r=0, fill=(236, 240, 245))
    s.circle(42, 20, 6, fill=(255, 95, 87))
    s.circle(64, 20, 6, fill=(254, 188, 46))
    s.circle(86, 20, 6, fill=(40, 200, 64))
    s.rect((110, 8, w - 20, 32), r=12, fill=(255, 255, 255))
    s.text((126, 20), "工作台 · 我的个人空间", 11, MUTED, anchor="lm")

    # 侧边栏
    s.rect((0, 40, 220, h), r=0, fill=CARD)
    s.line((220, 40, 220, h), LINE, 1)
    s.circle(46, 84, 16, fill=PRIMARY)
    s.text((46, 84), "柿", 13, CARD, True, anchor="mm")
    s.text((74, 70), "我的工作台", 14, INK, True)
    s.text((74, 90), "个人空间", 10, MUTED)
    navs = [("today", "今日", True), ("week", "周矩阵", False), ("stats", "统计", False), ("gear", "设置", False)]
    y = 140
    for ic, label, on in navs:
        if on:
            s.rect((12, y - 16, 208, y + 16), r=10, fill=PRIMSFT)
        s.icon(ic, 36, y, PRIMARY if on else SUB)
        s.text((56, y), label, 12, PRIMARY if on else SUB, on, anchor="lm")
        y += 46

    s.rect((12, h - 62, 208, h - 22), r=10, fill=PRIMARY)
    s.text((110, h - 42), "导出数据", 12, CARD, True, anchor="mm")

    # 主区域
    s.text((248, 64), "11月29日 周六", 20, INK, True)
    s.text((248, 94), "早上好，小柿 · 今天也要加油", 11, MUTED)
    s.chip_c(1180, 74, "今日 67%", PRIMARY, PRIMSFT)

    # 左侧列：进度 + 待办
    s.rect((248, 116, 760, 176), r=14, fill=CARD)
    s.text((264, 128), "今日进度", 11, SUB, True)
    s.text((744, 128), "3 / 5 完成", 10, MUTED, anchor="ra")
    s.bar(264, 146, 464, 0.6, 8)

    s.rect((248, 184, 760, 500), r=14, fill=CARD)
    s.text((264, 196), "待办清单", 14, INK, True)
    s.text((744, 196), "已完成 2 / 5", 10, MUTED, anchor="ra")
    rows = [
        ("写周报", True, ""),
        ("背单词 30 个", True, ""),
        ("客户电话", False, "14:00"),
        ("健身 45 分钟", False, "18:00"),
        ("读书 20 页", False, "21:00"),
    ]
    y = 228
    for txt, done, tm in rows:
        if done:
            s.circle(272, y, 8.5, fill=GREEN)
            s.polyline([(268.5, y), (271, y + 2.5), (275.5, y - 3)], CARD, 1.8)
        else:
            s.circle(272, y, 8.5, outline=MUTED, width=1.5)
        s.text((288, y), txt, 12, MUTED if done else INK, anchor="lm")
        if tm:
            s.text((740, y), tm, 10, MUTED, anchor="rm")
        y += 32

    s.rect((264, 392, 744, 428), r=10, outline=LINE, width=1.2)
    s.text((504, 410), "＋ 添加待办", 11, MUTED, anchor="mm")

    # 右侧列：灵感 + 读书笔记 + 热搜
    s.rect((776, 116, 1232, 236), r=14, fill=CARD)
    s.text((792, 128), "灵感", 12, INK, True)
    s.rect((792, 144, 1216, 222), r=9, fill=BG)
    s.text((804, 160), "一闪而过的念头…", 10.5, MUTED)

    s.rect((776, 244, 1232, 364), r=14, fill=CARD)
    s.text((792, 256), "读书笔记", 12, INK, True)
    s.rect((792, 272, 1216, 350), r=9, fill=BG)
    s.text((804, 288), "今天读到…", 10.5, MUTED)

    s.rect((776, 372, 1232, 560), r=14, fill=CARD)
    s.text((792, 384), "热搜", 12, INK, True)
    hots = [("冬日第一杯奶茶", "82.1万"), ("周末去哪儿", "74.3万"),
            ("年度好用 App", "61.5万"), ("早起打卡挑战", "55.0万")]
    y = 404
    for i, (t, m) in enumerate(hots):
        s.text((792, y), str(i + 1), 12, PRIMARY if i < 3 else MUTED, True)
        s.text((812, y), t, 11.5, INK)
        s.text((1216, y), m, 9.5, MUTED, anchor="ra")
        y += 28

    return s


# ================= 导出与拼图 =================
def export(screen, path):
    img = screen.img
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=int(46 * SCALE), fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=int(46 * SCALE), outline=(205, 212, 222, 255), width=3)
    out.save(path)
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.join(here, "screens")
    os.makedirs(outdir, exist_ok=True)

    shots = [
        ("01-today", phone_today()),
        ("02-week", phone_week()),
        ("03-stats", phone_stats()),
    ]
    imgs = []
    for name, sc in shots:
        p = os.path.join(outdir, name + ".png")
        imgs.append(export(sc, p))
        print("wrote", p)

    # 电脑端
    ds = desktop()
    dp = os.path.join(here, "desktop.png")
    # 桌面图不套圆角手机框，直接存
    ds.img.save(dp)
    print("wrote", dp)

    # 拼图：3 手机一行 + 桌面
    fw, fh = 300, 650
    gap = 36
    pad = 40
    dw, dh = 1000, 625
    cw = pad * 2 + 3 * fw + 2 * gap
    ch = 96 + fh + 40 + dh + 60
    canvas = Image.new("RGB", (cw, ch), BG)
    d = ImageDraw.Draw(canvas)
    d.text((pad, 30), "个人工作台 · 界面效果图", font=F(19, True), fill=INK)
    d.text((pad, 62), "清爽浅色 · 今日 / 周矩阵 / 统计 · 手机 + 电脑适配", font=F(10), fill=SUB)

    for i, im in enumerate(imgs):
        x = pad + i * (fw + gap)
        thumb = im.resize((fw, fh), Image.LANCZOS)
        canvas.paste(thumb, (x, 96), thumb)
        d.text((x + fw // 2, 96 + fh + 22), ["今日页", "周矩阵", "统计页"][i], font=F(10), fill=SUB, anchor="mm")

    d.text((pad, 96 + fh + 50), "电脑端（浏览器布局）", font=F(11, True), fill=SUB)
    dthy = imgs[0].size
    thumb2 = ds.img.resize((dw, dh), Image.LANCZOS)
    canvas.paste(thumb2, (pad, 96 + fh + 76))

    ov = os.path.join(here, "overview.png")
    canvas.save(ov)
    print("wrote", ov)


if __name__ == "__main__":
    main()
