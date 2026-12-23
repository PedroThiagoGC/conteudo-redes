"""Nota de sotaque da narracao: portugues do Brasil x de Portugal. Uso: historia_sotaque.py 1.wav 2.wav (16 kHz mono)
Precisa de: pip install torch transformers. Abaixo de 35 = Portugal. Mede marcas de sotaque: 's' chiado em fim de silaba (Portugal) x 's' (Brasil); 'ti/di' chiado (Brasil)."""
import sys,json,numpy as np,torch,wave
from transformers import Wav2Vec2ForCTC,Wav2Vec2FeatureExtractor
from huggingface_hub import hf_hub_download
R='facebook/wav2vec2-lv-60-espeak-cv-ft'; V=json.load(open(hf_hub_download(R,'vocab.json'))); inv={v:k for k,v in V.items()}
F=Wav2Vec2FeatureExtractor.from_pretrained(R); M=Wav2Vec2ForCTC.from_pretrained(R).eval(); torch.set_num_threads(2)
def fones(f):
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; out=[]
    for o in range(0,len(a),16000*12):
        x=a[o:o+16000*12]
        if len(x)<4000: continue
        with torch.no_grad(): l=M(F(x,sampling_rate=16000,return_tensors='pt').input_values).logits[0].argmax(-1).numpy()
        p=None
        for i,k in enumerate(l):
            if k!=p and inv[k] not in('<pad>','<s>','</s>','<unk>','|'): out.append((round(o/16000+i*.02,2),inv[k]))
            p=k
    return out
VOW=set('a e i o u ɐ ɛ ɔ ɪ ʊ ɨ ə ɯ y æ ʌ ɑ'.split())
def vog(p): return p[0] in VOW
def nota(f,a=0,b=1e9):
    P=[p for t,p in fones(f) if a<=t<=b]; n=len(P); ch=sl=0; run=0; eng=0
    for i,p in enumerate(P):
        nx=P[i+1] if i+1<n else '#'
        if not vog(nx) and i and vog(P[i-1]) or (i and P[i-1]=='ŋ' and not vog(nx)):
            ch+=p in('ʃ','ʒ'); sl+=p in('s','z')
        if vog(p): run=0
        else:
            run+=p not in('ŋ',); eng+=run==3
    tj=sum(p in('tʃ','dʒ') for p in P); td=sum(p in('t','d') and i+1<n and P[i+1] in('i','ɨ','ɪ') for i,p in enumerate(P))
    return dict(chiado=f'{ch}/{ch+sl}',tchi=f'{tj}/{tj+td}',engolida=round(100*eng/max(1,n),1),br=round(100*(1-ch/max(1,ch+sl))*.5+100*tj/max(1,tj+td)*.25+25*max(0,1-eng/max(1,n)/.04)))
if __name__=='__main__':
    for f in sys.argv[1:]: print(f,nota(f))
