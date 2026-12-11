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
    # 两个词库都是真实词频，但标尺/分布不同。用「百分位排名」统一标尺后融合：
    # 一个词在各自词库中所处的百分位(0-1)是可比的，取两者平均即平衡点。
    # 只有一个库收录的词，用该库百分位（降权一点，因缺乏交叉验证）。
    import math
    wx_freq=load_wx_freq(args.wx)
    ice_freq={}
    ice_path=os.path.join(args.ice,'cn_dicts/base.dict.yaml')
    if os.path.exists(ice_path):
        for line in open(ice_path,encoding='utf-8'):
            parts=line.rstrip('\n').split('\t')
            if len(parts)>=3 and parts[0] and not parts[0].startswith('#'):
                try:
                    v=int(parts[2])
                    if v>0 and v>ice_freq.get(parts[0],0): ice_freq[parts[0]]=v
                except: pass

    def pct_map(freq):
        # 词 -> 标准化 log 频率分：用 z-score 对齐分布(消除两库分布形状/量级差异)
        # score = 50000 + (logfreq - mean) / std * 15000，截断到0-100000
        logs={w:math.log10(v+1) for w,v in freq.items()}
        vals=list(logs.values())
        mean=sum(vals)/len(vals)
        std=(sum((x-mean)**2 for x in vals)/len(vals))**0.5 or 1
        out={}
        for w,lv in logs.items():
            out[w]=max(0,min(100000,int(50000+(lv-mean)/std*15000)))
        return out
    wx_pct=pct_map(wx_freq)
    ice_pct=pct_map(ice_freq)
    score={}
    allw=set(wx_pct)|set(ice_pct)
    for w in allw:
        a=wx_pct.get(w); b=ice_pct.get(w)
        if a is not None and b is not None:
            score[w]=(a+b)//2            # 两库都有：平均，互为印证
        elif a is not None:
            score[w]=int(a*0.85)         # 只万象有：轻度降权
        else:
            score[w]=int(b*0.80)         # 只雾凇有：降权更多
    print(f'融合词频表: {len(score)} 词（两库都有 {len(set(wx_pct)&set(ice_pct))}）')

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
