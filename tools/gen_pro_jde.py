#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把万象原始词库（词\t全拼\t权重）转成 pro 格式（词\t拼音;简单鹤字根码\t权重）。
字根码来自 jdh_cf.txt（简单鹤字根图 V9）。
用法: python3 tools/gen_pro_jde.py --src-dir /workspace/rime-wanxiang-data/dicts --out-dir cn_dicts/wxjde --gen /workspace/jdh_cf.txt
"""
import argparse, re, os

def load_gen(path):
    gen={}
    for line in open(path,encoding='utf-8'):
        p=line.rstrip('\n').split('\t')
        if len(p)<2: continue
        mm=re.search(r'¦([a-z]+)〕',p[1])
        if mm: gen[p[0]]=mm.group(1)
    return gen

def convert(word, pinyin, gen):
    syls=pinyin.split()
    chars=list(word)
    if len(syls)!=len(chars): return None
    parts=[]
    for ch,sy in zip(chars,syls):
        root=gen.get(ch)
        if not root: return None
        parts.append(sy+';'+root)
    return ' '.join(parts)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--src-dir',required=True)
    ap.add_argument('--out-dir',required=True)
    ap.add_argument('--gen',default='/workspace/jdh_cf.txt')
    args=ap.parse_args()

    gen=load_gen(args.gen)
    os.makedirs(args.out_dir,exist_ok=True)
    files=['zi','jichu','cuoyin','duoyin','diming','mingren','yiren']
    total=0; ok=0
    for name in files:
        src=os.path.join(args.src_dir,name+'.dict.yaml')
        if not os.path.exists(src):
            print(f'跳过不存在: {src}'); continue
        lines=open(src,encoding='utf-8').read().split('\n')
        idx=next(i for i,l in enumerate(lines) if l.strip()=='...')
        header=lines[:idx+1]
        out=[]
        cnt=0; skipped=0
        for line in lines[idx+1:]:
            if not line or line.startswith('#'):
                continue
            p=line.split('\t')
            if len(p)<2: continue
            word,py=p[0],p[1]
            wt=p[2] if len(p)>2 else '0'
            conv=convert(word,py,gen)
            if conv is None:
                skipped+=1; continue
            out.append(f'{word}\t{conv}\t{wt}')
            cnt+=1
        # 写 pro 文件，保留头部但改 name 加 _pro
        hdr='\n'.join(header).replace(f'name: {name}',f'name: {name}_jde')
        dst=os.path.join(args.out_dir,f'{name}.pro.dict.yaml')
        open(dst,'w',encoding='utf-8').write(hdr+'\n'+'\n'.join(out)+'\n')
        print(f'{name}: {cnt} 条转换, {skipped} 跳过 -> {dst}')
        total+=cnt; ok+=1
    print(f'完成: {ok} 个词库, {total} 条')

if __name__=='__main__':
    main()
