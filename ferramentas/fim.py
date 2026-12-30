"""Creditos finais (arquivo do setor 0x5e2)."""
from monta import fonte
FIM=[(64,'Produção executiva'),(32,'Akihiko Uto'),(64,'Planejamento'),(32,'Sho Yokoyama'),(64,'Roteiro'),(32,'Yuri'),
(64,'Programação'),(32,'Takashi Yamashita'),(32,'Takeaki Shono'),(64,'Design'),(32,'Sho Yokoyama'),(32,'Kenji Yamamoto'),(32,'Jun Mashino'),
(64,'Design adicional'),(32,'Masayuki Taguchi'),(32,'Hideyuki Furuhashi'),(32,'Masaru Fujinami'),(32,'Hiroshi Sato'),(32,'Akiko Nagayama'),
(64,'Som'),(32,'Tatsuya Watanabe'),(32,'Katsuya Yoneda'),(32,'Yasushi Wada'),
(64,'Elenco'),(32,'Randy Scott|Toru Furuya'),(48,'Shyldie Patriot e Ray|Mitsuki Yayoi'),(48,'Heckner|Shuichi Ikeda'),(48,'Líder dos Strikers|Yusuke Numata'),(48,'Operadora|Yuko Nagashima'),
(64,'Administração do elenco'),(32,'Yasuaki Sumi'),(64,'Colaboração'),(32,'Aoni Production/Shinjuku Studio'),
(80,'Agradecimentos especiais')]+[(32,n) for n in ('Kazuo Yamana','CHISATO','Hiroshi Shimoji','Kazuo Takahashi','Takeshi Honda','Tomonori Nakamori','Erika Kano','Hiromi Iwata','Yoko Kodama','Kenichi Kimura','Kazuhiko Inoue','Takayuki Yajima','Takayoshi Takahashi','HIROMI','Takashi Sugimoto','Kentaro Yasui','Shigeki Kanno','Hiroaki Watanabe','Shiro Kato','Yoshikatsu Higashino')]+[
(64,'Publicidade e arte da caixa'),(32,'Yuji Kaida'),(64,'Coordenação de produção'),(32,'Masayuki Fukuda'),(128,'Produção'),(32,'Inter State'),(128,'Direitos autorais e vendas'),(32,'NAXAT SOFT')]
def fim(f):
    f=bytearray(f);B=0x4000
    def pt(a,o,n):
        o=bytes.fromhex(o);assert f[a-B:a-B+len(o)]==o,hex(a);f[a-B:a-B+len(n)]=n
    ch=sorted({c for _,t in FIM for c in t if c not in'|/'}|set('EQUIPE'))
    N=dict(zip(ch,fonte(ch,'7x13',13)));H=dict(zip(ch,fonte(ch,'7x13B',13)))
    def linha(t,G):
        w=sum(G[c][0] for c in t);W=(w+31)//32*32;assert w<=248;bm=[0]*16;x=(W-w)//2
        for c in t:
            for r in range(13): bm[r+1]|=G[c][1][r]<<(W-8-x) if W-8-x>=0 else G[c][1][r]>>(x+8-W)
            x+=G[c][0]
        # celulas 16x16, bytes alto/baixo
        return W,[b''.join((bm[r]>>(W-16-cx)&0xffff).to_bytes(2,'big') for r in range(16)) for cx in range(0,W,16)]
    ptr=0x1000;fim_=0x3000;L=[(0,'EQUIPE')]+FIM;recs=[];ms=[];vivos=[]
    for i,(d,t) in enumerate(L):
        cab=i==0 or d>=64
        P=t.replace('/','|').split('|');cel=[];m=[]
        parts=[linha(p,H if cab or ('|' in t and k==0) else N) for k,p in enumerate(P)]
        n=sum(len(c) for _,c in parts);reset=i==0 or ptr+n*64>fim_
        if reset: ptr=0x1000
        a0=ptr
        for k,(W,c) in enumerate(parts):
            y=-8 if len(P)==1 or k==0 else 8
            for j in range(0,len(c),2): m.append((y,-W//2+j*16,ptr//32+j*2,0x180))
            ptr+=len(c)*64;cel+=c
        # nada ainda visivel (320 linhas) pode ser sobrescrito
        vivos=[(q+d,a,b) for q,a,b in vivos if q+d<320]
        assert all(b<=a0 or a>=ptr for _,a,b in vivos),(t,vivos)
        vivos.append((0,a0,ptr));recs.append((d,reset,cel));ms.append(m)
    # o registro n carrega a linha n+1 e mostra a linha n
    o=bytearray();r0=recs[0];o+=bytes([recs[1][0],0x81,0,0x10,len(r0[2])+len(recs[1][2])])+b''.join(r0[2]+recs[1][2])
    for d,rs,c in recs[2:]: o+=bytes([d])+(b'\x81\x00\x10' if rs else b'')+bytes([len(c)])+b''.join(c)
    o+=bytes([1,1])+recs[-1][2][0]+b'\x00\x80'
    # quadros 0x06..0x44
    tab=[];q=6;pos=0x810c
    for i,m in enumerate(ms):
        if q==0x45: q=0x80                       # nao deve acontecer
        assert q<0x80,'faltam quadros'
        tab.append(q);d=bytes([len(m)])+b''.join((v&65535).to_bytes(2,'little') for e in m for v in e)
        assert pos+len(d)<=0x8b0b;f[pos:pos+len(d)]=d;f[0x8000+2*q:0x8002+2*q]=(0xc000+pos-0x8000).to_bytes(2,'little');pos+=len(d);q+=1
    E=0x74a0;T=E+len(o);o+=bytes(tab);assert set(f[E-B:E-B+len(o)])<={0,255} and E+len(o)<0xc000
    f[E-B:E-B+len(o)]=o;print('creditos finais',len(L),'linhas',len(o),'bytes; metasprites ate',hex(pos))
    pt(0x670f,'a9d3',bytes([0xa9,E&255]));pt(0x6714,'a968',bytes([0xa9,E>>8]))
    pt(0x67ff,'bd9368',bytes([0xbd,T&255,T>>8]))
    pt(0x6790,'206b6885f9',bytes.fromhex('a2e0206b689d0028e8d0f7800f'))   # copia 32 bytes ja desenhados
    import subprocess,os
    h=os.path.dirname(os.path.abspath(__file__))
    subprocess.check_call(['ca65',h+'/sombra.s','-o','/tmp/so.o']);open('/tmp/so.cfg','w').write('MEMORY{C:start=$5310,size=$cf0,file="/tmp/so.bin";}SEGMENTS{CODE:load=C,type=ro;}')
    subprocess.check_call(['ld65','-C','/tmp/so.cfg','-o','/tmp/x','/tmp/so.o']);c=open('/tmp/so.bin','rb').read()
    assert set(f[0x1310:0x1310+len(c)])<={0,255};f[0x1310:0x1310+len(c)]=c;pt(0x67c2,'207163',b'\x20\x10\x53')
    return bytes(f)
