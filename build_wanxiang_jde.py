#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合并万象词库到简单鹤方案：以简单鹤为主，万象补充候选。
用法:
  python3 build_wanxiang_jde.py [--jdhe DIR] [--wanxiang DIR] [--out DIR]
  默认: jdhe=., wanxiang=../rime-wanxiang-data, out=.
CI 中: python3 build_wanxiang_jde.py --wanxiang /tmp/wanxiang --out .
"""
import os, sys, json, argparse
from collections import defaultdict

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jdhe", default=os.environ.get("JDHE_DIR", "."), help="简单鹤方案仓库根目录")
    ap.add_argument("--wanxiang", default=os.environ.get("WX_DIR", "../rime-wanxiang-data"), help="万象数据仓库根目录")
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "."), help="输出仓库根目录（按 out/cn_dicts/wanxiang/ 写入）")
    ap.add_argument("--rime-ice", default=os.environ.get("RIME_ICE_DIR", "../rime-ice"), help="雾凇拼音(rime-ice)仓库根目录")
    ap.add_argument("--flyhe", default=os.environ.get("FLYHE_DIR", "../Rime-flyhe-dict"), help="小鹤音形词库(Rime-flyhe-dict)仓库根目录")
    return ap.parse_args()

def parse_dict(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#") or line.startswith("---") or line.startswith("name:") \
               or line.startswith("version:") or line.startswith("sort:") or line.startswith("dict_grouped:") \
               or line.startswith("import_tables:") or line.startswith("columns:") or line.startswith("encoder:") \
               or line.startswith("rules:") or line.startswith("formula:") or line.startswith("length_") \
               or line.startswith("...") or line.startswith("  -") or line.startswith("    -") \
               or line.startswith("  ") or line.startswith("    "):
                continue
            parts = line.split("\t")
            word = parts[0].strip()
            if not word:
                continue
            code = parts[1].strip() if len(parts) > 1 and parts[1].strip() else None
            weight = None
            if len(parts) > 2 and parts[2].strip():
                try:
                    weight = int(parts[2].strip())
                except ValueError:
                    weight = None
            elif len(parts) == 2 and parts[1].strip().isdigit():
                weight = int(parts[1].strip())
            rows.append((word, code, weight))
    return rows

WX_FILES = [
    "dicts/jichu.dict.yaml", "dicts/diming.dict.yaml", "dicts/mingren.dict.yaml",
    "dicts/yiren.dict.yaml", "dicts/huaxue.dict.yaml", "dicts/yaopin.dict.yaml",
    "dicts/yixue.dict.yaml", "dicts/wuzhong.dict.yaml", "dicts/shici.dict.yaml",
    "dicts/fangyan.dict.yaml", "dicts/taifeng.dict.yaml", "dicts/mixed.dict.yaml",
    "dicts/cuoyin.dict.yaml", "dicts/duoyin.dict.yaml",
]
# 雾凇拼音（iDvel/rime-ice）词库：跳过 8105/41448 单字表
RIME_ICE_FILES = [
    "cn_dicts/base.dict.yaml", "cn_dicts/ext.dict.yaml",
    "cn_dicts/tencent.dict.yaml", "cn_dicts/others.dict.yaml",
]
# 小鹤音形词库（boomker/Rime-flyhe-dict）：只取高质量部分
# 只取 sghot=搜狗热词；stock=股票（用户不需要）、ext1-5/zhwiki 是 500 万+ 词频 1 的长尾词，
# 全量会让词库膨胀到 178MB+ 且手机端无法编译，故不纳入
FLYHE_FILES = [
    "flypy_sghot.dict.yaml",
]

def main():
    args = parse_args()
    JDHE_DIR, WX_DIR, OUT, RIME_ICE_DIR, FLYHE_DIR = args.jdhe, args.wanxiang, args.out, args.rime_ice, args.flyhe

    jde_rows = parse_dict(os.path.join(JDHE_DIR, "cn_dicts/jde/jde.dict.yaml"))
    ext_rows = parse_dict(os.path.join(JDHE_DIR, "cn_dicts/jde/jde_ext.dict.yaml"))
    char_code, jde_words, jde_codes = {}, set(), set()
    for w, c, _ in jde_rows + ext_rows:
        jde_words.add(w)
        if c: jde_codes.add(c)
        if len(w) == 1 and w not in char_code and c:
            char_code[w] = c
    print(f"[简单鹤] 词条={len(jde_words)} 单字={len(char_code)} 编码={len(jde_codes)}")

    wx_words = {}

    def load_source(files, base_dir, label):
        for rel in files:
            path = os.path.join(base_dir, rel)
            if not os.path.exists(path):
                print(f"[{label}] 跳过缺失: {rel}")
                continue
            rows = parse_dict(path)
            add = 0
            for w, c, wt in rows:
                if not w or len(w) < 2:
                    continue
                if w in wx_words:
                    if wt and (wx_words[w] is None or wt > wx_words[w]):
                        wx_words[w] = wt
                else:
                    wx_words[w] = wt; add += 1
            print(f"[{label}] {os.path.basename(rel)}: +{add} (累计 {len(wx_words)})")

    load_source(WX_FILES, WX_DIR, "万象")
    load_source(RIME_ICE_FILES, RIME_ICE_DIR, "rime-ice")
    load_source(FLYHE_FILES, FLYHE_DIR, "flyhe")
    print(f"[补充池] 合计候选词={len(wx_words)}")

    def gen_code(word):
        n = len(word)
        if n == 1: return char_code.get(word)
        if n == 2:
            a = char_code.get(word[0], "")[:2]; b = char_code.get(word[1], "")[:2]
            return a + b if a and b else None
        if n in (3, 4):
            cs = [char_code.get(c, "")[:1] for c in word]
            return "".join(cs) if all(cs) else None
        cs = [char_code.get(word[0], "")[:1], char_code.get(word[1], "")[:1],
              char_code.get(word[2], "")[:1], char_code.get(word[-1], "")[:1]]
        return "".join(cs) if all(cs) else None

    OFFSET = 10_000_000
    extra = []
    stats = defaultdict(int)
    for w, wt in wx_words.items():
        if w in jde_words:
            stats["dup_in_jde"] += 1; continue
        code = gen_code(w)
        if code is None:
            stats["missing_char"] += 1; continue
        if code in jde_codes:
            stats["code_conflict"] += 1
        freq = wt if wt else 0
        extra.append((w, code, freq - OFFSET))

    print(f"[统计] 重复={stats['dup_in_jde']} 缺字={stats['missing_char']} 冲突={stats['code_conflict']} 补充={len(extra)}")

    a_rows = [(w, c, wt) for (w, c, wt) in extra if wt >= -OFFSET + 1000]
    b_rows = [(w, c, wt) for (w, c, wt) in extra if -OFFSET + 300 <= wt < -OFFSET + 1000]
    c_rows = [(w, c, wt) for (w, c, wt) in extra if -OFFSET + 100 <= wt < -OFFSET + 300]
    d_rows = [(w, c, wt) for (w, c, wt) in extra if wt < -OFFSET + 100]
    print(f"[分档] a(>=1000)={len(a_rows)} b(300-999)={len(b_rows)} c(100-299)={len(c_rows)} d(<100)={len(d_rows)}")

    OUTDIR = os.path.join(OUT, "cn_dicts/wanxiang")
    os.makedirs(OUTDIR, exist_ok=True)

    def write_dict(path, name, rows):
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# Rime dictionary: {name}\n# encoding: utf-8\n")
            f.write("# 万象补充词库（简单鹤编码规则自动生成，权重为负保证排在简单鹤原词之后）\n")
            f.write("---\n")
            f.write(f"name: {name}\n")
            f.write('version: "2026-12-11"\n')
            f.write("sort: by_weight\n...\n")
            for w, c, wt in rows:
                f.write(f"{w}\t{c}\t{wt}\n")
        print(f"[输出] {path} {len(rows)} 行 {os.path.getsize(path)/1024/1024:.1f} MB")

    write_dict(os.path.join(OUTDIR, "wanxiang_a.dict.yaml"), "wanxiang_a", a_rows)
    write_dict(os.path.join(OUTDIR, "wanxiang_b.dict.yaml"), "wanxiang_b", b_rows)
    write_dict(os.path.join(OUTDIR, "wanxiang_c.dict.yaml"), "wanxiang_c", c_rows)
    write_dict(os.path.join(OUTDIR, "wanxiang_d.dict.yaml"), "wanxiang_d", d_rows)
    # 壳（保留兼容；当前 jde_fixed 直接 import a/b）
    with open(os.path.join(OUTDIR, "wanxiang_extra.dict.yaml"), "w", encoding="utf-8") as f:
        f.write("# Rime dictionary: wanxiang_extra\n# encoding: utf-8\n")
        f.write("# 万象补充词库总入口（备用；当前 jde_fixed 直接导入 a/b）\n---\n")
        f.write("name: wanxiang_extra\n")
        f.write('version: "2026-12-11"\n')
        f.write("sort: by_weight\n")
        f.write("import_tables:\n  - cn_dicts/wanxiang/wanxiang_a\n  - cn_dicts/wanxiang/wanxiang_b\n  - cn_dicts/wanxiang/wanxiang_c\n  - cn_dicts/wanxiang/wanxiang_d\n...\n")
    print("完成。")

if __name__ == "__main__":
    main()
