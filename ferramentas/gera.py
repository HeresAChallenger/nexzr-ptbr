"""Monta a traducao: python3 gera.py PASTA_DO_JOGO PASTA_DE_SAIDA
A pasta do jogo deve ter os arquivos "NEXZR (Japan) (Track 02).bin" e "(Track 23).bin" originais."""
import sys,os,json,bisect,tempfile
from monta import monta,grava,setor
from textos import INTRO
from menus import menus
from fim import fim
if len(sys.argv)!=3: sys.exit(__doc__)
ent,sai=sys.argv[1:];NOME='NEXZR (Japan) (Track %02d).bin'
if os.path.realpath(ent)==os.path.realpath(sai): sys.exit('A saida precisa ser outra pasta.')
raw={t:open(os.path.join(ent,NOME%t),'rb').read() for t in(2,23)}
def ler(ini,n): return b''.join(raw[2][(224+ini+i)*2352+16:][:2048] for i in range(n))
s=raw[2][(224+0x6a2)*2352:][:2352]
assert setor(s,s[16:2064])==s,'faixa 02 inesperada'
tab=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tempo10.json')))
q=lambda t:bisect.bisect_left(tab,t*75)          # segundos da faixa 17 -> quadro da cena
with tempfile.TemporaryDirectory() as d: intro=monta(10,ler(0x6a2,0x64),INTRO,q,d)
partes=((0x6a2,intro),(0x522,menus(ler(0x522,0x61))),(0x5e2,fim(ler(0x5e2,0x49))))
os.makedirs(sai,exist_ok=True)
for t in(2,23):
    r=raw[t];n=0
    for ini,dados in partes: r,k=grava(r,ini,dados);n+=k
    open(os.path.join(sai,NOME%t),'wb').write(r);print('faixa',t,n,'setores alterados')
