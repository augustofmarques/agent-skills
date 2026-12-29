"""O molde dos videos: as partes, as vozes e a musica, sem dizer com que cara. A cara e um tema. O guia e o SKILL.md.

VIDEO_TEMA=NOME escolhe o tema (o roteiro costuma dizer): um arquivo NOME.py, aqui, em temas/ ou na pasta VIDEO_TEMAS. Ele da as letras, as cores e o fundo e, se
quiser, a classe Estilo, com os pedacos do Molde que ele desenha de outro jeito (moldura, hud, abas, caixa...). temas/neutro.py e o mais simples, e temas/pc2004.py muda tudo.

Um video e um roteiro: um arquivo com a lista das partes, como roteiros/modelo.py, que termina com  main(Molde(P, CLIPES)).

    python3 -B roteiros/NOME.py SAIDA.mp4 [DE ATE]          # o video, ou so de DE a ATE segundos
    python3 -B roteiros/NOME.py --foto FOLHA.png 0:2.5 3:1   # quadros soltos numa folha: parte:segundo

Cada parte e um dict com kind, san (0 a 100, a cor de tudo), date (o placar), dur (segundos) e bar (o rodape). Os tipos (kind):
    abertura    o titulo digitado como comentario: teclas (texto; numero com virgula = pausa; -6 = apaga 6 letras), teclado (o volume do som das teclas, em dB), numero, frase, linhas
    intro       fotos e um esquema animado: fotos (NOME: arquivo, ou (arquivo, corte)), chip e tela (onde ficam nas fotos), clip e passos, cada um com t, titulo, texto e arte (console, chip, montar ou maquinas)
    aula        um trecho de codigo parado e passos ao lado, cada um com t, titulo, texto, foco (codigo ou comentario) e lado (jogo ou bytes)
    cena        um comentario: src, line, said, why, clip, lang, tree
  sem codigo:
    clipe       o jogo grande e os passos ao lado: clip, ini e passos, cada um com t, titulo, texto, parado (congela enquanto explica) e marca (x0, y0, x1, y1, em fracoes da imagem)
    imagem      um mapa, desenho, foto ou pagina, com a camera que anda por ela: img, nome (de onde veio), pixel (1 = sem alisar) e passos, cada um com t, titulo, texto, ver e marca (em fracoes)
    compara     duas ou tres imagens ou clipes lado a lado: lados, cada um com nome e img ou clip e ini; e passos, com t, titulo, texto e marca (lado, x0, y0, x1, y1)
    citacao     o que alguem disse: said, quem, origem, why e, se houver, foto
    numeros     barras de uma medida so: title, rows (n(nome, valor, escrito, t)), nota
    contagem    a contagem de pontos do fim de cada fase: l1, l2, rows
    historico   datas que entram uma a uma: title, rows, nota
    creditos    texto digitado: text
CLIPES e a pasta dos clipes (NOME.mp4, 60 quadros por segundo); desde={NOME: quadro} diz onde cada um comeca, se nao for no inicio.
vozes=PASTA poe a fala de cada passo ou parte com voz=NOME (PASTA/NOME.wav) e abaixa a primeira musica.
tela=(largura, altura) e o tamanho dos clipes: (320, 224) no Mega Drive, (1280, 720) num jogo de PC.
canal e o nome que fica no canto de baixo, a direita.
musica=[dict(f=arquivo, de=parte, ate=parte)] poe as musicas; uma parte com ate=SEGUNDOS estica ate ali, para a troca cair no compasso.
medidor, tempo e linha sao as palavras do placar e do rodape, na lingua do video. VIDEO_FFMPEG diz qual ffmpeg usar.
"""
import array, atexit, datetime, importlib, math, os, random, shlex, shutil, subprocess, sys, tempfile, wave
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path[1:1]=[p for p in (os.environ.get('VIDEO_TEMAS',''),AQUI,AQUI+'/temas') if p]
AM=(255,225,0); FUNDO=(14,16,36); ESCURO=(8,9,22); CINZA=(110,120,170); CLARO=(130,140,185); SUAVE=(150,160,205); AZUL=(172,206,255); MORNO=(255,206,172); FRIO=(144,172,255); QUENTE=(255,172,144); MAIUSC=True   # um tema pode mudar qualquer uma
tema=importlib.import_module(os.environ.get('VIDEO_TEMA') or ('letras' if os.path.exists(AQUI+'/letras.py') else 'neutro')); globals().update({k:v for k,v in vars(tema).items() if k[:2]!='__'})
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPolygonF, QTransform
FPS=60
TMP=tempfile.mkdtemp(prefix='video-'); PAI=os.getpid(); atexit.register(lambda:os.getpid()==PAI and shutil.rmtree(TMP,True))
FFMPEG=shlex.split(os.environ.get('VIDEO_FFMPEG','') or shutil.which('ffmpeg') or 'flatpak run --filesystem=/tmp --filesystem=home --command=ffmpeg org.kde.kdenlive')
ROSA=THEME['num']; mai=lambda t:t.upper() if MAIUSC else t
clamp=lambda v:max(0.,min(1.,v))
def ease(t,a,d): k=clamp((t-a)/d); return 1-(1-k)**3
def paper(w,h): im=QImage(w,h,QImage.Format_ARGB32_Premultiplied); im.fill(0); return im
def pinta(p,x,y,im): p.drawImage(x,y+im.offset().y(),im)   # as letras tem uma folga em cima, para os acentos
@functools.lru_cache(None)
def txt(t,s,col=W_): im=paper(swidth(t,s)+s,13*s); im.setOffset(QPoint(0,-3*s)); p=QPainter(im); small(p,0,3*s,t,s,col); p.end(); return im
@functools.lru_cache(None)
def hudt(t,s=4): im=paper(hw(t,s)+12*s,21*s); im.setOffset(QPoint(0,-3*s)); p=QPainter(im); hud(p,0,3*s,t,s); p.end(); return im
@functools.lru_cache(None)
def bigt(t,s): im=paper(cwidth(t,s)+4*s,20*s); p=QPainter(im); big(p,0,0,t,s); p.end(); return im
SEQ=[(0,200),(1,6),(2,6),(3,200),(2,6),(1,6)]
@functools.lru_cache(None)
def heated(k,f): return heat((100,50,20,0)[k],f).scaled(1920,1344)
def back(k,n):
    n=(n+90)%424
    for f,d in SEQ:
        if n<d: return heated(k,f)
        n-=d
def dia(d):
    try: return datetime.date.fromisoformat(d[:10])
    except ValueError: return None
def horas(q):
    """A hora de cada tecla da abertura."""
    r=random.Random(4); t=1.05; K=[]
    for x in q['teclas']:
        if isinstance(x,float): t+=x
        elif isinstance(x,int):
            for _ in range(-x): K.append((t,'\b')); t+=.045
        else:
            for c in x: K.append((t,c)); t+=.12 if c=='\n' else .024+r.random()*.02+(.02 if c==' ' else 0)
    return K,t
