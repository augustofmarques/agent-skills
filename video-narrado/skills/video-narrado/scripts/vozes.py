"""As vozes dos videos: o Kokoro fala, e cada trecho e dirigido depois (tom, variacao, fim da frase, silaba esticada, pausa, forca).

Roda no Deck, num conteiner com kokoro-onnx, soundfile e praat-parselmouth (python:3.13-slim; o Python 3.15 do Deck nao aceita o Kokoro):

    podman run --rm --cpus=7 -v ~/video-test:/v:Z video-voz python /v/vozes.py FALAS.json PASTA [plana]

FALAS.json: [{"id", "voz", "lingua", "trechos": [["texto", {ajustes}], ...]}]. Sai PASTA/ID.wav, e a duracao de cada uma em PASTA/tempos.json.
Ajustes de um trecho:  vel (1 = normal)   tom (semitons, a voz toda)   var (1 = normal; 1.6 sobe e desce mais)   fim (semitons no fim: + pergunta, - ponto)
                       estica (quanto dura o fim do trecho)   forca (dB)   pausa (segundos depois)
Com `plana`, os ajustes ficam de fora, menos a pausa: serve para comparar. O modelo (kokoro-v1.0.onnx e voices-v1.0.bin, de
github.com/thewh1teagle/kokoro-onnx, model-files-v1.0) fica em /v/kokoro.
"""
import json, os, sys
import numpy as np, soundfile as sf, parselmouth
from parselmouth.praat import call
from kokoro_onnx import Kokoro
RUIDO=.004
def apara(a,sr):
    q=np.flatnonzero(abs(a)>RUIDO); return a[max(0,q[0]-int(.02*sr)):q[-1]+int(.06*sr)] if len(q) else a
def dirige(a,sr,o):
    tom,var,fim,est=o.get('tom',0),o.get('var',1),o.get('fim',0),o.get('estica',1)
    if (tom,var,fim,est)!=(0,1,0,1):
        s=parselmouth.Sound(a.astype(float),sr); m=call(s,'To Manipulation',.01,65,420); T=call(m,'Extract pitch tier'); n=call(T,'Get number of points')
        P=[(call(T,'Get time from index',i),call(T,'Get value at index',i)) for i in range(1,n+1)]
        if P:
            med=float(np.median([f for _,f in P])); z=P[-1][0]; call(T,'Remove points between',0,s.duration)
            for t,f in P: call(T,'Add point',t,float(np.clip(med*(f/med)**var*2**((tom+fim*np.clip(1-(z-t)/.45,0,1))/12),60,480)))
            call([T,m],'Replace pitch tier')
            if est!=1:
                D=call('Create DurationTier','d',0,s.duration); b=max(0.01,z-.34)
                for t,v in ((0,1),(b-.005,1),(b,est),(z,est),(min(z+.005,s.duration),1)): call(D,'Add point',t,v)
                call([D,m],'Replace duration tier')
            a=call(m,'Get resynthesis (overlap-add)').values[0]
    return a*10**(o.get('forca',0)/20)
def main(falas,pasta,plana=False):
    k=Kokoro('/v/kokoro/kokoro-v1.0.onnx','/v/kokoro/voices-v1.0.bin'); os.makedirs(pasta,exist_ok=True); dura={}
    for f in json.load(open(falas)):
        out=[]; partes=[]; at=0
        for t,o in f['trechos']:
            if plana: o={'pausa':o.get('pausa',.25)}
            a,sr=k.create(t,voice=f['voz'],speed=o.get('vel',1),lang=f['lingua']); a=dirige(apara(a,sr),sr,o); partes.append(round(at,3)); p=np.zeros(int(sr*o.get('pausa',.25))); out+=[a,p]; at+=(len(a)+len(p))/sr
        a=np.concatenate(out[:-1]); a=a*min(1,.95/abs(a).max()); sf.write('%s/%s.wav'%(pasta,f['id']),a,sr); dura[f['id']]=dict(dura=round(len(a)/sr,3),trechos=partes); print(f['id'],dura[f['id']]['dura'],flush=True)
    json.dump(dura,open(pasta+'/tempos.json','w'),indent=1)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],'plana' in sys.argv[3:])
