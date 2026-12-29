"""O tema neutro: uma letra de largura fixa do sistema e um fundo de quadrados. Um tema novo pode partir dele, como faz pc2004.py.

Todo tema da: small = letra dos textos; big = letra dos cartoes; hud = letra do placar (e swidth, cwidth e hw, a largura de cada uma); uni = letra do codigo; code = codigo
colorido, com o numero da linha; heat = o fundo; skin = as cores da janela; level = em qual das quatro cores o numero do placar cai. Todas medem por s: 8*s e a altura de uma linha.
Para o Kdenlive: NOME, PESO, px, sobe e guarda. Se quiser: as cores do comeco de molde.py, MAIUSC=False (textos como foram escritos) e a classe Estilo.
VIDEO_FONTE aponta para uma letra (.ttf ou .otf) de largura fixa, a do codigo; sem ela vale a do sistema. VIDEO_CODIGO e a pasta dos arquivos de codigo, e VIDEO_LETRAS, a codificacao deles.
"""
import functools, os, re, shutil, sys, unicodedata
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication; app=QApplication.instance() or QApplication([])
from PySide6.QtGui import *; from PySide6.QtCore import *
A=os.environ.get('VIDEO_CODIGO','')   # a pasta de onde saem os arquivos de codigo citados nas cenas
A=os.path.join(A,'') if A else ''
def fonte():
    f=os.environ.get('VIDEO_FONTE','')
    if f:
        n=QFontDatabase.addApplicationFont(f)
        if n<0: sys.exit('Nao abriu a letra '+f)
        return QFontDatabase.applicationFontFamilies(n)[0]
    for n in ('DejaVu Sans Mono','Noto Sans Mono','Liberation Mono','Menlo','Consolas'):
        if n in QFontDatabase.families(): return n
    return QFontDatabase.systemFont(QFontDatabase.FixedFont).family()
fam=fonte(); texto=fam   # texto: a letra dos textos, que pode ser outra e nao precisa ter largura fixa
NOME=texto; PESO=700; Y=(255,225,0); W_=(255,255,255)
@functools.lru_cache(None)
def letra(px,peso=700,qual=''): f=QFont(qual or texto); f.setPixelSize(px); f.setWeight(QFont.Weight(peso)); return f
@functools.lru_cache(None)
def medida(px,peso=700): m=QFontMetricsF(letra(px,peso)); return m.horizontalAdvance('0'),m.ascent(),m.capHeight()
def escreve(p,x,y,t,px,col,sombra=0):
    """Texto com o alto da maiuscula em y."""
    _,_,k=medida(px); p.setRenderHint(QPainter.TextAntialiasing); p.setFont(letra(px)); b=y+k
    if sombra: p.setPen(QColor(0,0,0)); p.drawText(QPointF(x+sombra,b+sombra),t)
    p.setPen(QColor(*col)); p.drawText(QPointF(x,b),t)
PX=px=lambda s: 9*s                                         # o tamanho da letra, tambem no Kdenlive
def sobe(s): _,a,k=medida(px(s)); return round(a-k)         # no Kdenlive, a folga em cima da maiuscula
def guarda(pasta):
    f=os.environ.get('VIDEO_FONTE','')
    if f: shutil.copy2(f,pasta)
