#!/usr/bin/env python3
"""Compoe trilha original e ambiente (sem banco de musicas), mistura com a voz e normaliza para o YouTube.
Uso: python3 historia_trilha.py roteiro.json pasta_voz saida.wav"""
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
# harmonia em re menor com cor frigia; um acorde a cada 8 s
C=[[38,50,57,62],[38,50,58,62],[36,48,55,64],[38,50,57,65],[34,46,53,62],[36,48,55,60],[33,45,52,61],[38,50,57,62]]
esc=[62,63,66,67,69,70,72,74]; t=0;k=0
while t<J['total']-4:
    a=C[k%8]; p=pad(a,min(11,J['total']-t)); i=int(t*SR); q=p[:N-i]; mus[i:i+len(q)]+=q*.05
    for j in range(8):
        if r.random()<(.62 if j%2==0 else .34): poe(mus,corda(int(r.choice(esc)) if r.random()<.55 else a[1+j%3]+12,3.4,r.uniform(.2,.8)),t+j+r.uniform(-.02,.03),r.uniform(.10,.19),r.uniform(-.5,.5))
    if k%2==0: poe(mus,corda(a[0]+12,4,.2),t,.24)
    t+=8;k+=1
V=J['voz']
for b0,b1,ds in ((x['de'],x['ate'],x.get('batidas',(0,2,3))) for x in J.get('tambores',[])):
    t=b0
    while t<b1:
        for q in ds: poe(mus,tambor(62 if q==0 else 84),t+q,.30 if q==0 else .15,.1 if q else 0)
        t+=4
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
    if c.get('som')=='mar' or (tp=='mapa' and c.get('rotas')):
        n=int((d+1.2)*SR); i=max(0,int((t-.6)*SR)); x=mar[i:i+n]; n=len(x); tt=np.arange(n)/SR; e=np.minimum(1,tt/.9)*np.minimum(1,(n/SR-tt)/.9)*(.65+.35*np.sin(2*np.pi*tt/5.5)); fx[i:i+n]+=(x*e*.17)[:,None]
L=int(2.8*SR); ir=(r.normal(0,1,(L,2))*np.exp(-np.arange(L)/SR*2.3)[:,None]); ir=filt(ir.T,4200).T; ir/=np.sqrt((ir**2).sum(0))
for b,w in ((mus,.55),(fx,.3)):
    for c in (0,1): b[:,c]+=w*fftconvolve(b[:,c],ir[:,c])[:N]
voz=np.zeros(N,np.float32)
for b,t in V.items():
    s,x=wavfile.read(f'{sys.argv[2]}/{b}.wav'); assert s==SR; x=x.astype(np.float32)/32768; x=x if x.ndim==1 else x.mean(1); i=int(t*SR); voz[i:i+len(x)]+=x
voz=filt(voz,75,'high'); voz/=abs(voz).max()
env=np.convolve(np.abs(voz)[::48],np.ones(180)/180,'same'); g=1-.62*np.clip(env/.045,0,1); g=np.convolve(np.pad(g,(200,200),'edge'),np.ones(401)/401,'valid'); g=np.interp(np.arange(N),np.arange(len(g))*48,g)
mus/=np.sqrt((mus**2).mean())*1; mix=voz[:,None]*.72+mus*.046*g[:,None]*1.35+fx*(.35+.65*g[:,None])*.8
tt=np.arange(N)/SR; mix*=(np.minimum(1,tt/.4)*np.minimum(1,(J['total']-tt)/2.5))[:,None]
print('voz rms',np.sqrt((voz[abs(voz)>.01]**2).mean())*.72,'musica sob voz',.046*1.35*.38)
wavfile.write('/tmp/m.wav',SR,(np.tanh(mix*.9)*32000).astype(np.int16))
subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/m.wav','-af','loudnorm=I=-14.5:TP=-2:LRA=9,aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=disabled','-ar','48000',sys.argv[3]],check=True)