def arquivado(f,nome):
    """Um arquivo de dentro de um .LZH, pela libarchive (a mesma do bsdtar, que nem todo sistema traz)."""
    import ctypes, ctypes.util
    l=ctypes.CDLL(ctypes.util.find_library('archive') or 'libarchive.so.13'); P=ctypes.c_void_p
    for n in ('archive_read_new','archive_entry_pathname'): getattr(l,n).restype=P if n.endswith('new') else ctypes.c_char_p
    l.archive_read_data.restype=ctypes.c_ssize_t; a=P(l.archive_read_new()); e=P(); l.archive_read_support_filter_all(a); l.archive_read_support_format_all(a)
    if l.archive_read_open_filename(a,f.encode(),ctypes.c_size_t(65536)): sys.exit('Nao abriu '+f)
    while l.archive_read_next_header(a,ctypes.byref(e))==0:
        if (l.archive_entry_pathname(e) or b'').decode('latin1')==nome:
            o=b''; b=ctypes.create_string_buffer(65536)
            while (n:=l.archive_read_data(a,b,ctypes.c_size_t(65536)))>0: o+=b.raw[:n]
            l.archive_read_free(a); return o
    sys.exit('%s nao tem %s'%(f,nome))
# ---- o que os roteiros usam
def fala(nome):
    """Quantos segundos dura uma voz ja gravada (0 se ainda nao ha), para o roteiro se ajustar a ela."""
    f=os.path.join(os.environ.get('VIDEO_VOZES',''),'%s.wav'%nome)
    if not os.path.exists(f): return 0
    w=wave.open(f); d=w.getnframes()/w.getframerate(); w.close(); return d
def h(d,x,t,ok=1): return dict(d=d,x=x,t=t,ok=ok)   # uma linha de um historico: data, texto, segundo em que entra
def n(x,v,w=None,t=0): return dict(x=x,v=v,w=str(v) if w is None else w,t=t)   # uma barra de numeros: nome, valor, como se escreve, segundo em que entra
def passos(*L,ini=.35,folga=.4):
    """Os passos de uma aula ou introducao, um depois do outro: (segundos, passo). Se a voz ja existe, vale a duracao dela."""
    t=0
    for i,(d,f) in enumerate(L): f['t']=round(t,2); t+=(fala(f.get('voz')) or d)+folga+(ini if i==0 else 0)
    return dict(passos=[f for _,f in L],dur=round(t,2))
def cena(voz,src,line,san,date,said,why,clip,first,bar,lang,tree,dur=0,desde={},**k):
    """Uma cena. first e o quadro do clipe em que ela comeca. Sem dur, ela dura o que a fala e a leitura pedem."""
    k.setdefault('fala',k.get('corre',.7)+.1); d=dur or round(max(k['fala']+(fala(voz) or len(said)/14)+.7,1.2+(len(said)+len(why))/18),1); f=src.split('>')[-1].split('/')[-1]
    return dict(kind='cena',src=src,file=f,line=line,san=san,date=date,said=mai(said),why=mai(why),clip=clip,ini=first-desde.get(clip,0),bar=bar,lang=lang,dur=d,tree=tree,voz=voz,**k)
