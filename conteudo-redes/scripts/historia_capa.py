"""Capa 1280x720. Uso: capa.py imagem "LINHA 1|LINHA 2" "faixa" saida.jpg cx cy fr"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); 
import os,cv2,numpy as np,video_historia as M
a=sys.argv; s=M.img(a[1]); f=M.view(s,float(a[5]),float(a[6]),float(a[7]))
M_=np.float32([[1,0,520],[0,1,0]]); f=cv2.warpAffine(f,M_,(M.W,M.H),borderMode=cv2.BORDER_REPLICATE)
f=cv2.convertScaleAbs(f,alpha=1.12,beta=4); k=np.clip((M.xx-560)/620,0,1)[...,None]; k=k*k*(3-2*k); f=(M.FUNDO*(1-k)+f*k).astype(np.uint8)
f=M.po_de_ouro(f,2.0,420,None,1); f=cv2.multiply(f,M.VIG,scale=1/255)
L=a[2].split('|'); y=250 if a[3] else 330
for i,l in enumerate(L):
    t=250
    while M.larg(M.sprite(l,M.F_TIT,t,(255,206,96) if i==0 else (255,250,238),900))>1130: t-=6
    sp=M.sprite(l,M.F_TIT,t,(255,206,96) if i==0 else (255,250,238),900); M.cola(f,sp,80,y-t*.2); M.cola(f,sp,80,y-t*.2) ; y+=t*1.02
if a[3]:
    sp=M.sprite(a[3],M.F_TIT,64,(255,255,255),800,2,False); cv2.rectangle(f,(80,int(y+36)),(80+M.larg(sp)+56,int(y+136)),(176,34,22),-1); M.cola(f,sp,108,y+46)
cv2.imwrite(a[4],cv2.cvtColor(cv2.resize(f,(1280,720),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR),[1,93])
