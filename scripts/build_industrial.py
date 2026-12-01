# -*- coding: utf-8 -*-
"""从已完成的子代理会话中提取工业词条，合并生成 data/industrial.json。"""
import glob
import json
import os
import re
from pathlib import Path

SRC = Path(os.environ["TEMP"]) / "wb-ind"
OUT = Path(__file__).resolve().parent.parent / "data"
EXAM = ["cet4", "cet6", "ielts"]

WORD_RE = re.compile(r"^[a-z][a-z0-9'./ -]{0,59}$")
entries = {}
phonetic = {}


def load_phonetics():
    for name in EXAM:
        p = OUT / f"{name}.json"
        if not p.exists():
            continue
        for w in json.loads(p.read_text(encoding="utf-8"))["words"]:
            if w.get("p"):
                phonetic.setdefault(w["w"], w["p"])


def add(item):
    w = (item.get("w") or "").strip().lower().replace("’", "'")
    w = re.sub(r"\s+", " ", w)
    if not WORD_RE.match(w):
        return
    zh = (item.get("zh") or "").strip()
    if not zh:
        return
    if len(zh) > 160:
        zh = zh[:160].rstrip("；，") + "…"
    cols = []
    for c in item.get("cols") or []:
        if not isinstance(c, dict):
            continue
        en = (c.get("en") or "").strip()
        cn = (c.get("zh") or "").strip()
        if not en or not cn or len(en) > 90:
            continue
        pair = {"en": en, "zh": cn}
        if pair not in cols:
            cols.append(pair)
        if len(cols) >= 3:
            break
    if not cols:
        return
    old = entries.get(w)
    if old is None:
        entries[w] = {"w": w, "zh": zh, "cols": cols}
    else:
        if len(zh) > len(old["zh"]):
            old["zh"] = zh
        for c in cols:
            if c not in old["cols"] and len(old["cols"]) < 3:
                old["cols"].append(c)


def main():
    load_phonetics()
    files = glob.glob(str(SRC / "*.jsonl"))
    files = [f for f in files if "session-cc4c3fc0" not in f]
    used = 0
    for path in files:
        found = False
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if '"structured_output"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except json.JSONDecodeError:
                    continue
                data = o.get("data") or {}
                if data.get("name") != "structured_output":
                    continue
                args = data.get("arguments")
                try:
                    payload = json.loads(args)
                except (TypeError, json.JSONDecodeError):
                    continue
                for item in payload.get("entries") or []:
                    add(item)
                found = True
        if found:
            used += 1
    words = [entries[w] for w in sorted(entries)]
    extra = OUT / "industrial-extra.json"
    if extra.exists():
        try:
            for item in json.loads(extra.read_text(encoding="utf-8")):
                add(item)
        except (json.JSONDecodeError, TypeError) as exc:
            print(f"[warn] 补充词条读取失败：{exc}")
        words = [entries[w] for w in sorted(entries)]
    for w in words:
        if w["w"] in phonetic and " " not in w["w"] and not w.get("p"):
            w["p"] = phonetic[w["w"]]
    payload = {"id": "industrial", "name": "工业场景", "count": len(words), "words": words}
    path = OUT / "industrial.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"文件 {used}/{len(files)} 份有结果，工业词条 {len(words)} 条，{path.stat().st_size/1024:.1f} KB")

    banks_path = OUT / "banks.json"
    banks = json.loads(banks_path.read_text(encoding="utf-8"))
    banks["banks"] = [b for b in banks["banks"] if b["id"] != "industrial"]
    banks["banks"].append({"id": "industrial", "name": "工业场景", "count": len(words), "file": "industrial.json"})
    banks_path.write_text(json.dumps(banks, ensure_ascii=False, indent=1), encoding="utf-8")
    print("banks.json updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
