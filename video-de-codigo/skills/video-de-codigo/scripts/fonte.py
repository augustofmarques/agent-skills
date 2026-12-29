"""A letra dos textos no projeto do Kdenlive: a mesma do tema (letras.py). Quem abrir o projeto precisa te-la instalada."""
import os, shutil
from letras import fam, medida, PX
NOME=fam; PESO=700
px=PX                                                      # o tamanho da letra no Kdenlive
def sobe(s): _,a,k=medida(px(s)); return round(a-k)        # a folga em cima da maiuscula
def guarda(pasta):
    f=os.environ.get('VIDEO_FONTE','')
    if f: shutil.copy2(f,pasta)
