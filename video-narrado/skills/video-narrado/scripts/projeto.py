"""O video como projeto do Kdenlive, em pecas soltas. Quem chama e o roteiro:

    VIDEO_VOZES=PASTA python3 -B roteiros/NOME.py [pt] --projeto PASTA NOME-DO-PROJETO [--so-xml]

Na PASTA ja devem estar o jogo e as musicas que o roteiro usa. O programa escreve nela, sem tocar no resto:
    NOME.kdenlive   fundo/NOME/ (um video por parte, sem o jogo nem as traducoes)   vozes/NOME/ (uma por frase)   sons/NOME/   fonte/ (a letra dos textos)
--so-xml refaz so o projeto, sem desenhar os fundos outra vez; --desde N desenha so da parte N em diante.
Faixas, de cima para baixo: Canal, Contexto, Texto, Destaques, Jogo, Fundo; Voz, Musica, Sons.
"""
import functools, os, re, shutil, subprocess, sys, unicodedata
from xml.sax.saxutils import escape
import molde as M
fonte=M.tema if hasattr(M.tema,'NOME') else __import__('fonte')   # a letra dos textos no Kdenlive: do tema, ou de fonte.py
from molde import FPS, FFMPEG, QColor, QPainter, paper, pinta, txt, wrap, falas, musicas, efeitos, baixos, teclado, grava
from kdenlive import Project, rect
SOBRA=45   # quadros a mais em cada fundo, para poder esticar
def nome(t): return re.sub(r'[^A-Za-z0-9]+','-',unicodedata.normalize('NFD',t).encode('ascii','ignore').decode()).strip('-')[:40] or 'x'
def titulo(x,y,t,s,cor,passo=0,w=868):
    """Um texto na letra do menu, com a sombra. passo: quadros entre uma letra e outra, no efeito de digitar do Kdenlive."""
    return lambda z: (f'<item type="QGraphicsTextItem" z-index="{z}"><position x="{x}" y="{y-fonte.sobe(s)}"><transform>1,0,0,0,1,0,0,0,1</transform></position><content alignment="1" box-height="{fonte.px(s)}" box-width="{w}" font="{fonte.NOME}" '
      f'font-color="{",".join(map(str,cor))},255" font-italic="0" font-outline="0" font-outline-color="0,0,0,255" font-pixel-size="{fonte.px(s)}" font-underline="0" font-weight="{fonte.PESO}" letter-spacing="0" shadow="1;#ff000000;0;{s};{s}" tab-width="80" typewriter="{int(passo>0)};{passo or 2};1;0;0">{escape(t)}</content></item>')
def ffmpeg(*a): subprocess.run([*FFMPEG,'-v','error','-y',*a],check=True)
@functools.lru_cache(None)
def quadros(f):
    h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',subprocess.run([*FFMPEG,'-hide_banner','-i',f],capture_output=True,text=True).stderr).groups(); return int((int(h)*3600+int(m)*60+float(s))*FPS+.01)
