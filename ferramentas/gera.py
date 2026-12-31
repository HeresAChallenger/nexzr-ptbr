"""Monta a traducao: python3 gera.py PASTA_DO_JOGO PASTA_DE_SAIDA
A pasta do jogo deve ter os arquivos "NEXZR (Japan) (Track 02).bin" e "(Track 23).bin" originais."""
import sys,os,json,bisect,tempfile
from monta import monta,grava,setor
from textos import INTRO,DECOLAGEM,CHEFE
from menus import menus
from fim import fim
from missao import missao
if len(sys.argv)!=3: sys.exit(__doc__)
ent,sai=sys.argv[1:];NOME='NEXZR (Japan) (Track %02d).bin';AQUI=os.path.dirname(os.path.abspath(__file__))
if os.path.realpath(ent)==os.path.realpath(sai): sys.exit('A saida precisa ser outra pasta.')
raw={t:open(os.path.join(ent,NOME%t),'rb').read() for t in(2,23)}
def ler(ini,n): return b''.join(raw[2][(224+ini+i)*2352+16:][:2048] for i in range(n))
s=raw[2][(224+0x6a2)*2352:][:2352]
assert setor(s,s[16:2064])==s,'faixa 02 inesperada'
def js(n): return json.load(open(os.path.join(AQUI,n)))
LIVRE=js('vram.json')
# padroes que o jogo regrava com o mesmo conteudo (nao aparecem em vram.json): primeiro, ultimo, quadro
REGRAVA={10:((0xe0,0xff,5615),(0xe0,0xff,5627)),11:((0x140,0x1bf,3075),)}
def cena(n,cues,arq,tempo):
    tab=js(tempo);q=lambda t:bisect.bisect_left(tab,t*75)     # segundos da faixa de CD -> quadro da cena
    def vram(a,z,k):
        # 0x7000-0x79ff: letreiros da equipe, enviados pelo proprio motor no comeco da abertura
        P=[p for p,i,f in LIVRE[str(n)] if i<=a-3 and f>=z+6 and not(n==10 and a<2700 and 0x1c0<=p<0x1e8) and not 0x38<=p<0x40]     # 0xe00: preto usado pelo jogo
        P=[p for p in P if not any(q<=p<=r and a-3<=t<z+6 for q,r,t in REGRAVA.get(n,()))]
        S=set(P);P=[x for p in P if p%2==0 and p+1 in S for x in(p,p+1)]     # pares, para sprites de 32x16
        assert len(P)>=k,('sem VRAM livre',a,z,k,len(P));return P[:k]
    with tempfile.TemporaryDirectory() as d: return monta(n,arq,cues,q,d,vram)
intro=cena(10,INTRO,ler(0x6a2,0x64),'tempo10.json')
titulo=menus(cena(8,DECOLAGEM,ler(0x522,0x61),'tempo15.json'))
chefe=cena(11,CHEFE,ler(0x742,0x74),'tempo16.json')
import monta as _m
if os.environ.get("CAIXAS"): json.dump(_m.CAIXAS,open(os.environ["CAIXAS"],"w"))
partes=((0x6a2,intro),(0x522,titulo),(0x742,chefe),(0x5e2,missao(fim(ler(0x5e2,0x49)))))
os.makedirs(sai,exist_ok=True)
for t in(2,23):
    r=raw[t];n=0
    for ini,dados in partes: r,k=grava(r,ini,dados);n+=k
    open(os.path.join(sai,NOME%t),'wb').write(r);print('faixa',t,n,'setores alterados')
