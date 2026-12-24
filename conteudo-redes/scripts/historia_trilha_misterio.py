#!/usr/bin/env python3
"""Trilha original de misterio historico (sem banco de musicas): bordao, cordas, piano distante, palheta, pulso e subidas.
Uso: python3 historia_trilha_misterio.py roteiro.json pasta_voz saida.wav [abaixamento 0.64] [volume 0.083]
No roteiro, "forca" (opcional) da a tensao de cada bloco: {"1":1,"5":1.1}. "claros" lista os blocos com harmonia mais aberta."""
import json,sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
SR=48000; J=json.load(open(sys.argv[1])); N=int(J['total']*SR); r=np.random.default_rng(4); mus=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32)
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x)
def poe(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0 or i>=len(b): return
    x=x[:len(b)-i]; b[i:i+len(x),0]+=x*g*np.sqrt(.5*(1-pan)); b[i:i+len(x),1]+=x*g*np.sqrt(.5*(1+pan))
def corda(m,d=3.2,br=.5):
    n=int(SR/hz(m)); e=filt(r.uniform(-1,1,n),2600+2500*br); o=np.zeros(int(d*SR)); o[:n]=e
    # Karplus-Strong por blocos do periodo
    for k in range(n,len(o),n):
        a=o[k-n:k]; b=.996*(.5*a+.5*np.roll(a,1)); o[k:k+n]=b[:len(o)-k]
    return o*np.exp(-np.arange(len(o))/SR*.8)*np.minimum(1,(len(o)-np.arange(len(o)))/2400)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR; o=np.zeros((len(t),2))
    for m in ms:
        for c,dt in ((0,.9975),(1,1.0025)):
            f=hz(m)*dt; v=1+.003*np.sin(2*np.pi*(4.1+c*.3)*t)
            o[:,c]+=sum(np.sin(2*np.pi*f*h*t+h)*a for h,a in ((1,1),(2,.42),(3,.24),(4,.12),(5,.06)))*(.8+.2*np.sin(2*np.pi*.11*t+m))
    e=np.minimum(1,t/2.6)*np.minimum(1,(d-t)/2.8); return (o*e[:,None]).astype(np.float32)
def tambor(f=62,d=1.3): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22*4))*np.exp(-t*4.2)+filt(r.normal(0,1,len(t)),900)*np.exp(-t*38)*.5
def sopro(d=1.1,a=300,b=2600):
    n=int(d*SR); x=r.normal(0,1,n); e=np.sin(np.pi*np.linspace(0,1,n))**2; lo=filt(x,a); hi=filt(x,b); k=np.linspace(0,1,n); return (lo*(1-k)*2+hi*k*.55)*e
def brilho(d=2.6):
    o=np.zeros(int(d*SR))
    for _ in range(34):
        i=int(r.uniform(0,.62)**1.1*len(o)); f=r.choice([2349,2794,3136,3520,4186,4699,5588])*r.uniform(.995,1.005); t=np.arange(min(len(o)-i,int(.8*SR)))/SR; o[i:i+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t*9)*r.uniform(.2,1)
    return o
def fogo(d=1.7):
    n=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,n)**.7); o=filt(r.normal(0,1,n),1400)*.22
    for _ in range(80):
        i=int(r.uniform(0,.95)*n); m=min(n-i,int(r.uniform(.002,.012)*SR)); o[i:i+m]+=r.normal(0,1,m)*np.exp(-np.arange(m)/(m/4))*r.uniform(.2,1)
    return filt(o,7000)*e
# ---------- misterio historico: re com cor do Oriente (mi bemol, fa sustenido de passagem), bordao grave, cordas, piano distante, sopro de palheta, pulso
T_=J['total']; V=J['voz']; ORD=sorted(V,key=lambda k:V[k]); INI=[V[k] for k in ORD]+[T_]
def serra(f,n,h=14,ph=0): 
    t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f if np.ndim(f) else np.full(n,f))/SR; return sum(np.sin(w*k+ph*k)/k for k in range(1,h+1) if (np.max(f)*k)<9000)
def cordas(ms,d,brilhoq=1100):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2),np.float32)
    for m in ms:
        for q in range(4):
            f=hz(m)*(1+r.uniform(-.0032,.0032))*(1+.0028*np.sin(2*np.pi*r.uniform(4.3,5.6)*t+r.uniform(0,6))); x=serra(f,n,10,r.uniform(0,6)); p=(-.7,-.25,.3,.7)[q]; o[:,0]+=x*np.sqrt(.5*(1-p)); o[:,1]+=x*np.sqrt(.5*(1+p))
    o=filt(o.T,brilhoq).T; e=np.sin(np.pi*np.clip(t/d,0,1))**.8; return (o*e[:,None]/len(ms)).astype(np.float32)
def piano(m,d=5.5,v=1):
    t=np.arange(int(d*SR))/SR; f=hz(m); o=sum(a*np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*t+h)*np.exp(-t*(.7+.55*h)) for h,a in ((1,1),(2,.55),(3,.32),(4,.18),(5,.10),(6,.06),(8,.03))); return o*np.minimum(1,t/.004)*v