@functools.lru_cache(None)
def corre(t,px): return QFontMetricsF(letra(px)).horizontalAdvance(t)
def swidth(t,s): return int(corre(t.replace('~',''),PX(s))+.999)
def small(p,x,y,t,s=4,col=W_,**k):
    """A letra dos textos. ~entre tils~ muda para amarelo."""
    for i,r in enumerate(t.split('~')): escreve(p,x,y,r,PX(s),Y if i%2 else col,max(1,s//2)); x+=corre(r,PX(s))
    return x
def wrap(t,w,s):
    out=['']
    for k in t.split(' '):
        if out[-1] and swidth(out[-1]+' '+k,s)>w: out.append(k)
        else: out[-1]=(out[-1]+' '+k).strip()
    al=False; fix=[]
    for l in out: l=('~' if al else '')+l; al=bool(l.count('~')%2); fix.append(l+('~' if al else ''))
    return fix
def cwidth(t,s): return int(corre(t,18*s))
def big(p,x,y,t,s=4,**k): escreve(p,x,y,t,18*s,W_,s)
HP=lambda s: 13*s
def hw(t,s): return int(len(t)*8*s)
def hud(p,x,y,t,s=4,col=Y,num=W_):
    for c in t.upper(): escreve(p,x,y+2*s,c,HP(s),num if c.isdigit() or c in '-:.' else col,s); x+=8*s
    return x
# ---- codigo
def largura(c): return 2 if unicodedata.east_asian_width(c) in 'WF' else 1
def cols(t): return sum(map(largura,t))
def uni(p,x,y,t,size,col,cell=None):
    px=int(size*.82); f=letra(px,500,fam); p.setRenderHint(QPainter.TextAntialiasing); p.setFont(f); p.setPen(QColor(*col)); b=y+(size+QFontMetricsF(f).capHeight())/2; c0=0; cw=size//2
    for c in t: p.drawText(QPointF(x+c0*cw,b),c); c0+=largura(c)
    return x+c0*cw
def detab(t):
    o=''
    for c in t: o+=' '*(8-cols(o)%8) if c=='\t' else c
    return o.rstrip()
THEME=dict(label=(255,206,0),op=(116,206,255),num=(255,144,206),reg=(172,255,144),txt=(230,235,255),com=(130,140,190),sep=(150,160,210))
COM=re.compile(r'(?://|/\*|(?:(?<=\s)|^)(?:;|--(?=\s)|#(?=[\s!])))')   # onde um comentario comeca: C e parentes, assembly, SQL e Lua, Python e shell
PAL=set('if else elif for while do return def class import from as with try except finally raise function var let const new struct enum union static void int float double char bool case switch break continue public private fn use mod impl local then end and or not in is lambda yield async await package func type interface'.split())
def tokens(l,T):
    q=None; k=len(l)
    for i,c in enumerate(l):   # um comentario dentro de aspas nao e comentario
        if q: q=None if c==q else q
        elif c in '"\'' : q=c
        elif COM.match(l,i): k=i; break
    code,com=l[:k],l[k:]; out=[]
    if (m:=re.match(r'\s*[.?]?\w+:(?=\s|$)',code)): out.append((m[0],T['label'])); code=code[m.end():]
    for t in re.findall(r'"[^"]*"|\'[^\']*\'|#?\$?\b[0-9][0-9a-zA-Z_.]*\b|\w+|\s+|\W',code): out.append((t,T['reg'] if t[0] in '"\'' else T['num'] if re.match(r'#?\$?\d',t) else T['op'] if t in PAL else T['txt'] if re.match(r'\w|\s',t) else T['sep']))
    if com: out.append((com,T['com']))
    return out
def lines(f,a,b,enc=os.environ.get('VIDEO_LETRAS','utf-8')):
    L=open(A+f,'rb').read().decode(enc,'replace').replace('\r','').split('\n'); return [(i,detab(L[i-1])) for i in range(a,b+1)]
def code(p,x,y,rows,hot,size=32,lead=44,T=THEME,gut=(110,120,170),hl=(255,225,0),hltext=(0,0,0),rowbg=(255,255,255,22),w=1700,cut=0,gapafter=0,dx=96):
    """As linhas de codigo; a linha hot fica acesa no comentario, ou inteira, se nao tiver um."""
    for n,l in rows:
        on=n==hot; Y0=y+(lead-size)//2; t=str(n)
        if on: p.fillRect(x,y,w,lead,QColor(*rowbg))
        uni(p,x+dx-32-len(t)*size//2,Y0,t,size,hl if on else gut); X=x+dx; tk=tokens(l,T); com=tk and tk[-1][1]==T['com']
        for i,(t,c) in enumerate(tk):
            if on and t.strip() and (i==len(tk)-1 if com else True):
                v=len(t)-len(t.lstrip()); p.fillRect(X-(8 if com else 0),y+2,cols(t)*size//2+(16 if com else 0),lead-4,QColor(*hl)); c=hltext
            X=uni(p,X,Y0,t,size,c)
        y+=lead
# ---- fundo e cores: azul, roxo, vinho e vermelho, conforme o numero do placar cai
def level(v): return 0 if v>60 else 1 if v>30 else 2 if v>6 else 3
TOM={0:((22,40,120),(28,50,144)),1:((56,24,112),(68,30,134)),2:((98,18,66),(116,24,78)),3:((112,14,18),(134,20,24))}
def heat(san,f=0):
    """Um quadro do fundo, 320x224. f vai de 0 a 3: a cada troca do molde, uma diagonal dos quadrados acende."""
    a,b=TOM[level(san)]; im=QImage(320,224,QImage.Format_RGB32); im.fill(QColor(*a)); p=QPainter(im)
    for y in range(7):
        for x in range(10):
            if (x+y)%2==0: p.fillRect(x*32+3,y*32+3,26,26,QColor(*b).lighter(114 if f and (x+y)%4==(f%2)*2 else 100))
    p.end(); return im
SKIN={0:((24,30,70),(18,21,48),(52,52,172)),1:((44,24,74),(30,18,52),(116,0,172)),2:((62,18,44),(42,14,32),(172,0,52)),3:((70,10,16),(44,8,12),(172,0,0))}
def skin(san): return SKIN[level(san)]
