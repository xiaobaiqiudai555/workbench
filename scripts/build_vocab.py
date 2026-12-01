# -*- coding: utf-8 -*-
"""构建单词模块的数据文件。

输入（不入库）：
  $TEMP/wb-vocab/cet4.jsonl, cet6.jsonl, ielts.jsonl
  （来自 KyleBing/english-vocabulary 的 sentence/正序 词库，含音标/释义/例句）

输出：
  data/banks.json, data/cet4.json, data/cet6.json, data/ielts.json
"""
import json
import os
import re
import sys
from pathlib import Path

SRC = Path(os.environ.get("WB_VOCAB_SRC", Path(os.environ["TEMP"]) / "wb-vocab"))
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

WORD_RE = re.compile(r"^[a-z][a-z' -]{0,39}$")


def norm_word(w: str) -> str:
    w = (w or "").strip().lower().replace("’", "'")
    w = re.sub(r"\s+", " ", w)
    return w


def norm_entry(o: dict) -> dict | None:
    w = norm_word(o.get("word", ""))
    if not WORD_RE.match(w):
        return None

    parts = []
    for t in o.get("translations") or []:
        if not isinstance(t, dict):
            continue
        tr = (t.get("translation") or "").strip()
        if not tr:
            continue
        typ = (t.get("type") or "").strip()
        piece = (typ + ". " + tr) if typ else tr
        if piece not in parts:
            parts.append(piece)
    zh = "；".join(parts)
    if not zh:
        return None
    if len(zh) > 200:
        zh = zh[:200].rstrip("；") + "…"

    p = (o.get("uk") or o.get("us") or "").strip().strip("/")
    if len(p) > 60:
        p = ""

    sents = []
    seen = set()
    for s in o.get("sentences") or []:
        if not isinstance(s, dict):
            continue
        en = (s.get("sentence") or "").strip()
        cn = (s.get("translation") or "").strip()
        if not en or not cn or en in seen:
            continue
        if len(en) > 220:
            continue
        seen.add(en)
        sents.append({"en": en, "cn": cn})
        if len(sents) >= 2:
            break

    item = {"w": w, "zh": zh}
    if p:
        item["p"] = p
    if sents:
        item["s"] = sents
    return item


def load_jsonl(path: Path) -> dict[str, dict]:
    words: dict[str, dict] = {}
    if not path.exists():
        print(f"[warn] 缺少 {path}", file=sys.stderr)
        return words
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            item = norm_entry(o)
            if not item:
                continue
            w = item["w"]
            old = words.get(w)
            # 优先保留带例句、释义更全的版本
            if old is None or (len(item.get("s", [])) > len(old.get("s", []))):
                words[w] = item
    return words


def write_bank(bank_id: str, name: str, words: dict[str, dict]) -> int:
    items = [words[w] for w in sorted(words)]
    payload = {"id": bank_id, "name": name, "count": len(items), "words": items}
    path = OUT / f"{bank_id}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{bank_id}: {len(items)} 词, {path.stat().st_size/1024/1024:.2f} MB")
    return len(items)


def main() -> int:
    cet4 = load_jsonl(SRC / "cet4.jsonl")
    cet6_raw = load_jsonl(SRC / "cet6.jsonl")
    ielts = load_jsonl(SRC / "ielts.jsonl")

    # 六级全量：包含四级词（与四级共享进度）
    cet6 = dict(cet4)
    cet6.update(cet6_raw)

    n4 = write_bank("cet4", "CET-4 四级", cet4)
    n6 = write_bank("cet6", "CET-6 六级", cet6)
    ni = write_bank("ielts", "IELTS 雅思", ielts)

    banks = {
        "version": 1,
        "banks": [
            {"id": "cet4", "name": "CET-4 四级", "count": n4, "file": "cet4.json"},
            {"id": "cet6", "name": "CET-6 六级", "count": n6, "file": "cet6.json"},
            {"id": "ielts", "name": "IELTS 雅思", "count": ni, "file": "ielts.json"},
        ],
    }
    (OUT / "banks.json").write_text(json.dumps(banks, ensure_ascii=False, indent=1), encoding="utf-8")
    print("banks.json written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
