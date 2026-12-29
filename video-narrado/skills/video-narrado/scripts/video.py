#!/usr/bin/env python3
"""Um video do comeco ao fim, uma etapa por comando:

    python3 -B video.py novo    NOME [TEMA]                 cria roteiros/NOME.py e NOME_falas.py a partir do modelo
    python3 -B video.py vozes   NOME [pt] PASTA             grava no Deck so as falas novas ou mudadas, em PASTA/ID.wav
    python3 -B video.py fotos   NOME [pt] FOLHA.png         uma foto de cada parte, para olhar antes de montar
    python3 -B video.py projeto NOME [pt] PASTA PROJETO     o projeto do Kdenlive, em pecas soltas (--so-xml: sem redesenhar os fundos)
    python3 -B video.py confere PROJETO.kdenlive PASTA      o "check" da skill, uma foto de cada parte e o que falta
    python3 -B video.py filme   PROJETO.kdenlive SAIDA.mp4  o MP4, feito do proprio projeto, e o volume dele

A ordem e essa, e as durações saem das vozes: gravar antes de montar. O guia e o SKILL.md.
VIDEO_MELT e VIDEO_FFMPEG dizem quais programas usar; sem eles, os do Kdenlive (flatpak).
"""
import json, os, re, shlex, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
AQUI=os.path.dirname(os.path.abspath(__file__)); RO=AQUI+'/roteiros/'; FLAT='flatpak run --filesystem=/tmp --filesystem=home '
FFMPEG=shlex.split(os.environ.get('VIDEO_FFMPEG','') or shutil.which('ffmpeg') or FLAT+'--command=ffmpeg org.kde.kdenlive')
MELT=shlex.split(os.environ.get('VIDEO_MELT','') or shutil.which('melt') or FLAT+'--env=QT_QPA_PLATFORM=offscreen --command=melt org.kde.kdenlive')
DECK=os.environ.get('DECK_HOST','deck'); SSH=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=10',DECK]
def corre(*a,**k): return subprocess.run(a,check=True,**k)
def novo(nome,tema=''):
    if tema and not any(os.path.exists(d+tema+'.py') for d in (AQUI+'/',AQUI+'/temas/',os.path.join(os.environ.get('VIDEO_TEMAS','.'),''))): sys.exit('Nao ha o tema '+tema+'; os que ha: '+', '.join(sorted(f[:-3] for f in os.listdir(AQUI+'/temas') if f.endswith('.py'))))
    if not re.fullmatch('[a-z][a-z0-9_]*',nome): sys.exit('O nome so pode ter letras minusculas, numeros e _')
    for f in ('.py','_falas.py'):
        if os.path.exists(RO+nome+f): sys.exit('Ja existe '+RO+nome+f)
        open(RO+nome+f,'w').write(re.sub(r"(?<='VIDEO_TEMA',)'\w+'",lambda m:repr(tema) if tema else m[0],open(RO+'modelo'+f).read().replace('modelo',nome))); print(RO+nome+f)
def vozes(nome,*a):
    lingua=['pt'] if a[0]=='pt' else []; pasta=os.path.abspath(a[-1]); os.makedirs(pasta,exist_ok=True); g=pasta+'/feitas.json'; feitas=json.load(open(g)) if os.path.exists(g) else {}
    with tempfile.TemporaryDirectory() as t:
        corre(sys.executable,'-B',RO+nome+'_falas.py',t); F=json.load(open(t+'/falas-%s.json'%('pt' if lingua else 'en')))
        F=[f for f in F if json.loads(json.dumps(feitas.get(f['id'])))!=f or not os.path.exists('%s/%s.wav'%(pasta,f['id']))]; print(len(F),'falas para gravar')
        if not F: return
        if (o:=subprocess.run([*SSH,"pgrep -af '[g]odot|[S]teamLaunch AppId' || true"],capture_output=True,text=True,check=True).stdout): sys.exit('O Deck esta ocupado, nada foi mandado:\n'+o[:300])
        N=min(3,len(F)); r='voz-'+str(int(time.time()))
        for i in range(N): json.dump(F[i::N],open('%s/%d.json'%(t,i),'w'),ensure_ascii=False)
        corre(*SSH,'mkdir -p ~/video-test/'+r); corre('scp','-q','-o','BatchMode=yes',AQUI+'/vozes.py',*['%s/%d.json'%(t,i) for i in range(N)],'%s:video-test/%s/'%(DECK,r))
        corre(*SSH,'cd ~/video-test/%s; e=0; P=; for i in %s; do podman run --rm --cpus=2.3 -v ~/video-test:/v:z localhost/video-voz2 python /v/%s/vozes.py /v/%s/$i.json /v/%s/s$i >/dev/null 2>$i.log & P="$P $!"; done; for p in $P; do wait $p || e=1; done; [ $e = 0 ] || { tail -n 4 *.log; exit 1; }'%(r,' '.join(map(str,range(N))),r,r,r))
        for i in range(N): corre('scp','-q','-o','BatchMode=yes','%s:video-test/%s/s%d/*.wav'%(DECK,r,i),pasta+'/')
    feitas.update({f['id']:f for f in F}); json.dump(feitas,open(g,'w'),ensure_ascii=False,indent=1); print('em',pasta,'- ouvir antes de usar')
