"""O modelo de um roteiro: um exemplo pequeno, com partes de varios tipos, para copiar com `video.py novo NOME`.

Cada texto esta nas duas linguas, L(ingles, portugues). As partes e os ajustes estao no comeco de molde.py. O que trocar: TROQUE."""
import os, sys; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(AQUI))
PT='pt' in sys.argv[1:2]
if PT: del sys.argv[1]
L=lambda en,pt:pt if PT else en
PASTA=os.environ.get('VIDEO_PASTA','')            # TROQUE: a pasta do video, com clipes/, musica/ e vozes-en/, vozes-pt/
os.environ.setdefault('VIDEO_CODIGO',AQUI)        # TROQUE: a pasta do codigo mostrado; src e relativo a ela
os.environ.setdefault('VIDEO_VOZES',os.path.join(PASTA,'vozes-'+L('en','pt')))
from molde import *
E=L('ORIGINAL IN ENGLISH','TRADUZIDO DO INGLÊS'); T=('EXEMPLO',['exemplo.c'])
P=[
 # a abertura digitada: textos, pausas em segundos, e um numero negativo para apagar tantas letras
 dict(kind='abertura',aba='VIDEO.TXT',bar=L('AN EXAMPLE','UM EXEMPLO'),san=100,date='2026-01-10',teclado=-5.,numero=2,frase=L('REAL COMMENTS','COMENTÁRIOS REAIS'),linhas=[L('FROM ONE SMALL PROGRAM','DE UM PROGRAMA PEQUENO')],
  teclas=['# ',L('a boring','um exemplo chato'),.4,-6 if not PT else -5,.1,L('short example','curto'),.1,'\n',L('# for the next videos','# para os próximos vídeos')]),
 # uma cena: voz, arquivo, linha, placar, data, o que diz, o contexto, clipe ('' = sem clipe), quadro do clipe, a barra, a lingua, a lista de arquivos
 cena('espera','exemplo.c',8,70,'2026-01-10',L('do not ask why 80','não pergunte por que 80'),L('The number was found by trying.','O número foi achado tentando.'),'',0,'EXEMPLO.C',E,T),
 cena('volta','exemplo.c',14,25,'2026-02-02',L('this can never happen','isto nunca pode acontecer'),L('It happened two weeks later.','Aconteceu duas semanas depois.'),'',0,'EXEMPLO.C',E,T),
 dict(kind='historico',aba=L('HISTORY','HISTÓRICO'),title=L('WHAT CAME NEXT','O QUE VEIO DEPOIS'),bar=L('AN EXAMPLE','UM EXEMPLO'),san=25,date='2026-02-02',dur=5,
  rows=[h('2026-02-02',L('The comment is written','O comentário é escrito'),.5),h('2026-02-16',L('It happens','Acontece'),2)]),
 dict(kind='contagem',l1=L('PART 1','PARTE 1'),l2=L('COMPLETE','COMPLETA'),rows=[(L('COMMENTS','COMENTÁRIOS'),2),(L('DAYS','DIAS'),37),(L('PATIENCE','PACIÊNCIA'),25)],san=25,date='2026-02-16',dur=5),
 dict(kind='creditos',aba='VIDEO.TXT',bar=L('AN EXAMPLE','UM EXEMPLO'),san=100,date='2026-02-16',dur=5,text=[L('# made with video-de-codigo','# feito com video-de-codigo'),L('# synthetic voice','# voz sintética')])]
MUSICA=[]  # TROQUE: dict(f=arquivo, de=primeira parte, ate=ultima parte, some=segundos para sumir)
SONS=[]    # dict(f=arquivo, de=parte, t=segundos depois do comeco dela, corta=segundos a pular no comeco, db=volume)
if __name__=='__main__': main(Molde(P,os.path.join(PASTA,'clipes'),medidor=L('PATIENCE','PACIÊNCIA'),tempo=L('DATE','DATA'),linha=L('LINE','LINHA'),musica=MUSICA,sons=SONS,vozes=os.path.isdir(os.environ['VIDEO_VOZES']) and os.environ['VIDEO_VOZES'],canal=L('YOUR CHANNEL','SEU CANAL')))
