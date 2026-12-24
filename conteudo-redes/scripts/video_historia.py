#!/usr/bin/env python3
"""Motor de documentário narrado (1920x1080), sem banco de imagens pago nem IA de vídeo.
Uso: python3 video_historia.py roteiro.json saida.mp4 [--parte 0/2] | roteiro.json prova.jpg --quadros 2.5,8,14
Tipos de cena: cheia, cartao, trio, mapa, numero, titulo, caco, lista, frase, fontes. Veja roteiro de exemplo."""
import cv2, json, sys, os, math, subprocess, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1920,1080,24
BASE='.'
rng=np.random.default_rng(7)
OURO=(236,190,104); CREME=(244,228,196)
def _fonte(nome,*op):
    """fontes livres: pasta fontes/ do projeto, variavel de ambiente ou as do sistema"""
    import glob
    v=os.environ.get('HISTORIA_'+nome); L=[v] if v else []
    for o in op: L+=sorted(glob.glob('fontes/'+o))+sorted(glob.glob('/usr/share/fonts/**/'+o,recursive=True))+sorted(glob.glob('C:/Windows/Fonts/'+o))
    if not L: sys.exit('Fonte nao encontrada. Coloque Montserrat e Lora (.ttf, licenca livre) na pasta fontes/.')
    return L[0]
F_TIT=_fonte('TITULO','Montserrat[[]wght].ttf','Montserrat*Bold.ttf','Montserrat*.ttf','DejaVuSans-Bold.ttf','arialbd.ttf')
F_SER=_fonte('SERIFA','Lora-Variable.ttf','Lora*Bold.ttf','Lora*.ttf','DejaVuSerif-Bold.ttf','georgiab.ttf')
CFG={}
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
@lru_cache(64)
def fonte(p,t,peso=None):
    f=ImageFont.truetype(p,t)
    if peso:
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f
def lut_sepia():
    xs=[0,60,130,200,255]; r=[14,74,160,222,246]; g=[8,46,114,184,222]; b=[4,26,66,124,172]
    i=np.arange(256); return np.stack([np.interp(i,xs,c) for c in (r,g,b)],1).astype(np.uint8)