class Base:
    def __init__(s,partes,clipes='',medidor='SANITY',desde={},tempo='TIME',linha='LINE',musica=(),vozes=None,canal='',sons=(),camadas=0,tela=(320,224)):
        s.P=partes; s.med=medidor; s.tempo=tempo; s.linha=linha; s.musica=musica; s.clipes=clipes; s.desde=desde; s.vozes=vozes; s.sons=sons; s.camadas=camadas; s.canal=canal.upper(); s.src={}; s.clip={}; s.pixel=tela[0]<=480; s.telinha=tela; s.JW=round(112*tela[0]/tela[1])*4; s.JX=1876-s.JW; at=0; files=[]
        for i,q in enumerate(partes):
            if q['kind']=='abertura': q['K'],q['fim']=horas(q); q['dur']=q['fim']+2.9
            if q.get('ate'): q['dur']=q['ate']-at
            f=q.get('aba') or q.get('file'); q['new']=bool(f) and f not in files[-3:] and i>0
            if f and f not in files[-3:]: files.append(f)
            q.update(at=at,i=i,tabs=files[-3:],on=f); at+=q['dur']
        s.end=at
    def part(s,t):
        for q in reversed(s.P):
            if t>=q['at']: return q,t-q['at']
        return s.P[0],0
    def prev(s,q): return s.P[q['i']-1] if q['i'] else None
    def rows(s,q):
        f=q['src']
        if f not in s.src:
            if '>' in f: a,b=f.split('>'); L=[(i+1,detab(l)) for i,l in enumerate(arquivado(A+a,b).decode('cp932','replace').replace('\x1a','').replace('\r','').split('\n'))]   # dentro de um .LZH
            else: L=lines(f,1,len(open(A+f,'rb').read().split(b'\n')))
            s.src[f]=[(a,l[32:]) for a,l in L] if f.endswith('.LST') else L
        return s.src[f]
    ext=property(lambda s:'png' if s.pixel else 'jpg')
    def usa(s,q): return [(x['clip'],x.get('ini',0)) for x in [q,*q.get('lados',())] if x.get('clip')]   # os clipes de uma parte, e o quadro em que cada um comeca
    def photo(s,name,n):
        """O quadro n (a partir de 1) de um clipe; o clipe e aberto na primeira vez. Depois do fim, fica o ultimo."""
        if not name: im=QImage(*s.telinha,QImage.Format_RGB32); im.fill(QColor(4,4,14)); return im   # uma cena sem clipe
        if name not in s.clip:
            d=os.path.join(TMP,name)
            if not os.path.isdir(d):
                os.makedirs(d); f=os.path.join(s.clipes,name+'.mp4')
                if not os.path.exists(f): sys.exit('Falta o clipe '+f)
                m=max([1]+[int(i+q['dur']*FPS*q.get('vel',1))+90 for q in s.P for c,i in s.usa(q) if c==name])
                subprocess.run([*FFMPEG,'-v','error','-ss',str(s.desde.get(name,0)/FPS),'-i',f,'-frames:v',str(m),'-vf','scale=%d:%d:flags=%s'%(*s.telinha,'neighbor' if s.pixel else 'lanczos'),*([] if s.pixel else ['-q:v','2']),d+'/%04d.'+s.ext],check=True)
            s.clip[name]=(d,len(os.listdir(d)))
        d,m=s.clip[name]; return QImage('%s/%04d.%s'%(d,max(1,min(m,n)),s.ext))
    # ---- o que toda parte tem: fundo, placar, abas e janela
    def back(s,p,q,t,n):
        a=level(q['san']); v=s.prev(q); b=level(v['san']) if v else a; n=0 if q.get('parado') else n
        p.drawImage(0,0,back(a,n)); k=clamp(t/.4)
        if a!=b and k<1: p.setOpacity(1-k); p.drawImage(0,0,back(b,n)); p.setOpacity(1)
    def data(s,q,t):
        v=s.prev(q); d=q['date']
        if q['kind']=='historico':
            r=[l for l in q['rows'] if l['t']<=t and l['d'][:1].isdigit()]; return r[-1]['d'][:10] if r else s.data(v,v['dur']) if v else d
        if q.get('volta') and v and t<q['volta']:   # o tempo corre ate a data desta parte
            a,b=dia(s.data(v,v['dur'])),dia(d)
            if a and b: k=clamp(t/q['volta']); return str(b+datetime.timedelta(int((a-b).days*(1-k)**2)))
        return d
    def hud(s,p,q,t):
        v=s.prev(q); a=v['san'] if v else q['san']; b=q['san']; k=ease(t,0,.9 if b>a else .4) if a!=b else 1; n=int(round(a+(b-a)*k)); x=88+max(hw(s.tempo,4),hw('TIME',4)); dx=0
        if q['kind']=='abertura': dx=int(-900*(1-ease(t,.35,.45))); n=int(round(q['san']*ease(t,.75,.8)))
        n=str(n); pinta(p,56+dx,12,hudt(s.med)); pinta(p,x+(10-len(n))*32+dx,12,hudt(n)); pinta(p,56+dx,76,hudt(s.tempo)); pinta(p,x+dx,76,hudt(s.data(q,t)))
    def tabs(s,p,q,t):
        X=180; k=ease(t,0,.25) if q['new'] else 1
        for f in q['tabs']:
            on=f==q['on']; w=len(f)*16+56; w=int(w*k) if on else w
            if w<8: continue
            p.save(); p.setClipRect(X,148,w,48,Qt.IntersectClip)
            if on: p.fillRect(X,148,w,48,QColor(*FUNDO)); p.fillRect(X,148,w,4,QColor(*AM))
            uni(p,X+28,156,f,32,W_ if on else CLARO); p.restore(); X+=w
        if q.get('src') and t>.2: uni(p,1856-len(q['src'])*16,156,q['src'],32,CLARO)
    def moldura(s,p,q):
        p.fillRect(52,160,1840,892,QColor(0,0,0,130)); p.fillRect(40,148,1840,892,QColor(*FUNDO)); p.fillRect(40,148,1840,48,QColor(*ESCURO))
        for k,c in enumerate(((255,0,0),AM,(0,206,87))): p.fillRect(64+k*32,162,20,20,QColor(*c))
    def window(s,p,q,t):
        v=s.prev(q); s.moldura(p,q); s.tabs(p,q,t); p.setClipRect(40,196,1840,800); getattr(s,q['kind'])(p,q,t,v); p.setClipping(False); p.fillRect(40,996,1840,44,QColor(*skin(q['san'])[2]))
        if q['kind']=='abertura' and t<.6: return
        pinta(p,60,1006,txt(q['bar'],3)); n=len(s.typed(q,t)[0]) if q['kind']=='abertura' else s.now(q,t,v) if q.get('line') else 0
        if n: r=txt('%s %d'%(s.linha,n),3); pinta(p,1863-r.width()-(swidth(s.canal,3)+48 if s.canal else 0),1006,r)
    # o quadro do clipe, a direita
    def side(s,p,im,y=0,h=448): p.save(); p.setClipRect(s.JX,540+y,s.JW,h,Qt.IntersectClip); p.setRenderHint(QPainter.SmoothPixmapTransform,not s.pixel); p.drawImage(QRect(s.JX,540,s.JW,448),im); p.restore()
    def panel(s,p,q,t,v):
        """O painel de baixo, que sobe na primeira parte que o usa. Devolve o alto dele."""
        a={'cena':534,'aula':534,'abertura':800,'intro':800,'imagem':800,'compara':800}.get(v['kind'] if v else '',996); return int(a+(534-a)*ease(t,.05,.4))
    # ---- os tipos de parte
    def typed(s,q,t):
        L=['']; last=0
        for a,c in q['K']:
            if a>t: break
            last=a
            if c=='\n': L.append('')
            elif c=='\b': L[-1]=L[-1][:-1]
            else: L[-1]+=c
        return L,last
    def abertura(s,p,q,t,v):
        HL=q['fim']+.25; PAN=HL+.75; up=ease(t,PAN,.35); top=int(996-196*up); L,last=s.typed(q,t); y=250; p.setClipRect(40,196,1840,top-196)
        for i,l in enumerate(L):
            cur=i==len(L)-1; k=str(i+1); uni(p,136-len(k)*16,y+16,k,32,AM if cur else CINZA); e=uni(p,188,y,l,64,(200,208,240) if i else THEME['com']); h=ease(t,HL+(i-1)*.14,.3) if i else 0
            if h: p.save(); p.setClipRect(176,y-6,int((e-164)*h),76,Qt.IntersectClip); p.fillRect(176,y-6,e-164,76,QColor(*AM)); uni(p,188,y,l,64,(0,0,0)); p.restore()
            if cur and t>.95 and (t-last<.35 or int((t-last)*2.4)%2==0): p.fillRect(e+(20 if t>HL else 4),y-6,32,76,QColor(*W_))
            y+=100
        p.setClipRect(40,196,1840,800); P,T,B=skin(q['san'])
        if up:
            p.fillRect(40,top,1840,996-top,QColor(*P)); p.fillRect(40,top,1840,4,QColor(*AM)); pinta(p,72,top+26,txt('%d %s'%(round(q['numero']*ease(t,PAN+.2,.7)),q['frase']),5))
            for i,l in enumerate(q['linhas']):
                if t>PAN+.55+i*.2: pinta(p,72,top+90+i*48,txt(l,3,AZUL))
    def aula(s,p,q,t,v):
        P,T,B=skin(q['san']); top=s.panel(p,q,t,v); n=q['line']; R=s.rows(q); at=[f for f in q['passos'] if f['t']<=t] or q['passos'][:1]; f=at[-1]; u=t-f['t']; old=at[-2] if len(at)>1 else None
        pos=n-4-30*(1-ease(t,0,.9)); i=int(pos); off=int((pos-i)*44); p.setClipRect(40,196,1840,min(316,top-196)); code(p,44,202-off,R[max(0,i):i+9],None,32,44,w=1832); l=R[n-1][1]; k=len(l)-len(tokens(l,THEME)[-1][0]); c=l[:k].rstrip(); a=len(c)-len(c.lstrip())
        foco=f.get('foco'); y=202+3*44; X=lambda j:140+cols(l[:j])*16; g=ease(u,.15,.35)
        if foco:
            dim=QColor(*FUNDO,170 if old and old.get('foco') else int(170*g)); p.fillRect(44,196,1832,y-196,dim); p.fillRect(44,y+44,1832,512-y-44,dim); uni(p,108-len(str(n))*16,y+6,str(n),32,AM)
            if foco=='codigo': p.fillRect(X(k)-8,y,1876-X(k),44,dim); s.caixa(p,X(a)-10,y-2,int((X(len(c))-X(a)+20)*g),48)
            else: p.fillRect(X(a)-8,y,X(k)-X(a)-8,44,dim); p.setClipRect(X(k)-8,y+2,int((cols(l[k:])*16+16)*g),40); p.fillRect(40,y,1840,44,QColor(*AM)); uni(p,X(k),y+6,l[k:],32,(0,0,0))
        p.setClipRect(40,196,1840,800); p.fillRect(40,top,1840,996-top,QColor(*P)); p.fillRect(40,top,1840,4,QColor(*AM))
        if t<.4: return
        pinta(p,72,562,txt(mai(f['titulo']),5,Y)); m=int((u-.25)*44); y=634
        for w in wrap(mai(f['texto']),s.JX-116,5):
            if m>0: pinta(p,72,y,txt(w[:m],5))
            m-=len(w); y+=60
        same=old and old['lado']==f['lado']; h=448 if same else int(448*ease(u,.1 if old else 0,.35))//4*4
        if old and not same and h<448: s.lado(p,q,old,t-old['t'],0,448)
        if h: s.lado(p,q,f,u,(448-h)//2,h)
    def caixa(s,p,x,y,w,h):
        if w>8:
            for r in ((x,y,w,4),(x,y+h-4,w,4),(x,y,4,h),(x+w-4,y,4,h)): p.fillRect(*r,QColor(*AM))
    def lado(s,p,q,f,u,y,h):
        if f['lado']=='jogo':
            ini=f.get('ini',1); k=int(max(0,u-f.get('segura',0))*FPS); s.side(p,s.photo(q['clip'],ini+k),y,h)
            if f.get('conta') and k<f['conta']+50: c=max(0,f['conta']-k); pinta(p,72,896,hudt(str(c),7)); pinta(p,256,924,txt(f['unidade'],4))   # fora do jogo, para nao tapar a acao
            return
        b=q['bytes']; p.save(); p.setClipRect(s.JX,540+y,s.JW,h,Qt.IntersectClip); p.fillRect(s.JX,540,s.JW,448,QColor(*ESCURO)); w=b['linhas']; a,m=b['marca']; on=f.get('foco')=='codigo'
        for i,x in enumerate(' '.join(w).split()):
            r,c=divmod(i,4); hot=on and a<=i<a+m; uni(p,s.JX+16+c*160,562+r*72,x,64,ROSA if hot and i==b['numero'] else W_ if hot else (84,92,134))
        r,c=divmod(a,4)
        if on: s.caixa(p,s.JX+6+c*160,562+r*72-4,int((m*160-32+20)*ease(u,.5,.35)),72)
        x=txt(f['rodape'],3,AZUL); p.fillRect(s.JX,932,s.JW,56,QColor(*skin(q['san'])[1])); pinta(p,s.JX+16,948,x); p.restore()
    def now(s,q,t,v):
        if q['kind']!='cena': return q['line']
        a=v['line'] if v and v['kind']=='cena' and v['src']==q['src'] else 4; return int(round(a+(q['line']-a)*ease(t,0,q.get('corre',.7))))
    def cena(s,p,q,t,v):
        P,T,B=skin(q['san']); cold=q['san']>30; same=v and v['kind']=='cena'; R=s.rows(q); a=v['line'] if same and v['src']==q['src'] else 4; c=q.get('corre',.7); top=s.panel(p,q,t,v)
        pos=a-4+(q['line']-a)*ease(t,0,c); i=int(pos); off=int((pos-i)*44); p.setClipRect(40,196,1840,min(316,top-196)); g=R[max(0,i):i+9]
        code(p,44,202-off,g,None,32,44,w=1832); k=ease(t,c+.05,.3)
        if k: p.setClipRect(44,196,int(1832*k),min(316,top-196)); code(p,44,202-off,g,q['line'],32,44,w=1832)
        p.setClipRect(40,196,1840,800); p.fillRect(40,top,1840,996-top,QColor(*P)); p.fillRect(40,top,1840,4,QColor(*AM))
        k=1 if same and v['tree'][0]==q['tree'][0] else ease(t,.15,.4); p.save(); p.translate(int(-276*(1-k)),top-534); s.tree(p,q); p.restore()
        g=ease(t,.1,q.get('abre',.35)); h=int(448*g)//4*4
        if s.camadas: p.fillRect(s.JX,540,s.JW,448,QColor(4,4,14))   # o jogo e os textos sao pecas soltas do projeto
        elif same and g<1: s.game(p,v,v['dur']+t,0,448)
        if h and not s.camadas: s.game(p,q,t,(448-h)//2,h)
        t0=q.get('fala',c+.1); m=int((t-t0)*q.get('ritmo',34)); y=600; z=q.get('s',5)
        if t>t0 or same and v['lang']==q['lang']: pinta(p,344,556,txt(q['lang'],3,FRIO if cold else QUENTE))
        if s.camadas: return
        for l in wrap(q['said'],s.JX-368,z):
            if m>0: pinta(p,344,y,txt(l[:m],z))
            m-=len(l); y+=z*8+16
        if t>t0+q.get('depois',1.1):
            M=wrap(q['why'],s.JX-368,3); y=978-len(M)*38
            for l in M: pinta(p,344,y,txt(l,3,AZUL if cold else MORNO)); y+=38
    def tree(s,p,q):
        P,T,B=skin(q['san']); p.fillRect(40,538,276,458,QColor(*T)); pinta(p,60,554,txt(q['tree'][0],3,Y)); y=590
        for f in q['tree'][1]:
            if f==q['file']: p.fillRect(40,y,276,44,QColor(*B))
            uni(p,76,y+6,f,32,W_ if f==q['file'] else SUAVE); y+=48
    def game(s,p,q,t,y,h): s.side(p,s.photo(q['clip'],1+q.get('ini',0)+int(max(0,t-.1)*FPS*q.get('vel',1))),y,h)
    def historico(s,p,q,t,v):
        P,T,B=skin(q['san']); pinta(p,88,226,txt(q['title'],5,Y)); X=480; seen=[r for r in q['rows'] if r['t']<=t]
        for i,r in enumerate(seen):
            y=300+i*92; k=ease(t,r['t'],.2)
            if r is seen[-1]: p.fillRect(40,y-14,int(1840*k),84,QColor(*P))
            if i: p.fillRect(X+14,y-76,4,int(92*k),QColor(*CINZA))
        for i,r in enumerate(seen):
            y=300+i*92; on=r is seen[-1]; uni(p,72,y+4,r['d'],48,AM if on else SUAVE); p.fillRect(X,y+12,32,32,QColor(*FUNDO)); p.fillRect(X+4,y+16,24,24,QColor(*(AM if on else (0,206,87) if r.get('ok') else CINZA)))
            uni(p,548,y+4,r['x'][:int((t-r['t'])*70)],48,W_ if on else (190,198,230))
        s.nota(p,q,t)
    def nota(s,p,q,t):
        P=skin(q['san'])[0]; a,L=q.get('nota',(0,[]))
        if L and t>a:
            y=int(996-(40+len(L)*52)*ease(t,a,.35)); p.fillRect(40,y,1840,996-y,QColor(*P)); p.fillRect(40,y,1840,4,QColor(*AM))
            for i,l in enumerate(L): pinta(p,72,y+26+i*52,txt(mai(l),4,W_ if i==0 else AZUL))
    def creditos(s,p,q,t,v):
        n=int((t-.4)*34); y=250
        for i,l in enumerate(q['text']):
            if n<0: break
            uni(p,120,y+16,str(i+1),32,CINZA); e=uni(p,188,y,l[:n],64,(200,208,240))
            if n<=len(l) or i==len(q['text'])-1 and int(t*2.4)%2==0: p.fillRect(e+4,y-6,32,76,QColor(*W_))
            n-=len(l)+4; y+=100
    def count(s,p,q,t):
        z=9; out=ease(t,q['dur']-.3,.3)*1920
        for l,y,sg,a in ((q['l1'],90,-1,.3),(q['l2'],250,1,.42)): pinta(p,int(960-cwidth(l,z)//2+sg*(1920*(1-ease(t,a,.45))+out)),y,bigt(l,z))
        k=ease(t,.75,.25)
        if k: p.fillRect(0,430+int(230*(1-k)),1920,int(460*k),QColor(0,0,0,120))
        if t>q['dur']-.3: return
        for i,(n,v) in enumerate(q['rows']):
            a=1.0+i*.7; y=476+i*112+(30 if i==2 else 0)
            if t<a: break
            w=str(int(round(v*ease(t,a+.1,.5)))); pinta(p,520,y,hudt(n,7)); pinta(p,1400-len(w)*56,y,hudt(w,7))
    # ---- as partes sem codigo. Os textos dos passos saem de textos(), que o projeto do Kdenlive tambem le, para cada um ser uma peca solta
    def grande(s,q):
        """Onde fica o jogo grande de um clipe: x, y, largura e altura. Em pixel art, so por numero inteiro."""
        W,H=s.telinha; k=784//H if s.pixel else min(784/H,1240/W); w,h=round(W*k),round(H*k); return 1872-w,196+(800-h)//2,w,h
    def textos(s,q):
        """Os textos soltos de uma parte: quando entra e sai, e as linhas do titulo e do texto (x, y, linhas, tamanho, cor, letras por segundo)."""
        O=[]; L=q.get('passos',()); D=q['dur']
        if q['kind']=='citacao':
            w=1000 if q.get('foto') else 1640; W=wrap(mai(q['said']),w,6); y=300+max(0,(5-len(W))*32); f=y+len(W)*64+40; O+=[(q.get('fala',.4),D,q['said'],[(148,y,W,6,W_,34)]),(q.get('depois',1.2),D,q['quem'],[(148,f,[mai(q['quem'])],4,Y,0),(148,f+52,[mai(q['origem'])],3,AZUL,0)]+([(148,996-40-len(wrap(mai(q['why']),w,4))*50,wrap(mai(q['why']),w,4),4,MORNO,0)] if q.get('why') else []))]
        for i,f in enumerate(L):
            if q['kind']=='clipe': x=s.grande(q)[0]; w=x-72-32; z=5 if w>560 else 4; tt=wrap(mai(f['titulo']),w,z); y=236; I=[(72,y,tt,z,Y,0),(72,y+len(tt)*(z*8+16)+24,wrap(mai(f['texto']),w,4),4,W_,44)]
            elif q['kind'] in ('imagem','compara'): I=[(72,822,[mai(f['titulo'])],5,Y,0),(72,884,wrap(mai(f['texto']),1776,4),4,W_,50)]
            else: continue
            O.append((f['t']+.2,L[i+1]['t'] if i+1<len(L) else D,f['titulo'],I))
        return O
    def escreve(s,p,q,t):
        if s.camadas: return
        for a,b,_,I in s.textos(q):
            if not a<=t<b and not (b>=q['dur'] and t>=b): continue
            for x,y,W,z,c,r in I:
                m=int((t-a)*r) if r else 9999
                for l in W:
                    if m>0: pinta(p,x,y,txt(l[:m],z,c))
                    m-=len(l); y+=PASSA[z]
    def passo(s,q,t): L=q['passos']; i=max([0]+[i for i,f in enumerate(L) if f['t']<=t]); return L[i],L[i-1] if i else None,t-L[i]['t']
    def andou(s,q,t):
        """Em que quadro do clipe a parte esta, sem contar o tempo parado."""
        L=q['passos']; n=0
        for i,f in enumerate(L):
            if f['t']>=t: break
            if not f.get('parado'): n+=min(t,L[i+1]['t'] if i+1<len(L) else 1e9)-f['t']
        return q.get('ini',0)+int(n*FPS+.5)
    def clipe(s,p,q,t,v):
        x,y,w,h=s.grande(q); f,_,u=s.passo(q,t); p.fillRect(40,196,1840,800,QColor(*skin(q['san'])[0])); p.fillRect(x-24,196,4,800,QColor(*AM)); p.fillRect(x,y,w,h,QColor(4,4,14))
        if not s.camadas:
            p.save(); p.setRenderHint(QPainter.SmoothPixmapTransform,not s.pixel); p.drawImage(QRect(x,y,w,h),s.photo(q['clip'],1+s.andou(q,t))); p.restore()
            if f.get('marca'): a,b,c,d=f['marca']; s.caixa(p,int(x+a*w),int(y+b*h),int((c-a)*w*ease(u,.15,.35)),int((d-b)*h))
        s.escreve(p,q,t)
    def rodape(s,p,q): p.fillRect(40,800,1840,196,QColor(*skin(q['san'])[0])); p.fillRect(40,800,1840,4,QColor(*AM))
    def imagem(s,p,q,t,v):
        im=figura(q['img']); W,H=im.width(),im.height(); f,o,u=s.passo(q,t); p.save(); p.setClipRect(40,196,1840,604,Qt.IntersectClip); p.fillRect(40,196,1840,604,QColor(*ESCURO))
        def vista(f):   # a escala e o centro que mostram esse pedaco inteiro
            a,b,c,d=(f or {}).get('ver') or (0,0,1,1); return min(1840/((c-a)*W),604/((d-b)*H)),(a+c)/2*W,(b+d)/2*H
        k=u/.9; k=clamp(k) if o else 1; k=k*k*(3-2*k); A,B=vista(o),vista(f); z=A[0]*(B[0]/A[0])**k; cx,cy=(a+(b-a)*k for a,b in zip(A[1:],B[1:])); cx,cy=(max(m/z,min(T-m/z,c)) if T>2*m/z else T/2 for c,T,m in ((cx,W,920),(cy,H,302))); X=lambda a:960+(a*W-cx)*z; Y0=lambda b:498+(b*H-cy)*z
        p.setRenderHint(QPainter.SmoothPixmapTransform,not q.get('pixel') or z<1); p.drawImage(QRectF(X(0),Y0(0),W*z,H*z),im,QRectF(0,0,W,H))
        for a,b,c,d in lista(f.get('marca')): s.caixa(p,int(X(a)),int(Y0(b)),int((X(c)-X(a))*ease(u,.8 if o else .3,.35)),int(Y0(d)-Y0(b)))
        if q.get('nome'): r=txt(q['nome'],3); p.fillRect(1880-r.width()-32,752,r.width()+32,48,QColor(*ESCURO)); pinta(p,1880-r.width()-16,764,r)
        p.restore(); s.rodape(p,q); s.escreve(p,q,t)
    def compara(s,p,q,t,v):
        L=q['lados']; n=len(L); w=(1840-32*(n+1))//n; f,_,u=s.passo(q,t); p.fillRect(40,196,1840,604,QColor(*FUNDO))
        for i,l in enumerate(L):
            im=s.photo(l['clip'],1+l.get('ini',0)+int(t*FPS)) if l.get('clip') else figura(l['img']); px=s.pixel if l.get('clip') else q.get('pixel'); k=min(w/im.width(),500/im.height()); k=int(k) if px and k>1 else k; a,b=int(im.width()*k),int(im.height()*k); e=ease(t,.1+i*.15,.4); x=72+i*(w+32)+(w-a)//2; y=212+(500-b)//2+int(604*(1-e))
            p.fillRect(x-4,y-4,a+8,b+8,QColor(*CINZA)); p.save(); p.setRenderHint(QPainter.SmoothPixmapTransform,not px or k<1); p.drawImage(QRect(x,y,a,b),im); p.restore(); r=txt(l['nome'],4); pinta(p,72+i*(w+32)+(w-r.width())//2,740+int(604*(1-e)),r)
            for j,c,d,g,h in lista(f.get('marca')):
                if i==j: s.caixa(p,int(x+c*a),int(y+d*b),int((g-c)*a*ease(u,.5,.35)),int((h-d)*b))
        s.rodape(p,q); s.escreve(p,q,t)
    def citacao(s,p,q,t,v):
        p.fillRect(40,196,1840,800,QColor(*skin(q['san'])[0])); a=s.textos(q); y=a[0][3][0][1]; n=len(a[0][3][0][2]); p.fillRect(88,y-8,12,int((n*64+140)*ease(t,.1,.4)),QColor(*AM))
        if q.get('foto'): s.foto(p,1220,250,600,600,q['foto'],q.get('legenda',''))
        s.escreve(p,q,t)
    def numeros(s,p,q,t,v):
        """Barras de uma medida so, sempre a partir do zero, com o numero escrito ao lado."""
        P,T,B=skin(q['san']); pinta(p,88,226,txt(mai(q['title']),5,Y)); R=q['rows']; m=q.get('max') or max(r['v'] for r in R); x=88+max(txt(r['x'],4).width() for r in R)+32; w=1840-x-max(txt(r['w'],5).width() for r in R)-24; g=min(110,int((640 if not q.get('nota') else 480)/len(R)))
        p.fillRect(x-4,300,4,g*len(R),QColor(*CINZA))
        for i,r in enumerate(R):
            if t<r['t']: continue
            y=300+i*g+g//2; k=ease(t,r['t'],.7); l=int(w*r['v']/m*k); a=txt(r['x'],4,W_); pinta(p,x-32-a.width(),y-16,a); p.fillRect(x,y-12,l,24,QColor(*AM)); pinta(p,x+l+20,y-20,txt(r['w'],5) if k>.98 else txt('',5))
        s.nota(p,q,t)
    # ---- a introducao: desenhos e fotos em cima, uma frase embaixo
    def intro(s,p,q,t,v):
        P,T,B=skin(q['san']); at=[f for f in q['passos'] if f['t']<=t] or q['passos'][:1]; f=at[-1]; u=t-f['t']; k=int(1840*ease(u,0,.45))//8*8 if len(at)>1 else 1840; p.setClipRect(40,196,1840,604)
        if k<1840: p.save(); p.translate(-k,0); getattr(s,'d_'+at[-2]['arte'])(p,q,at[-2],t-at[-2]['t']); p.restore()
        p.save(); p.translate(1840-k,0); getattr(s,'d_'+f['arte'])(p,q,f,u); p.restore()
        p.setClipRect(40,196,1840,800); p.fillRect(40,800,1840,196,QColor(*P)); p.fillRect(40,800,1840,4,QColor(*AM)); pinta(p,72,822,txt(mai(f['titulo']),5,Y)); m=int((u-.2)*50); y=884
        for w in wrap(mai(f['texto']),1776,4):
            if m>0: pinta(p,72,y,txt(w[:m],4))
            m-=len(w); y+=50
    def foto(s,p,x,y,w,h,f,nome=''):
        """Uma foto num quadro, como aberta no editor, com o nome embaixo. f e o arquivo, ou (arquivo, corte), com o corte em fracoes: x0, y0, x1, y1."""
        f,c=(f,(0,0,1,1)) if isinstance(f,str) else f; k=52 if nome else 0; p.fillRect(x+10,y+10,w+8,h+8+k,QColor(0,0,0,110)); p.fillRect(x-4,y-4,w+8,h+8+k,QColor(*AM)); p.drawImage(x,y,imagem(f,w,h,c))
        if nome: p.fillRect(x,y+h+4,w,48,QColor(*ESCURO)); pinta(p,x+16,y+h+12,txt(nome,3))
    def seta(s,p,x,y,w,u,t):
        """Uma seta de blocos, com numeros ou faiscas que andam por ela."""
        g=int(w*ease(u,0,.35))//8*8
        if g<=0: return
        p.fillRect(x,y-4,max(0,g-16),8,QColor(*AM))
        if g>=w//8*8:
            for i in range(4): p.fillRect(x+g-16-8*i+8,y-4-8*i,8,8+16*i,QColor(*AM))
            for i in range(3): z=(t*.8+i/3)%1; p.fillRect(x+int((g-32)*z)//4*4,y-8,8,16,QColor(*W_))
    def d_console(s,p,q,f,u):
        s.foto(p,820,250,960,430,q['fotos']['console'],f['nome']); k=ease(u,.9,.5)
        if k: s.foto(p,100-int(800*(1-k))//8*8,250,640,430,q['fotos']['cartuchos'],f['cartucho'])
    def tela(s,p,x,y,w,h,q,f,u,liga):
        """A foto da televisao com o jogo dentro da tela. tela sao os quatro cantos dela, em fracoes da foto inteira."""
        s.foto(p,x,y,w,h,q['fotos']['tv']); g,(a,b,c,d)=q['fotos']['tv']; k=clamp((u-liga)/.2)
        if k:
            P=[QPointF(x+(i-a)/(c-a)*w,y+(j-b)/(d-b)*h) for i,j in q['tela']]; im=s.photo(q['clip'],f.get('ini',1)+int((u-liga)*FPS)).scaled(960,672); T=QTransform.quadToQuad(QPolygonF([QPointF(0,0),QPointF(960,0),QPointF(960,672),QPointF(0,672)]),QPolygonF(P))
            T=T[1] if isinstance(T,tuple) else T
            p.save(); p.setRenderHint(QPainter.SmoothPixmapTransform); p.setRenderHint(QPainter.Antialiasing); p.setOpacity(k); p.setTransform(T,True); p.drawImage(0,0,im); p.restore()
    def d_chip(s,p,q,f,u):
        s.foto(p,72,290,440,330,q['fotos']['placa']); X=1230; s.tela(p,X,234,600,500,q,f,u,3.4); a=f['bytes'].split(); m=int((u-1.7)*14)
        if u>.7: c=q['chip']; k=ease(u,.7,.3); s.caixa(p,72+int(440*c[0]),290+int(330*c[1]),int(440*(c[2]-c[0])*k),int(330*(c[3]-c[1])))
        s.seta(p,528,430,56,u-1.4,u)
        if m>0:
            for i in range(20):
                if i<m: uni(p,604+(i%4)*72,316+i//4*52,a[(i+(max(0,m-20)//4)*4)%len(a)],32,ROSA if i==min(m,20)-1 or i%7==m%7 else SUAVE)
        if u>2.4: s.foto(p,900,340,260,190,q['fotos']['console'])
        s.seta(p,1172,430,48,u-3,u); s.legendas(p,[(292,f['nomes'][0],.9),(740,f['nomes'][1],1.8),(1030,f['nomes'][2],2.4),(1530,f['nomes'][3],3.4)],u,(642,590,552,754))
    def legendas(s,p,L,u,Y_):
        for (x,t,a),y in zip(L,Y_):
            if u>a: r=txt(t,3); pinta(p,x-r.width()//2,y,r)
    def d_montar(s,p,q,f,u):
        def quadro(x,y,w,h,t): p.fillRect(x+10,y+10,w,h,QColor(0,0,0,110)); p.fillRect(x-4,y-4,w+8,h+8,QColor(*CINZA)); p.fillRect(x,y,w,h,QColor(*ESCURO)); p.fillRect(x,y,w,44,QColor(30,34,74)); pinta(p,x+16,y+10,txt(t,3))
        N=f['nomes']; quadro(72,232,800,330,N[0]); L=f['codigo']; m=int((u-.4)*30); p.save(); p.setClipRect(72,276,800,286,Qt.IntersectClip)
        for i,l in enumerate(L):
            if m<=0: break
            x=96
            for t,c in tokens(l[:m],THEME): x=uni(p,x,296+i*52,t,32,c)
            if m<len(l) or i==len(L)-1 and int(u*2.4)%2==0: p.fillRect(x+4,294+i*52,16,38,QColor(*W_))
            m-=len(l)+6
        p.restore(); a=f['monta']; s.seta(p,892,396,88,u-a,u); w=ease(u,a+.3,.3)
        if w: quadro(1000,300,300,190,N[1]); [p.fillRect(1040+i*56,392,40,40,QColor(*(AM if int(u*6)%4==i and u<a+3.2 else (0,206,87) if u>=a+3.2 else (66,70,98)))) for i in range(4)]
        s.seta(p,1320,396,88,u-a-.7,u); k=ease(u,a+.9,.3); B=f['bytes']
        if k:
            quadro(1428,232,420,330,N[2]); n=int((u-a-1.1)*7)
            for i,b in enumerate(B):
                if i<n:
                    for j,h in enumerate(b.split()): uni(p,1452+j*128,296+i*52,h,48,W_ if i==n-1 else ROSA)
        if u>a+2.6: s.foto(p,1548,int(616+190*(1-ease(u,a+2.6,.4)))//4*4,180,140,q['fotos']['placa']); p.fillRect(1634,570,8,34,QColor(*AM)); [p.fillRect(1634-8*i,604-8*i,8+16*i,8,QColor(*AM)) for i in range(3)]; r=txt(N[3],3); pinta(p,1520-r.width(),670,r)
    def d_maquinas(s,p,q,f,u):
        for i,(k,x,w) in enumerate((('pc',110,640),('amiga',950,800))):
            t=f['troca']*i; X=x+int(1100*(1-ease(u,t,.35)))//8*8 if i else x
            if u>=t: s.foto(p,X,234,w,476,q['fotos'][k]); r=txt(f['nomes'][i],4); pinta(p,X+w//2-r.width()//2,738,r)
    # ---- um quadro
    def treme(s,q,n): j=q.get('treme',0); r=random.Random(n//3); return r.randint(-j,j)*4,r.randint(-j,j)*4
    def draw(s,n,q=None):
        """O quadro n do video. Com q, so essa parte, mesmo depois do fim dela."""
        t=n/FPS; q,u=(q,t-q['at']) if q else s.part(t); v=s.prev(q); im=QImage(1920,1080,QImage.Format_RGB32); im.fill(0); p=QPainter(im); s.back(p,q,u,n); j=q.get('treme',0)
        if j: p.translate(*s.treme(q,n))
        if q['kind']=='contagem':
            if v and u<.4: z,s.camadas=s.camadas,0; p.save(); p.translate(0,int(960*(u/.4)**2)//4*4); s.window(p,v,v['dur']); p.restore(); s.hud(p,v,9); s.camadas=z
            s.count(p,q,u)
        else:
            s.hud(p,q,u); p.save()
            if q['kind']=='abertura': p.translate(0,int(960*(1-ease(u,.1,.5)))//4*4)
            elif v and v['kind']=='contagem': p.translate(0,int(960*(1-ease(u,0,.4)))//4*4)
            s.window(p,q,u); p.restore()
        if s.canal and not s.camadas: r=txt(s.canal,3,AZUL); pinta(p,1863-r.width(),1006,r)   # o nome do canal, parado no canto o video todo
        p.end(); return im
Molde=type('Molde',tuple(c for c in (getattr(tema,'Estilo',None),Base) if c),{})   # o molde com a cara do tema
PASSA={3:38,4:50,5:56,6:64}   # de uma linha de texto para a outra, conforme o tamanho
def lista(m): return () if not m else m if isinstance(m[0],(tuple,list)) else (m,)
@functools.lru_cache(8)
def figura(f):
    im=QImage(f)
    if im.isNull(): sys.exit('Falta a imagem '+f)
    return im.convertToFormat(QImage.Format_ARGB32_Premultiplied)
@functools.lru_cache(None)
def imagem(f,w,h,c=(0,0,1,1)):
    """Uma foto, cortada no meio para caber em w por h."""
    im=QImage(f)
    if im.isNull(): sys.exit('Falta a foto '+f)
    W,H=im.width(),im.height(); im=im.copy(int(W*c[0]),int(H*c[1]),int(W*(c[2]-c[0])),int(H*(c[3]-c[1]))); im=im.scaled(w,h,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation); return im.copy((im.width()-w)//2,(im.height()-h)//2,w,h)
def folha(files,out,cols=4,w=480):
    h=w*9//16; im=QImage(cols*(w+4),-(-len(files)//cols)*(h+4),QImage.Format_RGB32); im.fill(QColor(90,90,90)); p=QPainter(im)
    for i,f in enumerate(files): pinta(p,i%cols*(w+4),i//cols*(h+4),f.scaled(w,h,Qt.IgnoreAspectRatio,Qt.SmoothTransformation))
    p.end(); im.save(out)
def grava(m,out,a,b,q=None):
    f=subprocess.Popen([*FFMPEG,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','1920x1080','-r',str(FPS),'-i','-','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for n in range(a,b): im=m.draw(n,q); f.stdin.write(bytes(im.constBits()))
    f.stdin.close(); return f.wait()
def volume(f):
    """Quanto falta para uma musica chegar a -18 LUFS."""
    r=subprocess.run([*FFMPEG,'-hide_banner','-nostats','-i',f,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; return -18-float(re.findall(r'I:\s+(-[\d.]+) LUFS',r)[-1])
def teclado(m,out,sr=48000):
    """Uma batida na hora de cada tecla da abertura, sorteada das 12 de teclas.flac (0,2 s cada). Espaco e Enter saem mais graves."""
    subprocess.run([*FFMPEG,'-v','error','-y','-i',os.path.join(os.path.dirname(os.path.abspath(__file__)),'teclas.flac'),'-ac','1','-ar',str(sr),'-c:a','pcm_s16le',TMP+'/t.wav'],check=True)
    w=wave.open(TMP+'/t.wav'); a=array.array('h',w.readframes(w.getnframes())); w.close(); z=sr//5; K=[a[i:i+z] for i in range(0,len(a)-z//2,z)]
    r=random.Random(9); T=[(q['at']+t,c) for q in m.P if q['kind']=='abertura' for t,c in q['K']]; buf=[0.]*int(sr*(max(t for t,_ in T)+.5)); last=-1
    for t,c in T:
        k=r.choice([x for x in range(len(K)) if x!=last]); last=k; s=K[k]; v=r.uniform(.94,1.06)*(.8 if c in ' \n' else 1); g=r.uniform(.6,1)*(1.3 if c in ' \n' else 1); j=int(t*sr)
        for i in range(int((len(s)-2)/v)): x=i*v; n=int(x); buf[j+i]+=(s[n]+(s[n+1]-s[n])*(x-n))*g
    p=max(map(abs,buf)); w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(array.array('h',[int(x/p*30000) for x in buf]).tobytes()); w.close()
def dura(f): w=wave.open(f); d=w.getnframes()/w.getframerate(); w.close(); return d
def falas(m):
    """Quando cada voz comeca, quanto dura e de que arquivo vem."""
    V=[]
    for q in m.P if m.vozes else ():
        for f in [q,*q.get('passos',())]:
            if f.get('voz'): g='%s/%s.wav'%(m.vozes,f['voz']); V.append((q['at']+(q.get('fala',.35) if q['kind']=='cena' else .35 if not f.get('t') else f['t']+.15),dura(g),g))
    return sorted(V)
def musicas(m):
    """Cada musica: arquivo, onde comeca, quanto dura, em quanto tempo some e quantos dB leva para -18 LUFS."""
    return [(q['f'],m.P[q['de']]['at'],m.P[q['ate']]['at']+m.P[q['ate']]['dur']-m.P[q['de']]['at'],q.get('some',.12),volume(q['f'])) for q in m.musica]
def efeitos(m): return [(q['f'],m.P[q['de']]['at']+q.get('t',0),q.get('corta',0),q.get('db',0)) for q in m.sons]
def baixos(m,a,d,junta=1.2):
    """Os trechos (contados de a) em que a musica fica baixa: as falas, juntando as que tem menos de `junta` entre si."""
    O=[]
    for t,l,_ in falas(m):
        t-=a
        if t+l<0 or t>d: continue
        if O and t-O[-1][1]<junta: O[-1][1]=t+l
        else: O.append([t,t+l])
    return O
BAIXA=-8.5   # quanto a musica desce, em dB, enquanto alguem fala
def som(m,out):
    """As vozes, os sons e as musicas; `some` e o tempo que uma musica leva para sumir."""
    I=[]; F=[]; n=lambda: len(F)
    for f,a,d,k,v in musicas(m):
        e='+'.join('clip((t-%.3f)/.25,0,1)*clip((%.3f-t)/.4,0,1)'%(x-.25,y+.4) for x,y in baixos(m,a,d)); b=",volume='1-%.3f*min(1,%s)':eval=frame"%(1-10**(BAIXA/20),e) if e else ''
        F.append('[%d:a]aresample=48000,atrim=0:%.4f,asetpts=PTS-STARTPTS,volume=%.2fdB%s,afade=t=out:st=%.4f:d=%.3f,adelay=%d:all=1[m%d]'%(n(),d,v,b,d-k,k,round(a*1000),n())); I+=['-i',f]
    for f,t,c,v in efeitos(m): F.append('[%d:a]aresample=48000,atrim=%.3f,asetpts=PTS-STARTPTS,volume=%.1fdB,aformat=channel_layouts=stereo,adelay=%d:all=1[m%d]'%(n(),c,v,round(t*1000),n())); I+=['-i',f]
    if any(q.get('teclado') for q in m.P):
        teclado(m,TMP+'/teclas.wav'); F.append('[%d:a]volume=%.1fdB,aformat=channel_layouts=stereo[m%d]'%(n(),next(q['teclado'] for q in m.P if q.get('teclado')),n())); I+=['-i',TMP+'/teclas.wav']
    for t,_,f in falas(m): F.append('[%d:a]aresample=48000,volume=6dB,aformat=channel_layouts=stereo,adelay=%d:all=1[m%d]'%(n(),round(t*1000),n())); I+=['-i',f]
    F.append(''.join('[m%d]'%i for i in range(n()))+'amix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.4f,alimiter=limit=.84:level=false[o]'%(n(),m.end))
    subprocess.run([*FFMPEG,'-v','error','-y',*I,'-filter_complex',';'.join(F),'-map','[o]','-ac','2',out],check=True)
def main(m):
    v=sys.argv[1:]
    if not v: sys.exit(__doc__)
    if v[0]=='--som': return som(m,v[1])
    if v[0]=='--projeto': sys.modules.setdefault('molde',sys.modules[__name__]); import projeto; return projeto.escreve(m,v[1],v[2],'--so-xml' in v,int(v[v.index('--desde')+1]) if '--desde' in v else 0)
    if v[0]=='--foto' and v[2:]==['todas']: v[2:]=['%d:%.2f'%(i,q['dur']*.72) for i,q in enumerate(m.P)]
    if v[0]=='--foto': return folha([m.draw(int((m.P[int(x.split(':')[0])]['at']+float(x.split(':')[1]))*FPS)+1) for x in v[2:]],v[1])
    a,b=(int(float(x)*FPS) for x in v[1:3]) if len(v)>2 else (0,int(m.end*FPS)); N=max(1,min(8,(os.cpu_count() or 2)-1)); out=os.path.abspath(v[0])
    for q in m.P:
        for c,_ in m.usa(q): m.photo(c,1)
    kids=[]
    for i in range(N):   # um pedaco do video por processador
        k=os.fork()
        if not k:
            try: r=grava(m,'%s/p%d.mp4'%(TMP,i),a+(b-a)*i//N,a+(b-a)*(i+1)//N)
            except BaseException as e: print(repr(e),file=sys.stderr); r=1
            os._exit(1 if r else 0)
        kids.append(k)
    if any([os.waitpid(k,0)[1] for k in kids]): sys.exit('Um dos pedacos falhou')
    open(TMP+'/l.txt','w').write(''.join("file 'p%d.mp4'\n"%i for i in range(N)))
    S=[]
    if m.musica: som(m,TMP+'/som.wav'); S=['-ss',str(a/FPS),'-t',str((b-a)/FPS),'-i',TMP+'/som.wav','-c:a','aac','-b:a','256k']
    subprocess.run([*FFMPEG,'-v','error','-y','-f','concat','-i',TMP+'/l.txt',*S[:6],'-c:v','copy',*S[6:],'-movflags','+faststart',out],check=True); print('%s: %.1f s'%(out,(b-a)/FPS))
