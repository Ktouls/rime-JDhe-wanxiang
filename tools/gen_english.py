#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 rime-english 的 english.dict.yaml 提取单词，生成标准 Rime 英文词库。
用法: python3 tools/gen_english.py --src /tmp/rime-english/english.dict.yaml --out english.dict.yaml
"""
import argparse, re, os

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="rime-english 的 english.dict.yaml")
    ap.add_argument("--out", default="english.dict.yaml", help="输出词库路径")
    args = ap.parse_args()

    rows = []
    with open(args.src, encoding="utf-8") as f:
        in_body = False
        for line in f:
            line = line.rstrip("\n")
            if line.strip() == "...":
                in_body = True; continue
            if not in_body or not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if not parts or not parts[0].strip():
                continue
            word = parts[0].strip()
            if not re.match(r"^[A-Za-z][A-Za-z'\.\-]*$", word):
                continue
            rows.append(word)

    seen, uniq = set(), []
    for w in rows:
        k = w.lower()
        if k not in seen:
            seen.add(k); uniq.append(w)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("# Rime dictionary: english\n# encoding: utf-8\n")
        f.write("# 英文单词词库（来源：rime-english / ECDICT，由自动更新生成）\n")
        f.write("---\nname: english\nversion: \"2026-12-11\"\nsort: by_weight\n...\n")
        for w in uniq:
            wt = max(1, 200 - len(w) * 5)
            f.write(f"{w}\t{w.lower()}\t{wt}\n")
    print(f"[英文] 提取 {len(uniq)} 词 -> {args.out} ({os.path.getsize(args.out)} 字节)")

if __name__ == "__main__":
    main()
