import subprocess,sys,json,os
from PIL import Image,ImageFont,ImageDraw,PcfFontFile
import gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from textos import *
GH=10
def fonte(chars,arq='6x10',GH=10):
    p=PcfFontFile.PcfFontFile(gzip.open('/usr/share/fonts/X11/misc/%s-ISO8859-1.pcf.gz'%arq),'latin1')
    p.save('/tmp/f610.pil');F=ImageFont.load('/tmp/f610.pil');G=[]
    for c in chars:
        im=Image.new('1',(8,GH));ImageDraw.Draw(im).text((0,0),c.encode('latin1'),font=F,fill=1)
        r=[[1 if im.getpixel((x,y)) else 0 for x in range(8)] for y in range(GH)]
        cols=[x for x in range(8) if any(q[x] for q in r)]
        if not cols: G.append((3,[0]*GH));continue
        a,b=cols[0],cols[-1]
        G.append((b-a+2,[sum(q[x]<<(7-(x-a)) for x in range(a,b+1)) for q in r]))
    return G
CAIXAS=[]
PAINEL=(0x390,0x3b0,0x380,0x3a0,0x3c0,0x3e0)     # sprites 32x64 da ultima faixa do painel da nave
def dados(cues,quadro,vram,baixo=1e9):
    """vram(ini,fim,n) devolve n padroes (endereco/64) livres durante a fala"""
    ch=sorted({c for q in cues for c in q[2] if c!='|'});G=dict(zip(ch,fonte(ch)));ix={c:i for i,c in enumerate(ch)}
    o=['cues:'];ant=0
    for s,e,t in cues:
        L=t.split('|');assert len(L)<=2,t
        if s>=baixo:        # cena da nave: escreve nas celulas do painel do jogo (x 64 a 255, linhas 224 a 239)
            assert len(L)==1;w=sum(G[c][0] for c in t)-1;assert w<=157,t;x=145-w//2
            a,z=quadro(s)-1,quadro(e);assert a>=ant-8,t;ant=z;CAIXAS.append((a,z,[(x,1,w)],0))
            o.append(f' .word {a},{z}\n .byte 12,128,32,0\n .byte '+','.join(f'{c},{(q+8+2*(c&1))&255},{(q+8)>>8}' for c in range(4,16) for q in [PAINEL[c//2-2]]))
            o.append(' .byte '+','.join(map(str,[0xfe,x,1]+[ix[c] for c in t]+[255])));continue
        cel=set();b=[];cx=[]
        for l,r in zip(L,[17] if len(L)==1 else [5,17]):
            w=sum(G[c][0] for c in l)-1;assert w<=240,(w,l);x=(256-w)//2;dx=0
            cel|={c+16*(r>=16) for c in range((x-1)//16,(x+w)//16+1)}
            cx.append((x+dx,r,w));b+=[0xfe,x,r]+[ix[c] for c in l]
        dy=3 if s in TAMPA and len(L)==2 else 0     # 3: alinha a faixa com a barra do jogo
        a,z=quadro(s)-5,quadro(e);assert a>=ant-8,t;ant=z
        CAIXAS.append((a,z,[b_ for b_ in cx],dy));cel=sorted({x for c in cel for x in(c&~1,c|1)});
        if s in TAMPA: cel=[c+k for k in sorted({c&16 for c in cel}) for c in range(16)]
        P=vram(a,z,len(cel))
        o.append(f' .word {a},{z}\n .byte {len(cel)},{dy},{32+dx},{255 if s in TAMPA else 0}\n .byte '+','.join(f'{c},{p*2&255},{p*2>>8}' for c,p in zip(cel,P)))
        o.append(' .byte '+','.join(map(str,b+[255])))
    o+=[' .word $ffff','wid: .byte '+','.join(str(G[c][0]) for c in ch)]
    o+=['glo:']+[f' .byte <(gd+{i*GH})' for i in range(len(ch))]+['ghi:']+[f' .byte >(gd+{i*GH})' for i in range(len(ch))]+['gd:']
    o+=[' .byte '+','.join(map(str,G[c][1])) for c in ch]
    o+=['dlo:']+[f' .byte <(gc+{i*(GH+2)})' for i in range(len(ch))]+['dhi:']+[f' .byte >(gc+{i*(GH+2)})' for i in range(len(ch))]+['gc:']
    for c in ch:
        g=[v<<8 for v in G[c][1]];r=[0]*(GH+2)
        for y,v in enumerate(g):
            for k in(0,1,2): r[y+k]|=v|v>>1|v>>2
        assert all(not x&255 for x in r),c
        o.append(' .byte '+','.join(str(x>>8) for x in r))
    return '\n'.join(o)+'\n'
VA,VB2=0x7000,0x7500
def nave(f):
    p=0x8bf3;n=f[p];L=[f[p+1+8*i:p+9+8*i] for i in range(n)]
    I=lambda b:int.from_bytes(b,'little',signed=True)
    r=next(e for e in L if e[4:6]==b'\x90\x03')      # sprite do painel em (192,64)
    y,x=I(r[0:2])+32,I(r[2:4])-32
    novo=b''.join(v.to_bytes(2,'little',signed=True) for v in(y,x))+b'\x30\x03'+b'\x80\x11'
    return f'nave: .byte {n+1}\n'+''.join(' .byte '+','.join(map(str,e))+'\n' for e in L+[novo])
def creditos():
    '''devolve asm: metasprites e celulas de cada letreiro'''
    o=[];T=[];
    for k,(q,L) in enumerate(sorted(CREDITOS.items())):
        base=VA if k%2==0 else VB2;cel=[];ms=[]
        for y,a,b in L:
            G=dict(zip(a+b+' ',fonte(a+b+' ','7x13B',13)));lar=lambda s:sum(G[c][0] for c in s)
            tot=lar(a)+20+lar(b);x=8-tot%16//2;W=(tot+31)//16*16;bm=[[0]*(W+32) for _ in range(16)];x0=x
            for s,xx in((a,x),(b,x+lar(a)+20)):
                for c in s:
                    for r in range(13):
                        for i in range(8):
                            if G[c][1][r]>>(7-i)&1: bm[r+1][xx+i]=1
                    xx+=G[c][0]
            esq=-(tot//2)-x0
            for cx in range(0,W+16,16):
                d=[]
                for r in range(16):
                    v=int(''.join(map(str,bm[r][cx:cx+16])),2);d+=[v&255,v>>8]
                if any(d): ms.append((y,esq+cx,(base+64*len(cel))//32,0x80));cel.append(d)
        assert len(cel)<=20,(q,len(cel))
        o.append(f'mq{q}: .byte {len(ms)}');o+=[f' .word {y&65535},{x&65535},{p},{a}' for y,x,p,a in ms]
        o.append(f'cb{q}:');o+=[' .byte '+','.join(map(str,d)) for d in cel]
        T.append((q,base,len(cel),CRED_QUANDO.get(q,0)))
    for n,f in(('cvl',lambda t:f'<{t[1]}'),('cvh',lambda t:f'>{t[1]}'),('cbl',lambda t:f'<cb{t[0]}'),('cbh',lambda t:f'>cb{t[0]}'),('cnn',lambda t:t[2]),('ctl2',lambda t:t[3]&255),('cth',lambda t:t[3]>>8)):
        o.append(f'{n}: .byte '+','.join(str(f(t)) for t in T)+',255')
    print('celulas',[(t[0],t[2]) for t in T])
    return '\n'.join(o)+'\n'
CENAS={
10:dict(org=0x5880,lim=0x6000,data=0x9014,nxt=0x60b8,mask=0x4fb0,rast=0x4f68,cred=1,fim=0x653f,prox=0x61b4,
  pts=[(0x6067,'20b860','init'),(0x6105,'20c045','vb'),(0x4e5b,'9c684f','vi'),(0x6c4f,'641aa031','hook')]),
8:dict(org=0x5600,lim=0x6000,data=0x8b44,nxt=0x76cf,mask=0x4fd0,rast=0x4f88,cred=0,fim=0,prox=0,
  pts=[(0x603f,'20cf76','init'),(0x7715,'20c045','vb'),(0x4e7b,'9c884f','vi'),(0x773c,'20df62','cena')]),
11:dict(org=0x5b40,lim=0x6000,data=0x7700,nxt=0x60a4,mask=0x4fb0,rast=0x4f68,cred=0,fim=0,prox=0,
  pts=[(0x605f,'20a460','init'),(0x60f1,'20c045','vb'),(0x4e5b,'9c684f','vi'),(0x694a,'641aa031','hook')])}
YTELA=64+206
def monta(n,f,cues,quadro,wd,vram):
    c=CENAS[n];f=bytearray(f);B=0x4000
    open(wd+'/cfg.inc','w').write(f"HOOK_ORG=${c['org']:x}\nINIT_NEXT=${c['nxt']:x}\nCLRMASK=${c['mask']+1:x}\nRASTIDX=${c['rast']:x}\nSATB=$800\nYTELA={YTELA}\nPAL=9\nCRED={c['cred']}\nGH={GH}\nDATA_ORG=${c['data']:x}\nOP8_FIM=${c['fim']:x}\nOP_PROX=${c['prox']:x}\nLENTO={quadro(HANGAR)}\n")
    open(wd+'/dados.inc','w').write(dados(cues,quadro,vram,HANGAR if c['cred'] else 1e9)+(creditos()+nave(f) if c['cred'] else ''))
    open(wd+'/l.cfg','w').write('MEMORY{C:start=0,size=$2000,file="c.bin";D:start=0,size=$4000,file="d.bin";}SEGMENTS{CODE:load=C,type=ro;DATA:load=D,type=rw;}')
    here=os.path.dirname(os.path.abspath(__file__))
    r=subprocess.run(["ca65","-g","-I",wd,"-o",wd+"/l.o","-l",wd+"/l.lst",here+"/legenda.s"],capture_output=True,text=True)
    if r.returncode: sys.exit(r.stderr[:1500])
    subprocess.check_call(['ld65','-C','l.cfg','-m','l.map','-Ln','l.lab','-o','x','l.o'],cwd=wd)
    lab={x.split()[2][1:]:int(x.split()[1],16) for x in open(wd+'/l.lab')}
    C=open(wd+'/c.bin','rb').read();D=open(wd+'/d.bin','rb').read()
    print('cena',n,'codigo',len(C),'dados',len(D),'falas',len(cues))
    assert c['org']+len(C)<=c['lim'] and c['data']+len(D)<=0xb800
    for a,b in((c['org'],C),(c['data'],D)):
        assert all(x in(0,255) for x in f[a-B:a-B+len(b)]),hex(a)
        f[a-B:a-B+len(b)]=b
    def pt(a,orig,new):
        orig=bytes.fromhex(orig);assert f[a-B:a-B+len(orig)]==orig,(hex(a),f[a-B:a-B+4].hex());f[a-B:a-B+len(new)]=new
    w=lambda a:bytes([a&255,a>>8])
    assert f[c['mask']-B:c['mask']-B+2]==b'\x29\xbb'
    for a,o,l in c['pts']: pt(a,o,b'\x20'+w(lab[l])+(b'\xea' if len(o)==8 else b''))
    if c['cred']:
        pt(0x61bc+16,'4663',w(lab['op8']))
        # quadro 0x75 (paineis da nave), copiado com um sprite a mais: quadriculado em x 32, linha 224, que falta no original
        p=f[0x80ea]|f[0x80eb]<<8;assert p==0xcbf3;f[0x80ea:0x80ec]=w(lab['nave'])
        for q in CREDITOS: f[0x8000+q*2:0x8002+q*2]=w(lab[f'mq{q}'])
    return bytes(f)
# ---- Modo 1: EDC/ECC
EDC=[]
for i in range(256):
    x=i
    for _ in range(8): x=(x>>1)^(0xD8018001 if x&1 else 0)
    EDC.append(x)
GF=[0]*256;GB=[0]*256
for i in range(256):
    j=(i<<1)^(0x11d if i&128 else 0);GF[i]=j&255;GB[i^(j&255)]=i
def ecc(d,maj,mnr,mm,inc):
    size=maj*mnr;o=bytearray(maj*2)
    for m in range(maj):
        ix=(m>>1)*mm+(m&1);a=b=0
        for _ in range(mnr):
            t=d[ix];ix+=inc
            if ix>=size:ix-=size
            a^=t;b^=t;a=GF[a]
        a=GB[GF[a]^b];o[m]=a;o[m+maj]=a^b
    return o
def setor(sec,data):
    s=bytearray(sec);s[16:2064]=data;x=0
    for b in s[:2064]: x=(x>>8)^EDC[(x^b)&255]
    s[2064:2068]=x.to_bytes(4,'little');s[2068:2076]=bytes(8)
    s[2076:2248]=ecc(s[12:],86,24,2,86);s[2248:2352]=ecc(s[12:],52,43,86,88)
    return bytes(s)
def grava(raw,first,data):
    raw=bytearray(raw);n=0
    for k in range(0,len(data),2048):
        p=(224+first+k//2048)*2352;b=data[k:k+2048]
        if raw[p+16:p+2064]!=b: raw[p:p+2352]=setor(raw[p:p+2352],b);n+=1
    return bytes(raw),n
