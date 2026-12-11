#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给简单鹤整句词库补真实词频：词->词频 从万象词库取，保留原词和编码，只换权重。
用法: python3 tools/reweight_sentence.py --wx /workspace/rime-wanxiang-data/dicts --dir cn_dicts/pinyin
"""
import argparse, os, re

def load_wx_freq(wx_dir):
    freq={}
    for src in ['jichu','zi','diming','mingren','yiren','cuoyin','duoyin']:
        p=os.path.join(wx_dir,src+'.dict.yaml')
        if not os.path.exists(p): continue
        for line in open(p,encoding='utf-8'):
            parts=line.rstrip('\n').split('\t')
            if len(parts)>=3 and parts[0] and not parts[0].startswith('#'):
                try:
                    w=int(parts[2])
                    if w>freq.get(parts[0],0): freq[parts[0]]=w
                except: pass
    return freq

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--wx',required=True)
    ap.add_argument('--dir',default='cn_dicts/pinyin')
    ap.add_argument('--ice',default='/tmp/rime-ice')
    ap.add_argument('--backup',action='store_true',default=True)
    args=ap.parse_args()
    wx_freq=load_wx_freq(args.wx)
    print(f'万象词频表: {len(wx_freq)} 词')
    # 只用万象词频：其数值是48GB语料TF-IDF+对数归一化的真实频率，有区分度。
    # 雾凇词库的数字是"拼音顺序+权重逆序"的排序编号(集中在50万)，不是真实频率，
    # 量级不可比，融合会污染排序，故不参与。
    import math
    score={w:min(99999,int(math.log10(v+1)*12000)) for w,v in wx_freq.items() if v>0}
    print(f'词频表(仅万象): {len(score)} 词')

    files=['base','tencent','8105','moe','words','41448']
    total=0; matched=0
    for name in files:
        p=os.path.join(args.dir,name+'.dict.yaml')
        if not os.path.exists(p): continue
        if args.backup and not os.path.exists(p+'.bak_orweight'):
            import shutil; shutil.copy(p,p+'.bak_orweight')
        lines=open(p,encoding='utf-8').read().split('\n')
        out=[]; inbody=False; cnt=0; hit=0
        for line in lines:
            if line.strip()=='...':
                inbody=True; out.append(line); continue
            if not inbody or not line or line.startswith('#'):
                out.append(line); continue
            parts=line.split('\t')
            if len(parts)>=2 and parts[0]:
                word=parts[0]
                wt=score.get(word)
                if wt is not None and wt>0:
                    out.append(word+'\t'+'\t'.join(parts[1:-1] if len(parts)>2 else parts[1:])+'\t'+str(wt) if len(parts)>2 else word+'\t'+parts[1]+'\t'+str(wt))
                    hit+=1
                else:
                    out.append(line)
                cnt+=1
            else:
                out.append(line)
        open(p,'w',encoding='utf-8').write('\n'.join(out))
        print(f'  {name}: {cnt} 词条, {hit} 赋权')
        total+=cnt; matched+=hit
    print(f'完成: {total} 词条中 {matched} 条赋权')

if __name__=='__main__':
    main()
