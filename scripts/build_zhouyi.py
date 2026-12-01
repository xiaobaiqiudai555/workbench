# -*- coding: utf-8 -*-
"""从 yijing.json 精简出周易数据（64 卦：卦辞/白话/爻辞/变卦指向）。"""
import json
import os
from pathlib import Path

SRC = Path(os.environ["TEMP"]) / "wb-yijing" / "yijing.json"
OUT = Path(__file__).resolve().parent.parent / "data" / "zhouyi.json"


def join(lines):
    return "\n".join([str(x).strip() for x in (lines or []) if str(x).strip()])


def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    hexagrams = []
    for h in data["hexagrams"]:
        figure = chr(0x4DC0 + h["id"] - 1)
        lines = []
        for i, ln in enumerate(h.get("lines") or []):
            lines.append({
                "i": i,
                "name": ln.get("name", ""),
                "text": join((ln.get("original") or {}).get("text")),
                "white": join((ln.get("translation") or {}).get("text")),
                "change": ((ln.get("change") or {}).get("targetId")),
            })
        overview = h.get("overview") or {}
        canon = h.get("canon") or {}
        guaci_white = join((overview.get("translation") or {}).get("text"))
        if not guaci_white:
            # 少数卦缺“译文”，用整理好的白话解读兜底
            guaci_white = join(overview.get("philosophy"))[:600]
        if not guaci_white:
            guaci_white = join(overview.get("traditional", {}).get("text"))[:400]
        duanyi = join(overview.get("duanyi"))[:600]
        if not duanyi:
            duanyi = join(overview.get("traditional", {}).get("text"))[:300]
        if not duanyi:
            duanyi = h.get("summary", "")
        item = {
            "id": h["id"],
            "name": h.get("name", ""),
            "image": h.get("image", ""),
            "upper": h.get("upper", ""),
            "lower": h.get("lower", ""),
            "bits": h.get("bits", []),
            "summary": h.get("summary", ""),
            "symbol": figure,
            "guaci": join(canon.get("guaci")),
            "guaciWhite": guaci_white,
            "duanyi": duanyi,
            "lines": lines,
        }
        hexagrams.append(item)

    assert len(hexagrams) == 64
    assert len({tuple(h["bits"]) for h in hexagrams}) == 64
    payload = {"version": 1, "hexagrams": hexagrams}
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"written {OUT} ({OUT.stat().st_size/1024:.1f} KB), {len(hexagrams)} hexagrams")
    for h in hexagrams:
        assert h["guaci"] and h["guaciWhite"] and len(h["lines"]) == 6
    print("data ok")


if __name__ == "__main__":
    main()
