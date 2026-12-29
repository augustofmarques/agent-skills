"""As falas do video, com a direcao de cada uma (ajustes: vozes.py). python3 modelo_falas.py PASTA escreve um .json por lingua.
Um trecho e uma frase inteira, em grafia normal: letras repetidas embolam a voz, e dividir demais deixa pausado. A abertura nao tem voz."""
import json, sys
o=lambda base={},**k:{**base,**k}
N=o(vel=1.06,pausa=.12); GRITO=o(vel=1.05,tom=2.5,var=1.3,forca=2.5,pausa=.05)   # a narracao e o grito
EN={'espera':[('Do not ask why eighty.',o(tom=-.5,var=1.2,fim=-2))],'volta':[('This can never happen!',GRITO)]}
PT={'espera':[('Não pergunte por que oitenta.',o(tom=-.5,var=1.2,fim=-2))],'volta':[('Isto nunca pode acontecer!',GRITO)]}
if __name__=='__main__':
    for n,F,v,l in (('en',EN,'bm_george','en-gb'),('pt',PT,'pm_alex','pt-br')): json.dump([dict(id=i,voz=v,lingua=l,trechos=t) for i,t in F.items()],open('%s/falas-%s.json'%(sys.argv[1],n),'w'),ensure_ascii=False)