def palheta(ns,v=1):   # lembra duduk: sopro grave, com portamento e vibrato
    d=sum(x[1] for x in ns)+.8; n=int(d*SR); t=np.arange(n)/SR; f=np.zeros(n); i=0
    for m,dd in ns: j=int(dd*SR); f[i:i+j]=m; i+=j
    f[i:]=ns[-1][0]; w=int(.09*SR); f=np.convolve(np.pad(f,(w,w),'edge'),np.ones(w)/w,'same')[w:-w]; vib=np.clip((t%1.6)/.9,0,1)*.22; fr=440*2**((f+vib*np.sin(2*np.pi*5.1*t)-69)/12)
    w=2*np.pi*np.cumsum(fr)/SR; x=np.sin(w)+.10*np.sin(2*w)+.42*np.sin(3*w)+.06*np.sin(4*w)+.20*np.sin(5*w)+.08*np.sin(7*w); x=filt(x,2300)+filt(r.normal(0,1,n),[700,2600],'band')*.10
    e=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.9); return x*e*v
def cello(m,d=.34): 
    n=int(d*SR); t=np.arange(n)/SR; return filt(serra(hz(m)*(1+r.uniform(-.002,.002)),n,12),760)*np.minimum(1,t/.012)*np.exp(-t*8.5)
def subida(d=3.2): 
    n=int(d*SR); t=np.arange(n)/SR; k=t/d; return (filt(r.normal(0,1,n),[250,1900],'band')*.5+serra(hz(50)*2**(k*.5),n,8)*.10)*k**2.6*np.minimum(1,(d-t)/.04)
# bordao continuo
tt=np.arange(N)/SR; bord=np.zeros((N,2),np.float32)
for m,g0 in ((26,.8),(38,1),(45,.45),(50,.28)):
    for c,dt in ((0,.998),(1,1.002)):
        w=2*np.pi*hz(m)*dt*tt; bord[:,c]+=g0*(np.sin(w)+.5*np.sin(2*w+1)+.28*np.sin(3*w+2)+.16*np.sin(4*w))*(.72+.28*np.sin(2*np.pi*tt*(.043+.011*c)+m))
K_=len(ORD); FORCA={k:J.get('forca',{}).get(k,(1,.75,.85,.95,1.08,.95)[n%6]) for n,k in enumerate(ORD)}; CLAROS=J.get('claros',[ORD[-2]] if K_>3 else [])
forca=np.interp(tt,[x for k,i in zip(ORD,INI) for x in (i-1,i+2)],[FORCA[k] for k in ORD for _ in (0,1)]); mus+=bord*.055
SOM=[[50,57,62],[50,58,63],[50,57,65],[48,55,63],[46,58,62],[50,55,63],[45,57,61],[50,57,62]]   # sombrio
LUZ=[[53,57,60],[48,55,64],[50,57,65],[46,58,65]]
t=0;k=0
while t<T_-5:
    q=ORD[max(0,sum(i<=t for i in INI[:-1])-1)]; A=LUZ if q in CLAROS else SOM; c=cordas(A[k%len(A)]+([A[k%len(A)][1]+12] if k%2 else []),min(11.5,T_-t),1250); i=int(max(0,t-1.5)*SR); c=c[:N-i]; mus[i:i+len(c)]+=c*.34; t+=8; k+=1
MOT=[[69,70,69,65],[74,73,70,69],[62,63,66,67],[69,67,66,63],[74,75,74,70],[65,63,62,57]]
t=1.0;k=0
while t<T_-9:
    for j,m in enumerate(MOT[k%6]): poe(mus,piano(m,5.5,r.uniform(.75,1)),t+(0,1.0,2.0,3.5)[j]+r.uniform(-.02,.03),.62,r.uniform(-.35,.35)); 
    poe(mus,piano(MOT[k%6][0]-24,6,.8),t,.55); t+=8 if k%3 else 12; k+=1
# palheta nos respiros: abertura, titulo e viradas
FR=([(69,.8),(70,.4),(69,.4),(66,.7),(67,1.5)],[(74,.9),(72,.4),(70,.5),(69,1.7)],[(67,.7),(66,.5),(63,.6),(62,1.8)])
PAL=[(INI[n]-1.4,FR[n%3]) for n in range(2,K_,2)]+[(max(.5,T_-8.2),[(62,.8),(63,.4),(66,.8),(69,1.0),(67,.5),(66,.6),(62,2.4)])]
if K_>1: PAL.append((max(.3,INI[1]-5.0),[(62,.9),(63,.5),(66,.9),(67,.35),(66,.35),(63,.5),(62,1.6)]))
for t,ns in PAL: poe(mus,palheta(ns),t,.62,-.12)
# pulso e ostinato de tensao
for b0,b1,ost in [(INI[n]+1,INI[n+1]-(6 if n==0 else 1),int(FORCA[k]>=.94)) for n,k in enumerate(ORD) if FORCA[k]>=.84]:
    t=b0
    while t<b1:
        for q,g in ((0,.60),(.42,.34),(2,.44)): poe(mus,tambor(50 if q!=.42 else 58,1.4),t+q,g)
        if ost:
            for j,m in enumerate((38,38,50,38,39,38,50,45)): poe(mus,cello(m),t+j*.5,.62*(1.25 if j%4==0 else .85),-.25 if j%2 else .25)
        t+=4