def roteiro(nome,a): L=['pt'] if a[0]=='pt' else []; return [sys.executable,'-B',RO+nome+'.py',*L],a[len(L):]
def fotos(nome,*a): r,a=roteiro(nome,a); corre(*r,'--foto',os.path.abspath(a[0]),'todas')
def projeto(nome,*a): r,a=roteiro(nome,a); corre(*r,'--projeto',*a)
def guias(p):
    s=open(p,encoding='utf-8').read(); fim=int(re.search(r'<tractor id="project" in="0" out="(\d+)"',s)[1])+1
    return [(g['pos'],g['comment']) for g in json.loads(re.search(r'sequenceproperties[.:]guides">(.*?)</property>',s,re.S)[1].replace('&quot;','"').replace('&lt;','<').replace('&gt;','>').replace('&amp;','&'))],fim
def quadro(p,n,out): subprocess.run([*MELT,os.path.basename(p),'in=%d'%n,'out=%d'%n,'-consumer','avformat:'+out,'vcodec=png','an=1','real_time=-1','frames=1'],cwd=os.path.dirname(p),capture_output=True); return n if os.path.exists(out) else None
def confere(p,pasta):
    p=os.path.abspath(p); pasta=os.path.abspath(pasta); os.makedirs(pasta,exist_ok=True); s=open(p,encoding='utf-8').read(); falta=[]
    for f in sorted(set(re.findall(r'<property name="resource">([^<]+)</property>',s))-{'black'}):
        f=f.replace('&amp;','&')
        if os.path.isabs(f): falta.append('caminho absoluto: '+f)
        elif not os.path.exists(os.path.join(os.path.dirname(p),f)): falta.append('falta o arquivo: '+f)
    G,fim=guias(p); Q=[(a+int(((G[i+1][0] if i+1<len(G) else fim)-a)*.72),t) for i,(a,t) in enumerate(G)]
    with ThreadPoolExecutor(4) as e: R=list(e.map(lambda q:quadro(p,q[0],'%s/%05d.png'%(pasta,q[0])),Q))
    falta+=['sem foto: quadro %d'%n for (n,_),r in zip(Q,R) if r is None]
    print('\n'.join(falta) or 'nada falta'); print('%d partes, %.1f s; fotos em %s'%(len(G),fim/60,pasta)); return 1 if falta else 0
def filme(p,out):
    p=os.path.abspath(p); out=os.path.abspath(out); _,fim=guias(p); N=max(2,min(8,(os.cpu_count() or 2)*2//3))
    with tempfile.TemporaryDirectory(prefix='filme-') as t:
        K=[(fim*i//N,fim*(i+1)//N-1,'%s/%d.mp4'%(t,i),['vcodec=libx264','crf=17','preset=veryfast','threads=2','an=1','audio_off=1']) for i in range(N)]+[(0,fim-1,t+'/som.wav',['vn=1','video_off=1','acodec=pcm_s16le','ar=48000','ac=2'])]
        def faz(k):
            for _ in range(2):   # as vezes o melt trava ao fechar
                subprocess.run([*MELT,os.path.basename(p),'in=%d'%k[0],'out=%d'%k[1],'-consumer','avformat:'+k[2],*k[3],'real_time=-1'],cwd=os.path.dirname(p),capture_output=True)
                if os.path.exists(k[2]): return
            sys.exit('O melt nao fez '+k[2])
        with ThreadPoolExecutor(N+1) as e: list(e.map(faz,K))
        open(t+'/l.txt','w').write(''.join("file '%d.mp4'\n"%i for i in range(N)))
        corre(*FFMPEG,'-v','error','-y','-f','concat','-i',t+'/l.txt','-i',t+'/som.wav','-c:v','copy','-af','alimiter=limit=.84:level=false','-c:a','aac','-b:a','256k','-movflags','+faststart',out)
    r=subprocess.run([*FFMPEG,'-hide_banner','-nostats','-i',out,'-af','ebur128=framelog=quiet:peak=true','-f','null','-'],capture_output=True,text=True).stderr
    print(out,re.search(r'Duration: ([\d:.]+)',r)[1],re.findall(r'I:\s+(-[\d.]+ LUFS)',r)[-1],'pico',re.findall(r'Peak:\s+(-?[\d.]+ dBFS)',r)[-1],'(projeto: %.2f s)'%(fim/60))
if __name__=='__main__':
    E=dict(novo=novo,vozes=vozes,fotos=fotos,projeto=projeto,confere=confere,filme=filme); v=sys.argv[1:]
    if not v or v[0] not in E or len(v)<(2 if v[0]=='novo' else 3): sys.exit(__doc__)
    sys.exit(E[v[0]](*v[1:]))
