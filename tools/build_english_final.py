#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 rime-easy-en 生成英文词库，并合并精选专有名词。
用法: python3 tools/build_english_final.py --easy-en /tmp/easy-en --out english.dict.yaml
"""
import argparse, os

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--easy-en', required=True, help='rime-easy-en 仓库目录')
    ap.add_argument('--out', default='english.dict.yaml')
    ap.add_argument('--proper', default='tools/proper_nouns.txt')
    args = ap.parse_args()

    src = os.path.join(args.easy_en, 'easy_en.dict.yaml')
    lines = open(src, encoding='utf-8').read().split('\n')
    idx = next(i for i, l in enumerate(lines) if l.strip() == '...')
    out = ['# Rime dictionary: english', '# encoding: utf-8',
           '# 来源：BlindingDark/rime-easy-en + 专有名词',
           '---', 'name: english', 'version: "2026-12-11"',
           'sort: by_weight', 'use_preset_vocabulary: false', '...']
    body = lines[idx+1:]
    out += body

    # 合并专有名词（每个词原样大小写必加，其余变体仅当词库无此词时加）
    exist = set()
    for l in body:
        if '\t' in l:
            exist.add(l.split('\t')[0].strip().lower())
    extra = []
    added = set()
    if os.path.exists(args.proper):
        for w in [x.strip() for x in open(args.proper, encoding='utf-8') if x.strip()]:
            variants = [w] + [v for v in {w.capitalize(), w.lower(), w.upper()} if v != w]
            for v in variants:
                if v in added:
                    continue
                if v != w and v.lower() in exist:
                    continue
                added.add(v)
                extra.append(f'{v}\t{v.lower()}\t900300')
    out += extra

    with open(args.out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print(f'[英文] 生成 {len(body)} 基础词 + {len(extra)} 专有名词 -> {args.out}')

if __name__ == '__main__':
    main()
