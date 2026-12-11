#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给简单鹤整句词库赋权：三方真实词频(简单鹤原始+万象+雾凇)z-score对齐后融合。
用法: python3 tools/reweight_sentence.py --wx /tmp/wanxiang --ice /tmp/rime-ice --dir cn_dicts/pinyin
"""
import argparse, os, math

WX_SOURCES=['jichu','zi','diming','mingren','yiren','cuoyin','duoyin']

def load_wx_freq(wx_dir):
    freq={}
    for src in WX_SOURCES:
        p=os.path.join(wx_dir,src+'.dict.yaml')
        if not os.path.exists(p): continue
        for line in open(p,encoding='utf-8'):
            parts=line.rstrip('\n').split('\t')
            if len(parts)>=3 and parts[0] and not parts[0].startswith('#'):
                try:
                    v=int(parts[2])
                    if v>freq.get(parts[0],0): freq[parts[0]]=v
                except: pass
    return freq

def load_simple_freq(path):
    freq={}
    if not os.path.exists(path): return freq
    for line in open(path,encoding='utf-8'):
        parts=line.rstrip('\n').split('\t')
        if len(parts)>=3 and parts[0] and not parts[0].startswith('#'):
            try:
                v=int(parts[2])
                if v>0 and v>freq.get(parts[0],0): freq[parts[0]]=v
            except: pass
    return freq

def zscore(freq):
    """词 -> 标准化分(0-100000)：log频率的z-score，消除库间标尺差异"""
    logs={w:math.log10(v+1) for w,v in freq.items() if v>0}
    if not logs: return {}
    vals=list(logs.values())
    mean=sum(vals)/len(vals)
    std=(sum((x-mean)**2 for x in vals)/len(vals))**0.5 or 1
    return {w:max(0,min(100000,int(50000+(lv-mean)/std*15000))) for w,lv in logs.items()}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--wx',required=True)
    ap.add_argument('--ice',default='/tmp/rime-ice')
    ap.add_argument('--dir',default='cn_dicts/pinyin')
    ap.add_argument('--backup',action='store_true',default=True)
    args=ap.parse_args()

    # 三方词频
    wx=load_wx_freq(args.wx)
    jd=load_simple_freq(os.path.join(args.dir,'base.dict.yaml'))
    ice=load_simple_freq(os.path.join(args.ice,'cn_dicts/base.dict.yaml'))
    print(f'词频源: 简单鹤{len(jd)} / 万象{len(wx)} / 雾凇{len(ice)}')

    jd_s,wx_s,ice_s=zscore(jd),zscore(wx),zscore(ice)

    # 三方融合：都有的取平均(最可信)，两家的取平均*0.92，单家的*0.85
    score={}
    counts={3:0,2:0,1:0}
    for w in set(jd_s)|set(wx_s)|set(ice_s):
        vals=[p[w] for p in (jd_s,wx_s,ice_s) if w in p]
        n=len(vals); counts[n]=counts.get(n,0)+1
        score[w]=int(sum(vals)/n * {3:1.0,2:0.92,1:0.85}[n])
    print(f'三方融合: 三家都有{counts[3]}, 两家{counts[2]}, 单家{counts[1]}, 共{len(score)}')

    files=['base','tencent','8105','moe','words','41448']
    total=matched=0
    for name in files:
        p=os.path.join(args.dir,name+'.dict.yaml')
        if not os.path.exists(p): continue
        if args.backup and not os.path.exists(p+'.bak_orweight'):
            import shutil; shutil.copy(p,p+'.bak_orweight')
        lines=open(p,encoding='utf-8').read().split('\n')
        out=[]; inbody=False; hit=0; cnt=0
        for line in lines:
            if line.strip()=='...':
                inbody=True; out.append(line); continue
            if not inbody or not line or line.startswith('#'):
                out.append(line); continue
            parts=line.split('\t')
            if len(parts)>=2 and parts[0]:
                cnt+=1
                wt=score.get(parts[0])
                if wt is not None and wt>0:
                    code='\t'.join(parts[1:-1]) if len(parts)>2 else parts[1]
                    out.append(f'{parts[0]}\t{code}\t{wt}')
                    hit+=1
                else:
                    out.append(line)
            else:
                out.append(line)
        open(p,'w',encoding='utf-8').write('\n'.join(out))
        print(f'  {name}: {cnt}词条 {hit}赋权')
        total+=cnt; matched+=hit
    print(f'完成: {total}词条中{matched}条赋权')

if __name__=='__main__':
    main()