SEP=lut_sepia()
@lru_cache(8)
def papel(h,w,s=1):
    r=np.random.default_rng(s); a=np.zeros((h,w),np.float32)
    for k,amp in ((6,10),(18,7),(60,5),(240,4)):
        a+=cv2.resize(r.normal(0,1,(max(2,h*k//1080+2),max(2,w*k//1080+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*amp
    return np.clip(236+a,0,255).astype(np.uint8)
@lru_cache(40)
def img(p,cor=.0,corte=0.0,rec=None):
    i=cv2.imread(os.path.join(BASE,p)); assert i is not None,p
    i=cv2.cvtColor(i,cv2.COLOR_BGR2RGB); h,w=i.shape[:2]
    if rec: i=i[int(rec[1]*h):int(rec[3]*h),int(rec[0]*w):int(rec[2]*w)]
    elif corte: i=i[int(corte*h):int((1-corte)*h),int(corte*w):int((1-corte)*w)]
    h,w=i.shape[:2]
    if w>2900: i=cv2.resize(i,(2900,int(h*2900/w)),interpolation=cv2.INTER_AREA)
    elif w<1900:
        k=1900/w; i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
        b=cv2.GaussianBlur(i,(0,0),2.2); i=cv2.addWeighted(i,1.55,b,-.55,0)
    g=cv2.cvtColor(i,cv2.COLOR_RGB2GRAY); g=cv2.createCLAHE(1.6,(8,8)).apply(g)
    g=cv2.multiply(g,papel(*g.shape),scale=1/255)
    s=SEP[g]
    return cv2.addWeighted(s,1-cor,i,cor,0) if cor else s
def view3(src,a,b,e,tilt=.10):
    '''camera com perspectiva: o chao se aproxima mais rapido que o ceu'''
    h,w=src.shape[:2]; cx,cy,fr=[a[i]+(b[i]-a[i])*e for i in range(3)]; vw=min(w,h*W/H)*fr; vh=vw*H/W
    x=min(max(cx*w,vw/2),w-vw/2); y=min(max(cy*h,vh/2),h-vh/2); q=tilt*e*vw/2
    S=np.float32([[x-vw/2,y-vh/2],[x+vw/2,y-vh/2],[x+vw/2-q,y+vh/2],[x-vw/2+q,y+vh/2]])
    return cv2.warpPerspective(src,cv2.getPerspectiveTransform(S,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def _nev():
    a=sum(cv2.resize(np.random.default_rng(k).normal(0,1,(k,k*3)).astype(np.float32),(1440,270),interpolation=cv2.INTER_CUBIC)*g for k,g in ((3,1),(6,.6),(13,.3)))
    a=np.clip((a-a.min())/(a.max()-a.min())*1.7-.75,0,1); a[:, -200:]=a[:, -200:]*np.linspace(1,0,200)+a[:, :200]*0; return (a*np.linspace(.35,1,270)[:,None]*255).astype(np.uint8)
NEV=_nev()
def nevoa(f,t,g=.24):
    x=int(t*13)%940; n=cv2.resize(NEV[:,x:x+480],(W,H),interpolation=cv2.INTER_LINEAR); n=cv2.merge([cv2.convertScaleAbs(n,alpha=g*c) for c in (1,.86,.66)])
    return cv2.add(f,cv2.multiply(n,255-f,scale=1/255))
# ---------- transicoes
def _ruido(s,ks):
    q=np.random.default_rng(s); a=sum(cv2.resize(q.normal(0,1,(k,k*2)).astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_CUBIC)*g for k,g in ks); return (a-a.min())/(a.max()-a.min())
_yy,_xx=np.mgrid[0:H//2,0:W//2].astype(np.float32); _r=np.hypot((_xx-W/4)/(W/4),(_yy-H/4)/(H/4)); _r/=_r.max()
QUE=_ruido(21,((5,1),(14,.5),(45,.22),(150,.09))); QUE=np.clip(.62*QUE+.38*(1-_r),0,1); QUE=(QUE-QUE.min())/(QUE.max()-QUE.min())
TIN=_ruido(33,((4,.8),(11,.5),(34,.25),(110,.1))); TIN=.42*TIN+.58*_r; TIN=(TIN-TIN.min())/(TIN.max()-TIN.min())
def mistura(a,b,m):
    m=cv2.merge([m]*3); return cv2.add(cv2.multiply(a,255-m,scale=1/255),cv2.multiply(b,m,scale=1/255))
def m8(x): return cv2.resize((np.clip(x,0,1)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR)
def transicao(tp,A,B,x):
    if tp=='queima':
        d=x*1.28-.14-QUE; f=mistura(A,B,m8(d/.018)); esc=m8(1-np.abs(d+.035)/.05); f=cv2.multiply(f,255-cv2.merge([esc]*3),scale=1/255)
        g=np.clip(1-np.abs(d+.004)/.011,0,1); g8=(g*255).astype(np.uint8); gl=cv2.GaussianBlur(cv2.resize(g8,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3.2)
        g8=cv2.resize(g8,(W,H)); gl=cv2.resize(gl,(W,H)); return cv2.add(f,cv2.merge([cv2.addWeighted(g8,p,gl,q,0) for p,q in ((1,1.5),(.62,.62),(.2,.12))]))
    if tp=='tinta':
        d=x*1.3-.12-TIN; f=mistura(A,B,m8(d/.10)); e=m8((1-np.abs(d-.02)/.075)*.55); return cv2.multiply(f,255-cv2.merge([e]*3),scale=1/255)
    if tp in('passa','passa_e'):
        s=1 if tp=='passa' else -1; e=x**3*4 if x<.5 else 1-(2-2*x)**3/2; o=int(e*W); v=12*x*x if x<.5 else 6*(2-2*x)**2/2; k=int(min(260,v*W/FPS/.75*.55))|1
        f=np.empty_like(A)
        if s>0: f[:,:W-o]=A[:,o:]; f[:,W-o:]=B[:,:o]
        else: f[:,o:]=A[:,:W-o]; f[:,:o]=B[:,W-o:]
        return cv2.blur(f,(k,1),borderType=cv2.BORDER_REPLICATE) if k>3 else f
    if tp=='mergulho':
        e=ease(x); za=1+.55*e; zb=1.35-.35*(1-(1-x)**3)
        z=lambda i,k:cv2.warpAffine(i,np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]),(W,H),flags=cv2.INTER_LINEAR); f=cv2.addWeighted(z(A,za),1-ease((x-.2)/.6),z(B,zb),ease((x-.2)/.6),0)
        q=math.sin(math.pi*x)*5; 
        if q>.6: f=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),q/2.2),(W,H)) if q>2.6 else cv2.GaussianBlur(f,(0,0),q)
        return f
    if tp=='luz':
        f=cv2.addWeighted(A,1-ease((x-.3)/.4),B,ease((x-.3)/.4),0); c=-.35+1.7*x; g=np.exp(-((_xx/(W/2)+.25*(_yy/(H/2)-.5)-c)/.24)**2)*math.sin(math.pi*x)
        return cv2.add(f,cv2.merge([m8(g*k) for k in (1,.72,.34)]))
    a=ease(x); return cv2.addWeighted(A,1-a,B,a,0)
DUR=dict(queima=1.05,tinta=1.0,passa=.6,passa_e=.6,mergulho=.75,luz=.9)
def view(src,cx,cy,fr):
    h,w=src.shape[:2]; vw=min(w,h*W/H)*fr; vh=vw*H/W
    x=min(max(cx*w,vw/2),w-vw/2)-vw/2; y=min(max(cy*h,vh/2),h-vh/2)-vh/2; k=W/vw
    return cv2.warpAffine(src,np.float32([[k,0,-x*k],[0,k,-y*k]]),(W,H),flags=cv2.INTER_LINEAR if k<1.3 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# ---------- fixos
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rr=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))
VIG=np.repeat(np.clip(255*(1-.62*np.clip(rr-.35,0,1)**1.5),0,255).astype(np.uint8)[...,None],3,2)
def fundo_escuro():
    a=np.clip(1-rr*.95,0,1)[...,None]; t=cv2.resize(rng.normal(0,1,(14,24)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
    return np.clip(np.array([9,5,4])+a*np.array([72,33,18])*(1+.16*t),0,255).astype(np.uint8)
FUNDO=fundo_escuro()
GRAO=[cv2.resize(np.clip(rng.normal(128,17,(H//2+40,W//2+40)),0,255).astype(np.uint8),(W+80,H+80),interpolation=cv2.INTER_LINEAR) for _ in range(5)]
N=90; EMB=np.stack([rng.uniform(0,W,N),rng.uniform(0,H,N),rng.uniform(18,70,N),rng.uniform(1.0,3.2,N),rng.uniform(0,6.28,N),rng.uniform(.35,1,N)],1)
def brasas(f,t,forca=1.0,n=N):
    q=np.zeros((H//2,W//2,3),np.uint8)
    for x,y,v,r,p,b in EMB[:n]:
        Y=(y-v*t)%(H+40)-20; X=x+28*math.sin(t*.6+p); a=b*(.55+.45*math.sin(t*2.3+p*3))*forca
        if a>.05: cv2.circle(q,(int(X*4),int(Y*4)),max(3,int(r*4)),(int(255*a),int(150*a),int(52*a)),-1,cv2.LINE_AA,3)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),2.4),(W,H))
    f=cv2.add(f,cv2.resize(q,(W,H))); return cv2.addWeighted(f,1,g,1.6,0)
def acabamento(f,n):
    g=GRAO[n%5]; ox,oy=(n*37)%80,(n*53)%80; g=g[oy:oy+H,ox:ox+W]; g=cv2.merge([g,g,g])
    f=cv2.addWeighted(f,1,g,.42,-54); return cv2.multiply(f,VIG,scale=1/255)
# ---------- texto
@lru_cache(300)
def sprite(txt,fp,tam,cor,peso=None,esp=0,sombra=True):
    f=fonte(fp,tam,peso); d=ImageDraw.Draw(Image.new('L',(4,4)))
    if esp: w=int(sum(d.textlength(c,font=f)+esp for c in txt)-esp)
    else: w=int(d.textlength(txt,font=f))
    a,b=f.getmetrics(); P=30; im=Image.new('L',(w+2*P,a+b+2*P),0); d=ImageDraw.Draw(im); x=P
    if esp:
        for c in txt: d.text((x,P),c,font=f,fill=255); x+=d.textlength(c,font=f)+esp
    else: d.text((P,P),txt,font=f,fill=255)
    m=np.asarray(im); s=np.clip(cv2.GaussianBlur(m,(0,0),7).astype(np.int32)*2,0,215).astype(np.uint8) if sombra else np.zeros_like(m)
    return m,s,cor
def cola(f,sp,x,y,a=1.0,rev=1.0):
    m,s,cor=sp; h,w=m.shape; x=int(x-30); y=int(y-30)
    x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    m=m[y0-y:y1-y,x0-x:x1-x]; s=s[y0-y:y1-y,x0-x:x1-x]; r=f[y0:y1,x0:x1].astype(np.float32)
    k=a
    if rev<1: k=a*np.clip((rev*(w+120)-(np.arange(x0-x,x1-x)))/120,0,1)[None,:]
    s=(s*k/255*.8)[...,None]; m=(m*k/255)[...,None]
    r=r*(1-s); r=r*(1-m)+np.array(cor,np.float32)*m; f[y0:y1,x0:x1]=r.astype(np.uint8)
def larg(sp): return sp[0].shape[1]-60
def centro(f,sp,y,a=1,rev=1,cx=W/2): cola(f,sp,cx-larg(sp)/2,y,a,rev)
def etiqueta(f,txt,u,d):
    a=ease((u-.35)/.5)*ease((d-u)/.4); sp=sprite(txt.upper(),F_TIT,28,CREME,700,4); w=min(W,larg(sp)+420)
    r=f[0:230,0:w].astype(np.float32); m=np.clip(1.25-np.hypot(np.maximum(0,xx[:230,:w]-larg(sp)*.75)/(330),(yy[:230,:w]-96)/118),0,1)**1.2*.86*a; f[0:230,0:w]=(r*(1-m[...,None])).astype(np.uint8)
    cv2.rectangle(f,(84,78),(88,78+int(34*a)),OURO,-1); cola(f,sp,106,79,a,ease((u-.35)/1.0))
def capitulo(f,txt,u):
    a=ease((u-.2)/.5)*ease((3.4-u)/.5)
    if a<=0: return
    n,t=txt.split('|'); s1=sprite(n,F_TIT,24,OURO,700,8); s2=sprite(t,F_SER,58,CREME,600)
    ov=f[H-330:H].astype(np.float32); g=np.linspace(0,.82,330)[:,None,None]*a; f[H-330:H]=(ov*(1-g)).astype(np.uint8)
    cola(f,s1,106,H-214,a); cola(f,s2,104,H-178,a,ease((u-.3)/1.1)); cv2.line(f,(106,H-86),(106+int(260*ease((u-.4)/1.2)),H-86),OURO,2,cv2.LINE_AA)
# ---------- mapa
def le_mapa():
    j=json.load(open(CFG['mapa_base'])); s,t=j['transform']['scale'],j['transform']['translate']; A=[]
    for a in j['arcs']: A.append(np.cumsum(np.array(a,float),0)*s+t)
    P=[]
    for g in j['objects']['land']['geometries']:
        for pol in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
            for k,ring in enumerate(pol):
                pts=np.concatenate([A[i] if i>=0 else A[~i][::-1] for i in ring]).copy()
                if pts[:,1].mean()<-62: continue
                dx=np.diff(pts[:,0]); pts[1:,0]+=np.cumsum(np.where(dx>180,-360,np.where(dx<-180,360,0))); P.append((k,pts,pts.min(0),pts.max(0)))
    return P
MAPA=None
MAR=np.array([30,19,13],np.uint8); 
def mapa(c,u,d):
    global MAPA
    if MAPA is None: MAPA=le_mapa()
    v0,v1=c['de'],c.get('para',c['de']); e=ease(u/max(.1,c.get('viagem',d*.9)))
    lg0,lg1=math.log(v0[2]),math.log(v1[2]); wd=math.exp(lg0+(lg1-lg0)*e)*(1-.02*u/d); cx=v0[0]+(v1[0]-v0[0])*e; cy=v0[1]+(v1[1]-v0[1])*e
    k=W/wd; ky=k*1.08
    pr=lambda lo,la:(W/2+(lo-cx)*k,H/2-(la-cy)*ky)
    f=np.empty((H,W,3),np.uint8); f[:]=(33,20,14)
    stp=30 if wd>120 else 10 if wd>40 else 5
    for lo in range(-180,360,stp):
        x=int(pr(lo,0)[0]); 
        if 0<=x<W: cv2.line(f,(x,0),(x,H),(52,34,24),1)
    for la in range(-90,91,stp):
        y=int(pr(0,la)[1]); 
        if 0<=y<H: cv2.line(f,(0,y),(W,y),(52,34,24),1)
    L=[];O=[]
    for off in (-360,0,360):
        for kk,p,mn,mx in MAPA:
            if (mx[0]+off-cx)*k<-W/2 or (mn[0]+off-cx)*k>W/2 or (mx[1]-cy)*ky<-H/2 or (mn[1]-cy)*ky>H/2: continue
            if (mx-mn).max()*k<2: continue
            q=np.stack([W/2+(p[:,0]+off-cx)*k,H/2-(p[:,1]-cy)*ky],1); L.append(np.round(np.clip(q,-9000,9000)*8).astype(np.int32)); O.append(kk)
    cost=np.zeros((H//4,W//4),np.uint8); cv2.polylines(cost,[(a/32).astype(np.int32) for a in L],True,255,3); cost=cv2.resize(cv2.GaussianBlur(cost,(0,0),5),(W,H)); f=cv2.add(f,cv2.merge([cost//4,cost//7,cost//14]))
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,L,255,cv2.LINE_AA,3)
    terra=cv2.merge([cv2.multiply(papel(H,W,3),papel(H,W,3),scale=x/255) for x in (.70,.50,.30)])
    m3=cv2.merge([m,m,m]); f=cv2.add(cv2.multiply(f,255-m3,scale=1/255),cv2.multiply(terra,m3,scale=1/255))
    cv2.polylines(f,L,True,(226,178,104),1,cv2.LINE_AA,3)
    for r in c.get('rotas',[]):
        e=ease((u-r.get('t',0))/r.get('dur',2.5)); P=np.array([pr(*p) for p in r['pts']]); 
        if e<=0: continue
        s=np.linspace(0,len(P)-1,90); C=np.stack([np.interp(s,range(len(P)),P[:,i]) for i in (0,1)],1)
        for _ in range(12): C[1:-1]=(C[:-2]+C[2:]+2*C[1:-1])/4
        n=int(89*e)
        for i in range(0,n,2): cv2.line(f,tuple(np.int32(C[i]*8)),tuple(np.int32(C[min(i+1,89)]*8)),OURO,4,cv2.LINE_AA,3)
        cv2.circle(f,tuple(np.int32(C[n]*8)),9*8,CREME,-1,cv2.LINE_AA,3)
    for p in c.get('pinos',[]):
        a=ease((u-p.get('t',.3))/.45); 
        if a<=0: continue
        x,y=pr(p['p'][0],p['p'][1]); pu=(u*.8)%1; X=(int(x*8),int(y*8))
        if p.get('area'):
            q=np.zeros((H//4,W//4),np.uint8); cv2.ellipse(q,(int(x*2),int(y*2)),(int(p['area'][0]*k*2),int(p['area'][1]*ky*2)),p.get('ang',0),0,360,255,-1,cv2.LINE_AA,3)
            q=cv2.resize(cv2.GaussianBlur(q,(0,0),13),(W,H)); g=(.62+.12*math.sin(u*3))*a; f=cv2.add(f,cv2.merge([cv2.convertScaleAbs(q,alpha=g*v) for v in (.62,.36,.08)]))
        elif p.get('x') is None and p.get('lado')!='c':
            ov=f.copy(); cv2.circle(ov,X,int((14+46*pu)*8),OURO,3,cv2.LINE_AA,3); f=cv2.addWeighted(f,1-(1-pu)*a,ov,(1-pu)*a,0)
            cv2.circle(f,X,int(11*a*8),(255,214,130),-1,cv2.LINE_AA,3); cv2.circle(f,X,int(5*a*8),(70,30,14),-1,cv2.LINE_AA,3)
        if p.get('x') is not None:
            e=ease((u-p['x'])/.22); r=26
            if e>0:
                for q,(a0,b0) in enumerate((((-r,-r),(r,r)),((r,-r),(-r,r)))):
                    e2=ease((u-p['x']-q*.12)/.2); cv2.line(f,(int(x+a0[0]),int(y+a0[1])),(int(x+a0[0]+(b0[0]-a0[0])*e2),int(y+a0[1]+(b0[1]-a0[1])*e2)),(214,56,34),9,cv2.LINE_AA)
            else: cv2.circle(f,X,int(11*a*8),(255,214,130),-1,cv2.LINE_AA,3)
        if p.get('n'):
            sp=sprite(p['n'],F_TIT,p.get('tam',34),p.get('cor') and tuple(p['cor']) or CREME,700,2); l=p.get('lado','d')
            if l=='d': cola(f,sp,x+30,y-22,a)
            elif l=='e': cola(f,sp,x-30-larg(sp),y-22,a)
            elif l=='c': cola(f,sp,x-larg(sp)/2,y-p.get('tam',34)*.62,a)
            else: cola(f,sp,x-larg(sp)/2,y+(26 if l=='b' else -72),a)
    return f
# ---------- cartao
@lru_cache(40)
def cartao_img(p,cor,rec,mw,mh):
    s=img(p,cor,0.0,rec); h,w=s.shape[:2]; k=min(mw/w,mh/h); s=cv2.resize(s,(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA)
    B=22; h,w=s.shape[:2]; c=np.empty((h+2*B,w+2*B,3),np.uint8); pp=papel(h+2*B,w+2*B,5); c[:]=cv2.merge([cv2.multiply(pp,pp,scale=x/255) for x in (.97,.86,.66)])
    c[B:B+h,B:B+w]=s; cv2.rectangle(c,(B-5,B-5),(B+w+4,B+h+4),(104,68,36),1,cv2.LINE_AA)
    e=np.zeros((h+2*B,w+2*B),np.float32); cv2.rectangle(e,(0,0),(w+2*B-1,h+2*B-1),1,26); e=cv2.GaussianBlur(e,(0,0),16)[...,None]*.42
    return (c*(1-e)+np.array([70,38,16])*e).astype(np.uint8)
def poe(f,c,cx,cy,k,ang,a):
    h,w=c.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),ang,k); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    lay=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR); m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H))
    sm=cv2.resize(cv2.GaussianBlur(cv2.resize(np.roll(m,(26,18),(0,1)),(W//8,H//8)),(0,0),4),(W,H))
    f=cv2.multiply(f,255-cv2.merge([(sm*.75*a).astype(np.uint8)]*3),scale=1/255); m=(m*a).astype(np.uint8); m=cv2.merge([m]*3)
    return cv2.add(cv2.multiply(f,255-m,scale=1/255),cv2.multiply(lay,m,scale=1/255))
# ---------- cenas
def caco_base():
    r=np.random.default_rng(5); w,h=1080,700
    P=np.array([(60,150),(300,46),(520,84),(760,30),(1010,170),(1040,400),(900,610),(640,672),(420,640),(170,560),(34,350)],float)
    Q=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]
        for t in np.linspace(0,1,14,endpoint=False): Q.append(a+(b-a)*t+r.normal(0,3.2,2))
    Q=np.array(Q); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(Q*8)],255,cv2.LINE_AA,3)
    n=sum(cv2.resize(r.normal(0,1,(max(2,h//k),max(2,w//k))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a for k,a in ((240,12),(60,8),(14,4),(3,2.2)))
    alt=cv2.GaussianBlur(m,(0,0),13).astype(np.float32)/255; gx=cv2.Sobel(alt+n/420,cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(alt+n/420,cv2.CV_32F,0,1,ksize=5)
    luz=np.clip(1+(gx*.9+gy*1.1)*1.0,.25,1.75)[...,None]; c=np.clip((np.array([196,146,104])+n[...,None]*np.array([1,.85,.7]))*luz,0,255).astype(np.uint8)
    return c,m
CACO=None
def cena(c,u,d,T):
    t=c['tipo']; esc=False
    if t=='cheia':
        s=img(c['img'],c.get('cor',0),c.get('corte',0),tuple(c['rec']) if c.get('rec') else None)
        a,b=c.get('de',[.5,.5,.98]),c.get('para',[.5,.5,.82]); e=u/d; e=e*.7+ease(e)*.3
        f=nevoa(view3(s,a,b,e,c.get('prof',.10)),T,c.get('nevoa',.22))
        if c.get('escuro'): f=cv2.convertScaleAbs(f,alpha=1-c['escuro'])
        f=brasas(f,T,.55,34)
    elif t in('cartao','trio'):
        f=brasas(FUNDO.copy(),T)
        if t=='cartao':
            tem=c.get('txt'); K=cartao_img(c['img'],c.get('cor',0),tuple(c['rec']) if c.get('rec') else None,c.get('mw',1000 if tem else 1300),c.get('mh',800))
            e=ease(u/.7); cx=c.get('cx',640 if tem else W/2); s=c.get('dir',1)
            f=poe(f,K,cx-s*(1-e)*160,H/2-8*u/d*2,.93+.07*e+.05*u/d,s*(-1.6+1.1*u/d),e)
            if tem:
                x=c.get('tx',1210); y=H/2-90
                for i,l in enumerate(tem): 
                    sp=sprite(l,F_SER if i==0 else F_TIT,72 if i==0 else 32,CREME if i==0 else OURO,600,0 if i==0 else 2); cola(f,sp,x,y+(i and 58+i*52),ease((u-.35-.25*i)/.6),ease((u-.35-.25*i)/.9))
        else:
            n=len(c['itens']); 
            for i,it in enumerate(c['itens']):
                e=ease((u-it['t'])/.5)
                if e<=0: continue
                K=cartao_img(it['img'],it.get('cor',0),tuple(it['rec']) if it.get('rec') else None,540,600); cx=W/2+(i-(n-1)/2)*(720 if n==2 else 600)
                f=poe(f,K,cx,H/2-40+(1-e)*70,.9+.1*e+.02*u/d,(-1.8,1.1,-.8,1.6)[i%4],e); centro(f,sprite(it['n'],F_SER,50,CREME,600),H/2+320,e,1,cx)
    elif t=='mapa': f=brasas(mapa(c,u,d),T,.35,24)
    elif t in('numero','titulo','frase','lista','fontes'):
        f=FUNDO.copy(); chuva=c.get('ouro',0)
        if chuva: f=po_de_ouro(f,u,chuva,c.get('some'),d)
        f=brasas(f,T,1.0)
        if t=='numero':
            e=ease(u/c.get('conta',1.3)); v=int(round(c['v0']+(c['v']-c['v0'])*e)); 
            centro(f,sprite(c.get('pre','')+(f'{v:,}'.replace(',','.') if c.get('mil') else str(v)),F_SER,300,OURO,700),H/2-270,ease(u/.4)); centro(f,sprite(c['sub'].upper(),F_TIT,50,CREME,600,10),H/2+110,ease((u-.4)/.5),ease((u-.4)/.9))
            if c.get('ref'): centro(f,sprite(c['ref'],F_TIT,28,(196,158,108),500,4),H/2+210,ease((u-.9)/.5))
        elif t=='titulo':
            a=ease((u-c.get('t',.2))/.9); 
            if c.get('some') is not None: a*=1-ease((u-c['some'])/1.4)
            tam=c.get('tam',330); sp=sprite(c['txt'],F_SER,tam,OURO,700,c.get('esp',40)); g=np.zeros((H//4,W//4),np.uint8)
            centro(f,sp,H/2-tam*.72,a,ease((u-c.get('t',.2))/1.5))
            if c.get('sub'): centro(f,sprite(c['sub'].upper(),F_TIT,36,CREME,500,12),H/2+tam*.62+c.get('dy',0),ease((u-c.get('t',.2)-.8)/.7)*a)
        elif t=='frase':
            y=H/2-len(c['linhas'])*50-20
            TL=c.get('tl') or [.2+i*.8 for i in range(len(c['linhas']))]
            for i,l in enumerate(c['linhas']): centro(f,sprite(l,F_SER,76,CREME,500),y+i*108,ease((u-TL[i])/.6),ease((u-TL[i])/1.1))
            if c.get('ref'): centro(f,sprite(c['ref'].upper(),F_TIT,32,OURO,600,6),y+len(c['linhas'])*108+40,ease((u-max(1.0,TL[-1]+.5))/.6))
        elif t=='lista':
            centro(f,sprite(c['tit'].upper(),F_TIT,34,OURO,700,10),200,ease(u/.4)); cv2.line(f,(W//2-120,268),(W//2+120,268),OURO,2)
            for i,l in enumerate(c['itens']):
                e=ease((u-(c['ti'][i] if c.get('ti') else .5+.35*i))/.45); um=len(c['itens'])<=3; col=0 if um else i%2; ln=i if um else i//2; X0=(700,0) if um else (430,1130); cola(f,sprite(l,F_SER,66,CREME,600),X0[col]-(1-e)*40,370+ln*150,e); cv2.circle(f,(X0[col]-48,370+ln*150+46),int(8*e),OURO,-1,cv2.LINE_AA)
        else:
            centro(f,sprite(c['tit'].upper(),F_TIT,30,OURO,700,10),150,ease(u/.4))
            for i,l in enumerate(c['linhas']): centro(f,sprite(l,F_TIT,29,CREME,400),240+i*58,ease((u-.2-.07*i)/.4))
    elif t=='caco':
        global CACO
        if CACO is None: CACO=caco_base()
        f=brasas(FUNDO.copy(),T,.7); K,m=CACO; h,w=m.shape; k=c.get('k0',.95)+(c.get('k1',1.08)-c.get('k0',.95))*u/d; an=-3+2.2*u/d; e=ease(u/.6)
        M=cv2.getRotationMatrix2D((w/2,h/2),an,k); M[0,2]+=W/2-w/2; M[1,2]+=H/2-h/2-20
        K2=K.copy()
        for i,l in enumerate(c.get('escrita',[])):
            q=ease((u-l['t'])/1.1)
            if q>0:
                fo=fonte(F_SER,l.get('tam',74),600); im=Image.new('L',(w,h),0); dd=ImageDraw.Draw(im); lw=dd.textlength(l['x'],font=fo); dd.text((w/2-lw/2,l['y']),l['x'],font=fo,fill=255)
                a=np.asarray(im).astype(np.float32)/255; a*=np.clip((q*(lw+120)-(np.arange(w)-(w/2-lw/2)))/90,0,1); hi=np.roll(a,(3,3),(0,1)); K2=np.clip(K2*(1+.35*hi[...,None])*(1-.95*a[...,None]),0,255).astype(np.uint8)
        lay=cv2.warpAffine(K2,M,(W,H)); mm=cv2.warpAffine(m,M,(W,H)); sm=cv2.resize(cv2.GaussianBlur(cv2.resize(np.roll(mm,(40,26),(0,1)),(W//8,H//8)),(0,0),5),(W,H))
        f=cv2.multiply(f,255-cv2.merge([(sm*.8*e).astype(np.uint8)]*3),scale=1/255); mm=cv2.merge([(mm*e).astype(np.uint8)]*3); f=cv2.add(cv2.multiply(f,255-mm,scale=1/255),cv2.multiply(lay,mm,scale=1/255))
    if t in('cheia','cartao','trio'): f=f.copy()
    if c.get('marca_x') is not None and u>c['marca_x']:
        r=230
        for q,(a0,b0) in enumerate((((-r,-r),(r,r)),((r,-r),(-r,r)))):
            e2=ease((u-c['marca_x']-q*.13)/.2)
            if e2>0: cv2.line(f,(W//2+a0[0],H//2+a0[1]),(int(W/2+a0[0]+(b0[0]-a0[0])*e2),int(H/2+a0[1]+(b0[1]-a0[1])*e2)),(204,46,28),34,cv2.LINE_AA)
    return f
PO=np.random.default_rng(3); PO=np.stack([PO.uniform(0,W,1500),PO.uniform(-H,H,1500),PO.uniform(120,420,1500),PO.uniform(.8,3.4,1500),PO.uniform(0,6.28,1500)],1)
def po_de_ouro(f,u,n,some,d):
    q=np.zeros((H,W,3),np.uint8)
    for x,y,v,r,p in PO[:n]:
        Y=(y+v*u)%(H+20)-10; b=.35+.65*abs(math.sin(u*4+p)); X=x+18*math.sin(u+p)
        cv2.circle(q,(int(X*8),int(Y*8)),int(r*8),(int(255*b),int(196*b),int(92*b)),-1,cv2.LINE_AA,3)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(q,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),3),(W,H)); return cv2.addWeighted(cv2.add(f,q),1,g,1.3,0)
def quadro(C,n):
    T=n/FPS; i=max(k for k,c in enumerate(C) if c['ini']<=T+1e-6); c=C[i]
    def r(q):
        z=C[(C.index(q)+1)%len(C)]; d=q['fim']-q['ini']+DUR.get(z.get('tr'),.6); u=T-q['ini']; f=acabamento(cena(q,u,d,T),n)
        if q.get('etq'): etiqueta(f,q['etq'],u,d)
        if q.get('cap'): capitulo(f,q['cap'],u)
        return f
    f=r(c); u=T-c['ini']; X=DUR.get(c.get('tr'),.6)
    if i and u<X: f=transicao(c.get('tr'),r(C[i-1]),f,u/X)
    fim=C[-1]['fim']; k=min(1,T/.5,(fim-T)/.9)
    return f if k>=1 else cv2.convertScaleAbs(f,alpha=max(0,k))
def main():
    global BASE,CFG
    J=json.load(open(sys.argv[1],encoding='utf8')); CFG=J; BASE=os.path.dirname(os.path.abspath(sys.argv[1])); CFG['mapa_base']=os.path.join(BASE,J['mapa_base']); C=J['cenas']
    if '--quadros' in sys.argv:
        ts=[float(x) for x in sys.argv[sys.argv.index('--quadros')+1].split(',')]; I=[cv2.resize(quadro(C,int(t*FPS)),(640,360),interpolation=cv2.INTER_AREA) for t in ts]
        while len(I)%4: I.append(np.zeros((360,640,3),np.uint8))
        cv2.imwrite(sys.argv[2],cv2.cvtColor(np.vstack([np.hstack(I[k:k+4]) for k in range(0,len(I),4)]),cv2.COLOR_RGB2BGR)); return
    a,b=0,int(C[-1]['fim']*FPS)
    if '--parte' in sys.argv: k,n=map(int,sys.argv[sys.argv.index('--parte')+1].split('/')); a,b=b*k//n,b*(k+1)//n
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-b:v','8M','-maxrate','13M','-bufsize','16M','-pix_fmt','yuv420p','-g','48',sys.argv[2]],stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    for n in range(a,b): p.stdin.write(quadro(C,n).tobytes())
    p.stdin.close(); p.wait(); print('ok',sys.argv[2],b-a)
if __name__=='__main__': main()
