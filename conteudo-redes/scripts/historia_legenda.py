#!/usr/bin/env python3
"""Gera legenda .srt com o texto EXATO do roteiro e os tempos da voz. Uso: legenda.py roteiro.json tempos.json texto.json saida.srt"""
import json,sys,re,difflib
J,T,X=(json.load(open(a)) for a in sys.argv[1:4]); out=[]; n=lambda w:re.sub(r'\W','',w.lower())
f=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s//60%60,s%60,round(s%1*1000)%1000)
for b,t0 in J['voz'].items():
    W=X[b].split(); H=T[b]['w']; tm=[None]*len(W)
    for a,i,k in difflib.SequenceMatcher(None,[n(w) for w in W],[n(h[2]) for h in H],autojunk=False).get_matching_blocks():
        for q in range(k): tm[a+q]=(H[i+q][0],H[i+q][1])
    kn=[-1]+[i for i,v in enumerate(tm) if v]+[len(W)]
    for a,z in zip(kn,kn[1:]):
        s=tm[a][1] if a>=0 else 0; e=tm[z][0] if z<len(W) else T[b]['d']
        for q in range(a+1,z): tm[q]=(s+(e-s)*(q-a-1)/(z-a-1),s+(e-s)*(q-a)/(z-a-1))
    g=[]
    for i,w in enumerate(W):
        g.append(i); L=len(' '.join(W[j] for j in g))
        if i==len(W)-1 or w[-1] in '.?!:' and L>9 or L>=74 or (L>44 and w[-1] in ',;'):
            out.append([t0+tm[g[0]][0],t0+tm[g[-1]][1]+.25,' '.join(W[j] for j in g)]); g=[]
for a,b in zip(out,out[1:]): a[1]=min(a[1],b[0]-.02)
def q(s):
    if len(s)<=42: return s
    k=min((i for i,c in enumerate(s) if c==' '),key=lambda i:abs(i-len(s)/2)); return s[:k]+'\n'+s[k+1:]
open(sys.argv[4],'w',encoding='utf8').write('\n'.join(f'{i}\n{f(a)} --> {f(b)}\n{q(s)}\n' for i,(a,b,s) in enumerate(out,1))); print(len(out),max(len(o[2]) for o in out),min(o[1]-o[0] for o in out))
