"""Um tema de jogo de PC de 2004, do tipo Half-Life 2: placar alaranjado em caixas escuras, janela de menu cinza-esverdeada, textos em maiusculas e minusculas.

Nada aqui e tirado de um jogo: as letras sao do sistema e tudo e desenhado. VIDEO_FUNDO=IMAGEM poe uma foto do proprio jogo no fundo, desfocada e escurecida; sem ela, um ceu de fim de tarde.
Os clipes de um jogo assim sao largos: Molde(..., tela=(1280,720))."""
import neutro as N
from neutro import *
def acha(*L): return next((n for n in L if n in QFontDatabase.families()),N.fam)
N.texto=texto=NOME=acha('Trebuchet MS','Red Hat Text','Noto Sans','Verdana','DejaVu Sans'); N.PX=N.px=PX=px=lambda s: {3:27,4:35,5:42,6:50}.get(s,9*s); PESO=600
N.letra=letra=functools.lru_cache(None)(lambda px,peso=600,qual='',f=N.letra.__wrapped__: f(px,peso,qual)); N.medida=medida=functools.lru_cache(None)(lambda px,peso=600: (QFontMetricsF(letra(px,peso)).horizontalAdvance('0'),QFontMetricsF(letra(px,peso)).ascent(),QFontMetricsF(letra(px,peso)).capHeight()))
MAIUSC=False; Y=N.Y=(255,186,44); AM=(255,176,0); FUNDO=(38,41,37); ESCURO=(28,30,27); CINZA=(120,124,112); CLARO=(168,172,158); SUAVE=(176,180,166); AZUL=(214,212,196); MORNO=(255,214,170); FRIO=(188,192,172); QUENTE=(255,170,110)
THEME=dict(label=(255,186,44),op=(240,150,70),num=(206,150,200),reg=(166,206,120),txt=(232,232,220),com=(140,150,130),sep=(170,172,160))
code=functools.partial(N.code,T=THEME,gut=(112,116,104),hl=AM)
# o placar: letra larga e fina, sem sombra, na cor do visor
VISOR=(255,208,64)
def hw(t,s): return int(QFontMetricsF(letra(11*s,500)).horizontalAdvance(t.upper()))
def hud(p,x,y,t,s=4,col=VISOR,num=VISOR): N.escreve(p,x,y+3*s,t.upper(),11*s,VISOR); return x+hw(t,s)
def cwidth(t,s): return int(QFontMetricsF(letra(13*s)).horizontalAdvance(t))
def big(p,x,y,t,s=4,**k): N.escreve(p,x,y+3*s,t,13*s,W_,s//2)
# o fundo, em quatro horas da tarde: quanto mais o placar cai, mais escuro e vermelho
CEU={0:((96,112,128),(206,178,132)),1:((82,88,110),(196,140,92)),2:((62,56,76),(170,90,58)),3:((36,26,32),(130,44,30))}
@functools.lru_cache(None)
def foto():
    f=os.environ.get('VIDEO_FUNDO','')
    if not f: return None
    im=QImage(f)
    if im.isNull(): sys.exit('Falta a imagem do fundo '+f)
    return im.scaled(320,224,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation).scaled(40,28,Qt.IgnoreAspectRatio,Qt.SmoothTransformation).scaled(1920,1344,Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
def heat(san,f=0):
    a,b=CEU[level(san)]; im=QImage(1920,1344,QImage.Format_RGB32); p=QPainter(im); g=QLinearGradient(0,0,0,1080); g.setColorAt(0,QColor(*a)); g.setColorAt(.72,QColor(*b)); g.setColorAt(1,QColor(*a).darker(170)); p.fillRect(im.rect(),QBrush(g))
    if foto(): p.setOpacity(.8); p.drawImage(0,0,foto()); p.setOpacity(1); p.fillRect(im.rect(),QColor(*a,60))
    p.fillRect(im.rect(),QColor(0,0,0,70)); p.end(); return im
SKIN={0:((58,62,54),(46,49,43),(82,88,74)),1:((62,58,48),(48,45,38),(104,84,48)),2:((62,48,42),(48,38,34),(124,62,38)),3:((56,34,32),(42,27,26),(132,36,28))}
def skin(san): return SKIN[level(san)]
class Estilo:
    """O que o molde desenha de outro jeito neste tema."""
    def moldura(s,p,q):
        p.setRenderHint(QPainter.Antialiasing); p.setPen(Qt.NoPen); p.setBrush(QColor(0,0,0,110)); p.drawRoundedRect(QRectF(48,158,1840,892),10,10); p.setBrush(QColor(*skin(q['san'])[2])); p.drawRoundedRect(QRectF(38,146,1844,896),10,10); p.setBrush(Qt.NoBrush)
        p.setRenderHint(QPainter.Antialiasing,False); p.fillRect(40,196,1840,800,QColor(*FUNDO)); p.fillRect(40,148,1840,48,QColor(*ESCURO))
        for k in range(3): p.fillRect(66,160+k*9,24,3,QColor(*AM))
    def hud(s,p,q,t):
        from molde import hudt, ease, pinta
        v=s.prev(q); a=v['san'] if v else q['san']; b=q['san']; k=ease(t,0,.9 if b>a else .4) if a!=b else 1; e=ease(t,.35,.45) if q['kind']=='abertura' else 1; x=40-int(900*(1-e))
        for nome,valor in ((s.med,str(int(round(a+(b-a)*k)))),(s.tempo,s.data(q,t))):
            w=28+hw(nome,2)+24+hw('8'*len(valor),6)+28; p.setRenderHint(QPainter.Antialiasing); p.setPen(Qt.NoPen); p.setBrush(QColor(0,0,0,120)); p.drawRoundedRect(QRectF(x,24,w,100),14,14); p.setBrush(Qt.NoBrush)
            pinta(p,x+28,76,hudt(nome,2)); pinta(p,x+28+hw(nome,2)+24+hw('8'*len(valor),6)-hw(valor,6),36,hudt(valor,6)); x+=w+24