for i in INI[1:-1]: poe(fx,subida(),i-3.6,.10)
mus*=forca[:,None]
mar=filt(r.normal(0,1,N),700); mar=mar/abs(mar).max()
for c in J['cenas']:
    t,d,tp=c['ini'],c['fim']-c['ini'],c['tipo']
    tr=c.get('tr')
    if tr in('passa','passa_e'): poe(fx,sopro(.8,500,3800),t-.1,.085,-.4 if tr=='passa_e' else .4)
    if tr=='mergulho': poe(fx,sopro(1.0,220,1300),t-.15,.055)
    if tr=='tinta': poe(fx,sopro(1.5,160,900),t-.2,.05)
    if tr=='queima': poe(fx,fogo(),t-.1,.16); poe(fx,sopro(1.3,200,1500),t-.1,.05)
    if tp in('titulo','numero'): poe(fx,tambor(44,2.4),t+c.get('t',0)*.9,.5); poe(fx,brilho(),t+c.get('t',0),.035)
    if c.get('cap'): poe(fx,tambor(50,2.2),t+.2,.42)
    if c.get('marca_x') is not None: 
        for q in (0,.13): poe(fx,tambor(120,.4),t+c['marca_x']+q,.45)
    if tp=='trio':
        for it in c['itens']: poe(fx,sopro(.5),t+it['t']-.2,.05)
    if tp=='mapa':
        for p in c.get('pinos',[]):
            if p.get('x') is not None: [poe(fx,tambor(120,.4),t+p['x']+q,.45) for q in (0,.12)]
    if any(x in c.get('img','') for x in('1927.75','1927.105','ill-055','ill-339','illus-193')) or (tp=='mapa' and c.get('rotas')):
        n=int((d+1.2)*SR); i=max(0,int((t-.6)*SR)); x=mar[i:i+n]; n=len(x); tt=np.arange(n)/SR; e=np.minimum(1,tt/.9)*np.minimum(1,(n/SR-tt)/.9)*(.65+.35*np.sin(2*np.pi*tt/5.5)); fx[i:i+n]+=(x*e*.17)[:,None]
L=int(2.8*SR); ir=(r.normal(0,1,(L,2))*np.exp(-np.arange(L)/SR*2.3)[:,None]); ir=filt(ir.T,4200).T; ir/=np.sqrt((ir**2).sum(0))
for b,w in ((mus,.55),(fx,.3)):
    for c in (0,1): b[:,c]+=w*fftconvolve(b[:,c],ir[:,c])[:N]
voz=np.zeros(N,np.float32)
for b,t in V.items():
    s,x=wavfile.read(f'{sys.argv[2]}/{b}.wav'); assert s==SR; x=x.astype(np.float32)/32768; x=x if x.ndim==1 else x.mean(1); i=int(t*SR); voz[i:i+len(x)]+=x
voz=filt(voz,75,'high'); voz/=abs(voz).max()
env=np.convolve(np.abs(voz)[::48],np.ones(220)/220,'same'); DK=float(sys.argv[4]) if len(sys.argv)>4 else .64; g=1-DK*np.clip(env/.045,0,1); g=np.convolve(np.pad(g,(260,200),'edge')[60:],np.ones(401)/401,'valid')[:len(env)]; g=np.interp(np.arange(N),np.arange(len(g))*48,g)
mus=filt(mus.T,38,'high').T; meio=filt(mus.T,[1000,3600],'band',1).T; mus=mus-.34*meio   # abre espaco para a voz
mus/=np.sqrt((mus**2).mean()); VM=float(sys.argv[5]) if len(sys.argv)>5 else .083
M=mus*VM*g[:,None]; X=fx*(.35+.65*g[:,None])*.8; mix=voz[:,None]*.72+M+X
tt=np.arange(N)/SR; fd=(np.minimum(1,tt/.4)*np.minimum(1,(T_-tt)/2.5))[:,None]; mix*=fd; ativ=env[np.minimum(np.arange(N)//48,len(env)-1)]>.03; db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for f0,nm in ((38,'tudo'),(250,'acima de 250 Hz')): 
    a,b=filt(voz*.72,f0,'high'),filt(M.mean(1),f0,'high'); print(nm,'| voz %.1f'%db(a[ativ]),'| musica sob a voz %.1f'%db(b[ativ]),'| musica nas pausas %.1f'%db(b[~ativ]))
wavfile.write('/tmp/so_musica.wav',SR,(np.tanh(M*2)*32000).astype(np.int16)); wavfile.write('/tmp/m.wav',SR,(np.tanh(mix*.9)*32000).astype(np.int16))
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/m.wav','-af','loudnorm=I=-14.5:TP=-2:LRA=9,aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=disabled','-ar','48000',sys.argv[3]],check=True,stdin=subprocess.DEVNULL)
