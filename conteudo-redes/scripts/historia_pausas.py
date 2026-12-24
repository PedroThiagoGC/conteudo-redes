#!/usr/bin/env python3
"""Mede e ajusta as pausas da narracao sem gravar de novo. So estica silencios que ja existem, nunca corta palavra.
Medir:   python3 historia_pausas.py voz/1.wav
Ajustar: python3 historia_pausas.py voz/1.wav saida.wav "5.9=0.9,11.6=0.8"   (momento da pausa = duracao desejada, em segundos)
Depois de ajustar, rode de novo historia_tempos.py: os tempos das palavras mudam."""
import sys,numpy as np
from scipy.io import wavfile
def silencios(x,sr,lim=.012,minimo=.15):
    m=np.abs(x if x.ndim==1 else x.mean(1)); m=m/m.max(); j=max(1,int(sr*.02)); h=max(1,sr//100); q=np.convolve(m,np.ones(j)/j,'same')[::h]<lim; o=[]; r=0
    for i,v in enumerate(list(q)+[False]):
        if v: r+=1
        else:
            if r>=minimo*100 and i-r>5 and i<len(q)-5: o.append(((i-r)/100,r/100))
            r=0
    return o
def ajusta(x,sr,alvos):
    S=silencios(x,sr); f=int(sr*.012); cortes=[]
    for t,d in alvos:
        a,b=min(S,key=lambda s:abs(s[0]+s[1]/2-t))
        if abs(a+b/2-t)>.6: sys.exit(f'nenhum silencio perto de {t}s; pausas em {[round(s[0],2) for s in S]}')
        if d>b: cortes.append((int((a+b/2)*sr),int((d-b)*sr),int(a*sr),int((a+b)*sr)))
    for c,n,a,b in sorted(cortes,reverse=True):   # preenche com o proprio ruido de fundo da pausa
        fundo=x[a+(b-a)//4:b-(b-a)//4]; r=np.linspace(0,1,f); e=np.concatenate([fundo,fundo[::-1]]); e=np.tile(e,n//len(e)+2)[:n].astype(np.float64)
        if n>2*f: e[:f]*=r; e[-f:]*=r[::-1]
        x=np.concatenate([x[:c],e.astype(x.dtype),x[c:]])
    return x
if __name__=='__main__':
    sr,x=wavfile.read(sys.argv[1]); S=silencios(x,sr); v=sorted(d for _,d in S)
    print(len(S),'pausas | do meio %.2f s | maior %.2f s'%(v[len(v)//2],v[-1]) if v else 'sem pausas'); print(' '.join(f'{t:.2f}s({d:.2f})' for t,d in S))
    if len(sys.argv)>3: y=ajusta(x,sr,[tuple(map(float,p.split('='))) for p in sys.argv[3].split(',')]); wavfile.write(sys.argv[2],sr,y); print('de %.1f s para %.1f s'%(len(x)/sr,len(y)/sr))
