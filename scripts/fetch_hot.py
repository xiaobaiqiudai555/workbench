#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取「百度热搜 + BBC 中文 RSS」，生成网页同源读取的 hot.json。

只用标准库，GitHub Actions 的 ubuntu runner 可直接跑。
- 百度：top.baidu.com 的接口拿标题/链接；再解析榜单页补齐热度值。
- BBC：优先中文 RSS，失败时退回英文国际新闻。
- 任一来源失败时保留 hot.json 里的旧数据（标记 stale），两个都失败才报错。
- 数据没变化时不写文件，避免每小时产生无意义的提交。
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "hot.json"
LIMIT = 10

UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept": "text/html,application/json,application/xml;q=0.9,*/*;q=0.8",
}

BAIDU_API = "https://top.baidu.com/api/board?platform=wise&tab=realtime"
BAIDU_BOARD = "https://top.baidu.com/board?tab=realtime"
BBC_FEEDS = [
    ("BBC 中文", "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml"),
    ("BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
]


def fetch(url: str, timeout: int = 25) -> str:
    req = Request(url, headers=UA)
    with urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "ignore")


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_baidu() -> list[dict]:
    data = json.loads(fetch(BAIDU_API))
    words: list[tuple[str, str, bool]] = []
    seen: set[str] = set()
    for card in (data.get("data") or {}).get("cards") or []:
        for cont in card.get("content") or []:
            for item in cont.get("content") or []:
                if not isinstance(item, dict):
                    continue
                word = str(item.get("word") or "").strip()
                if not word or word in seen:
                    continue
                seen.add(word)
                words.append((word, str(item.get("url") or ""), bool(item.get("isTop"))))
    if not words:
        raise ValueError("百度热搜返回为空")

    scores: dict[str, int] = {}
    try:
        html = fetch(BAIDU_BOARD)
        for word, _url, _top in words:
            m = re.search(r'"word":"' + re.escape(word) + r'"', html)
            idx = m.end() if m else html.find(word)
            if idx < 0:
                continue
            sm = re.search(r'"hotScore":"(\d+)"', html[idx: idx + 4000])
            if sm:
                scores[word] = int(sm.group(1))
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        print(f"[warn] 百度热度解析失败：{exc}", file=sys.stderr)

    items: list[dict] = []
    for rank, (word, url, is_top) in enumerate(words[:LIMIT], 1):
        items.append({
            "rank": rank,
            "word": word,
            "url": url,
            "hot": scores.get(word),
            "isTop": is_top,
        })
    return items


def fetch_bbc() -> tuple[list[dict], str]:
    errors: list[str] = []
    for source, url in BBC_FEEDS:
        try:
            xml = fetch(url)
            root = ET.fromstring(xml)
            items: list[dict] = []
            for node in root.iter("item"):
                title = (node.findtext("title") or "").strip()
                link = (node.findtext("link") or node.findtext("guid") or "").strip()
                if not title or not link:
                    continue
                pub_raw = (node.findtext("pubDate") or "").strip()
                pub = ""
                if pub_raw:
                    try:
                        pub = (
                            parsedate_to_datetime(pub_raw)
                            .astimezone(timezone.utc)
                            .strftime("%Y-%m-%dT%H:%M:%SZ")
                        )
                    except (TypeError, ValueError):
                        pub = ""
                items.append({"title": title, "url": link, "pubDate": pub, "source": source})
            if items:
                return items[:LIMIT], source
            errors.append(f"{source} 无条目")
        except (HTTPError, URLError, TimeoutError, OSError, ET.ParseError) as exc:
            errors.append(f"{source}: {exc}")
    raise ValueError("；".join(errors) or "BBC 无可用条目")


def load_old() -> dict:
    if not OUT.exists():
        return {}
    try:
        return json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def main() -> int:
    old = load_old()
    baidu = old.get("baidu") if isinstance(old.get("baidu"), list) else []
    intl = old.get("intl") if isinstance(old.get("intl"), list) else []
    baidu_state = "stale" if baidu else "fail"
    bbc_state = "stale" if intl else "fail"

    try:
        baidu = fetch_baidu()
        baidu_state = "ok"
        print(f"百度热搜：{len(baidu)} 条（{sum(1 for x in baidu if x.get('hot'))} 条带热度）")
    except Exception as exc:  # noqa: BLE001 - 抓取失败不应让旧数据丢失
        print(f"[error] 百度热搜抓取失败：{exc}", file=sys.stderr)

    try:
        intl, source = fetch_bbc()
        bbc_state = "ok"
        print(f"BBC：{len(intl)} 条（{source}）")
    except Exception as exc:  # noqa: BLE001
        print(f"[error] BBC 抓取失败：{exc}", file=sys.stderr)

    if not baidu and not intl:
        print("[fatal] 两个来源都失败，且没有历史数据可保留", file=sys.stderr)
        return 1

    if old and old.get("baidu") == baidu and old.get("intl") == intl:
        print("数据无变化，跳过写入")
        return 0

    payload = {
        "updatedAt": now_iso(),
        "sources": {"baidu": baidu_state, "bbc": bbc_state},
        "baidu": baidu,
        "intl": intl,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已写入 {OUT}（百度={baidu_state}，BBC={bbc_state}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