def fundos(m,pasta,N,de=0):
    """Um video por parte. As partes sao cortadas em pedacos iguais, um processo por pedaco."""
    T=[]
    for q in m.P[de:]:
        a=round(q['at']*FPS); b=round((q['at']+q['dur'])*FPS)+SOBRA; k=max(1,-(-(b-a)//420)); T+=[(q['i'],j,k,a+(b-a)*j//k,a+(b-a)*(j+1)//k) for j in range(k)]
    T.sort(key=lambda t:t[3]-t[4]); vivos=set()
    for i in {j for q in m.P[de:] for j in (q['i'],max(0,q['i']-1))}:
        for c,_ in m.usa(m.P[i]): m.photo(c,1)
    def espera():
        p,e=os.wait(); vivos.discard(p)
        if e: sys.exit('Um dos fundos falhou')
    for i,j,k,a,b in T:
        if len(vivos)>=N: espera()
        p=os.fork()
        if not p:
            try: r=grava(m,'%s/f%d-%d.mp4'%(M.TMP,i,j),a,b,m.P[i])
            except BaseException as e: print(repr(e),file=sys.stderr); r=1
            os._exit(1 if r else 0)
        vivos.add(p)
    while vivos: espera()
    for q in m.P[de:]:
        i=q['i']; k=max(t[2] for t in T if t[0]==i); open(M.TMP+'/l%d.txt'%i,'w').write(''.join("file 'f%d-%d.mp4'\n"%(i,j) for j in range(k))); ffmpeg('-f','concat','-i',M.TMP+'/l%d.txt'%i,'-c','copy','%s/%s.mp4'%(pasta,q['peca']))
def escreve(m,casa,proj,so_xml=False,de=0):
    m.camadas=1; L=os.path.realpath(casa)+'/'; F,V,O=('%s/%s/'%(d,proj) for d in ('fundo','vozes','sons'))
    for d in (F,V,O,'fonte/'): os.makedirs(L+d,exist_ok=True)
    fr=lambda t: round(t*FPS)
    for q in m.P: q['peca']='%02d-%s'%(q['i'],nome(q.get('voz') or q.get('nome') or q['kind']))
    if not so_xml: fundos(m,L+F,max(1,min(8,(os.cpu_count() or 2)-1)),de)
    fonte.guarda(L+'fonte/'); c=txt(m.canal,3,M.AZUL); im=paper(c.width(),c.height()); p=QPainter(im); p.drawImage(0,0,c); p.end(); im.save(L+F+'canal.png')
    P=Project(L,sound=['Sons','Música','Voz'],image=['Fundo','Jogo','Destaques','Texto','Contexto','Canal'],fps=FPS); fim=fr(m.end)
    def som_(pasta,f,bin):
        g=os.path.relpath(f,L)
        if g.startswith('..'): g=pasta+os.path.basename(f); os.path.exists(L+g) or shutil.copy2(f,L+g)   # o projeto so usa o que esta na pasta dele
        return P.media(g,bin,kind='audio',length=quadros(L+g))
    P.put('Canal',0,fim,P.media(F+'canal.png','Fundos','Canal'),box=(1863-c.width(),1006+c.offset().y(),c.width(),c.height()))
    for q in m.P:
        a,b=fr(q['at']),fr(q['at']+q['dur']); v=m.prev(q); P.put('Fundo',a,b-a,P.media(F+q['peca']+'.mp4','Fundos',kind='video',length=b-a+SOBRA)); P.guide(a,q.get('guia') or (q.get('said') or q.get('title') or (q.get('passos') or [{}])[0].get('titulo') or q['kind']).replace('\n',' ').capitalize()[:60])
        for x,(t0,t1,nm,I) in enumerate(m.textos(q)):   # uma peca por passo, com o titulo e o texto dentro
            i=a+fr(t0); f=min(b,a+fr(t1)); it=[]
            for X,Y,W,z,c,r in I:
                if r and len(I)==1 or len(W)<2 and not r: it.append(titulo(X,Y,'\n'.join(W),z,c,max(1,round(FPS/r)) if r else 0,1776))
                else: it+=[titulo(X,Y+k*M.PASSA[z],l,z,c,0,1776) for k,l in enumerate(W)]
            P.put('Texto' if q['kind']!='citacao' or not x else 'Contexto',i,f-i,P.title('%02d.%d %s'%(q['i'],x,nm.replace('\n',' ')[:30]),it,'Textos'),fade_in=0 if I[0][5] else 8)
        if q['kind']=='clipe':
            B=m.grande(q); g=os.path.relpath(os.path.join(m.clipes,q['clip']+'.mp4'),L); L_=q['passos']
            for k,f in enumerate(L_):
                i=a+fr(f['t']); j=a+fr(L_[k+1]['t']) if k+1<len(L_) else b; n0=m.desde.get(q['clip'],0)+m.andou(q,f['t'])
                if f.get('parado'): o=F+q['peca']+'-%d.png'%k; ffmpeg('-i',L+g,'-vf',r'select=eq(n\,%d)'%n0,'-frames:v','1',L+o); P.put('Jogo',i,j-i,P.media(o,'Fundos'),box=B)
                else: P.put('Jogo',i,j-i,P.media(g,'Jogo',kind='video',length=quadros(L+g)),n0,box=B)
                if f.get('marca'): c,d,e,h=f['marca']; P.put('Destaques',i,j-i,P.title('marca %02d.%d'%(q['i'],k),[rect(B[0]+c*B[2],B[1]+d*B[3],(e-c)*B[2],(h-d)*B[3],None,M.AM,4)],'Destaques'),fade_in=8)
        if q['kind']!='cena': continue
        pos=[(n-a,m.treme(q,n)) for n in range(a,b) if n==a or n%3==0] if q.get('treme') else None; anda=lambda x,y,w,h,s=0: [(n-s,(x+d[0],y+d[1],w,h)) for n,d in pos if n>=s] if pos else (x,y,w,h)
        if not q['clip']: g=None
        else: g=os.path.relpath(os.path.join(m.clipes,q['clip']+'.mp4'),L)
        ini=m.desde.get(q['clip'],0)+q.get('ini',0); abre=0 if v and v['kind']=='cena' else 12; nm='%02d %s'%(q['i'],q['said'].capitalize()[:30])
        if not g: pass
        elif q.get('parado'):
            ffmpeg('-i',L+g,'-vf',r'select=eq(n\,%d)'%(ini+6),'-frames:v','1',L+F+q['peca']+'.png'); P.put('Jogo',a,b-a,P.media(F+q['peca']+'.png','Fundos'),box=anda(m.JX,540,m.JW,448))
        else: P.put('Jogo',a,b-a,P.media(g,'Jogo',kind='video',length=quadros(L+g)),ini,box=anda(m.JX,540,m.JW,448),fade_in=abre)
        for d in q.get('destaque',()): P.put('Destaques',a,b-a,P.media(d['f'],'Destaques',kind='video',length=quadros(L+d['f'])),d.get('de',0),box=(m.JX,540,m.JW,448),fade_in=abre)
        t=a+fr(q['fala']); z=q.get('s',5); passo=0 if q.get('ritmo',34)>100 else max(1,round(FPS/q.get('ritmo',34))); cor=M.AZUL if q['san']>30 else M.MORNO; w=t+fr(q.get('depois',1.1)); W=wrap(q['why'],m.JX-368,3)
        P.put('Texto',t,b-t,P.title(nm,[titulo(344,600,'\n'.join(wrap(q['said'],m.JX-368,z)),z,(255,255,255),passo)],'Textos'),box=anda(0,0,1920,1080,t-a) if pos else None)
        if w<b: P.put('Contexto',w,b-w,P.title(nm+' (contexto)',[titulo(344,978-len(W)*38+i*38,l,3,cor) for i,l in enumerate(W)],'Textos'),box=anda(0,0,1920,1080,w-a) if pos else None)
    for f,a,d,k,db in musicas(m):
        n=fr(d); B=baixos(m,a,d); pt=[(0,0)]+[x for i,(s,e) in enumerate(B) for x in ((fr(s)-15,0),(fr(s),1),(fr(e),1),(fr(e)+24,0))]+[(n-1,0)]; pt=[(max(0,min(n-1,i)),x) for i,x in pt]; u={}
        for i,x in pt: u[i]=max(x,u.get(i,0))
        P.put('Música',fr(a),n,som_('musica/',f,'Músicas'),level=[(i,db+M.BAIXA*x) for i,x in sorted(u.items())],fade_out=max(1,fr(k)))
    for f,t,c,db in efeitos(m): r=som_('musica/',f,'Sons'); P.put('Sons',fr(t),r['length']-fr(c),r,fr(c),level=db)
    if any(q.get('teclado') for q in m.P):
        teclado(m,M.TMP+'/teclas.wav'); ffmpeg('-i',M.TMP+'/teclas.wav','-ac','2',L+O+'teclas.flac'); r=som_(O,L+O+'teclas.flac','Sons'); P.put('Sons',0,r['length'],r,level=next(q['teclado'] for q in m.P if q.get('teclado')))
    J=falas(m); U=list(dict.fromkeys(f for _,_,f in J))
    if U: ffmpeg(*[x for f in U for x in ('-i',f)],*[x for i,f in enumerate(U) for x in ('-map','%d:a'%i,'-af','aresample=48000,volume=6dB,alimiter=limit=.84:level=false','-ac','2',L+V+os.path.basename(f)[:-4]+'.flac')])
    for t,_,f in J: r=som_(V,L+V+os.path.basename(f)[:-4]+'.flac','Vozes'); P.put('Voz',fr(t),r['length'],r)
    n=P.write(proj); print('%s%s.kdenlive: %.1f s, %d pecas'%(L,proj,n/FPS,sum(map(len,P.tracks.values()))))
