#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 skywind3000/ECDICT 生成英文输入词库：word \t code \t weight
- 只取纯英文字母词（含撇号/连字符），过滤带空格短语和数字
- 权重按词频（bnc/frq），频率越高权重越大；有释义的优先
- 注释保留中文释义（第一条），供候选显示
用法: python3 tools/gen_english_ecdict.py --src /workspace/ECDICT/ecdict.csv --out english.dict.yaml
"""
import argparse, csv, re, os, sys

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default='english.dict.yaml')
    ap.add_argument('--min-len', type=int, default=2)
    ap.add_argument('--max-len', type=int, default=24)
    args=ap.parse_args()

    csv.field_size_limit(10000000)
    rows=[]
    seen=set()
    with open(args.src, encoding='utf-8', newline='') as f:
        reader=csv.DictReader(f)
        for r in reader:
            w=(r.get('word') or '').strip()
            if not w or not re.fullmatch(r"[A-Za-z][A-Za-z'\-]*", w):
                continue
            if not (args.min_len <= len(w) <= args.max_len):
                continue
            key=w.lower()
            if key in seen:
                continue
            seen.add(key)
            # 词频：bnc/frq 越小越高频，转成权重（最大 99999）
            bnc=r.get('bnc') or ''
            frq=r.get('frq') or ''
            def freq_score(x):
                try:
                    v=int(x)
                    return max(0, 99999-v) if v>0 else 0
                except: return 0
            score=max(freq_score(bnc), freq_score(frq))
            trans=(r.get('translation') or '').replace('\\n',' ').strip()
            # 取第一条中文释义做注释
            note=trans.split(' ')[0][:40] if trans else ''
            rows.append((w, w.lower(), score, note))

    # 按权重降序（高频优先）
    rows.sort(key=lambda x:-x[2])
    with open(args.out,'w',encoding='utf-8') as f:
        f.write('# Rime dictionary: english\n# encoding: utf-8\n')
        f.write('# 来源：skywind3000/ECDICT（词频排序，含中文释义注释）\n')
        f.write('---\nname: english\nversion: "2026-12-11"\nsort: by_weight\n...\n')
        for w,c,score,note in rows:
            if note:
                f.write(f'{w}\t{c}\t{score}\t{note}\n')
            else:
                f.write(f'{w}\t{c}\t{score}\n')
    print(f'[英文] 生成 {len(rows)} 词 -> {args.out} ({os.path.getsize(args.out)/1024/1024:.1f} MB)')

if __name__=='__main__':
    main()
