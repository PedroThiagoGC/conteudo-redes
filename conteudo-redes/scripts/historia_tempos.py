#!/usr/bin/env python3
"""Mede o tempo de cada palavra da narracao (roda no proprio computador, gratis).
Uso: python3 historia_tempos.py pasta_voz   -> le 1.wav, 2.wav... (48 kHz mono) e grava tempos.json"""
import sys,os,glob,json,subprocess,numpy as np
from faster_whisper import WhisperModel
P=sys.argv[1]; M=WhisperModel('small',compute_type='int8'); T={}
for f in sorted(glob.glob(P+'/[0-9]*.wav'),key=lambda x:int(os.path.basename(x)[:-4])):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    s,_=M.transcribe(a,language='pt',word_timestamps=True); w=[[round(float(x.start),2),round(float(x.end),2),x.word.strip()] for g in s for x in g.words]
    T[os.path.basename(f)[:-4]]=dict(d=round(len(a)/16000,2),w=w); print(f,T[os.path.basename(f)[:-4]]['d'],'s',len(w),'palavras')
json.dump(T,open(P+'/tempos.json','w'),ensure_ascii=False)
