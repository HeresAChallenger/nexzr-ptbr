"""Menus da tela de titulo (arquivo do setor 0x522)."""
T=[["..11.1..","..2.13..",".111111.","13222231","12....12","12....12",".111111.",".222222."],
[".1111111","13222222","12......","12......",".1111111",".2221222","...113..","...22..."],
["....11..","...12...","..111...","..222...","...12...","...12...","..111...","..222..."]]
ACC={'Õ':0x1d0,'Ç':0x1d1,'Í':0x1d2}
def cod(c): return 0x100 if c==' ' else ACC.get(c) or 0x184+ord(c)-65
def tile(t):
    a=[[int(x) if x!='.' else 0 for x in r] for r in t];o=[]
    b=lambda r,k:sum((v>>k&1)<<(7-i) for i,v in enumerate(r))
    for r in a:o+=[b(r,0),b(r,1)]
    return bytes(o)+bytes(16)
def menus(f):
    f=bytearray(f);B=0x4000;w=lambda a:bytes([a&255,a>>8])
    def pt(a,o,n):
        o=bytes.fromhex(o);assert f[a-B:a-B+len(o)]==o,(hex(a),f[a-B:a-B+len(o)].hex());f[a-B:a-B+len(n)]=n
    def bat(off,velho,novo,pal):
        n=max(len(velho),len(novo))
        for i,c in enumerate(velho): assert c==' ' or f[off+2*i:off+2*i+2]==w(cod(c)|pal),(hex(off),velho,i)
        f[off:off+2*n]=b''.join(w(cod(c)|pal) for c in novo.ljust(n))
    # titulo (mapa em 0xa000, 32 colunas) e opcoes (0xa740)
    bat(0xa3d6,'GAME START',' INICIAR  ',(f[0xa3d7]&0xf0)<<8)
    bat(0xa49a,'OPTION','OPÇÕES',(f[0xa49b]&0xf0)<<8)
    bat(0xa81a,'OPTION','OPÇÕES',0x1000)
    for o,v,n in((0xa908,'PLAYER','VIDAS'),(0xaa08,'GAME LEVEL','DIFICULDADE'),(0xab08,'SCREEN MODE','TELA'),(0xac08,'SOUND','SOM'),(0xad08,'START STAGE','FASE INICIAL')):
        bat(o,v,n,(f[o+1]&0xf0)<<8)
    X=0x5540                                  # area vazia
    niv=b''.join(bytes(cod(c)&255 for c in s) for s in(' NORMAL','DIFÍCIL','  CRUEL'))
    acc=b''.join(map(tile,T))
    code=X;dn=X+0x40;da=X+0x60
    # jsr 46f5; sobe 3 tiles em $1d00; desliga a legenda da cena anterior
    leg=b'\x9c\x09\x2d\xa9\xbb\x8d\xd1\x4f'
    c=b'\x20\xf5\x46\x03\x00\x13\x00\x23\x1d\x03\x02\xe3'+w(da)+w(2)+w(len(acc))+leg+b'\x60'
    for a,d in((code,c),(dn,niv),(da,acc),(X+0x56,b'\0\6')):
        assert set(f[a-B:a-B+len(d)])<={0,255};f[a-B:a-B+len(d)]=d
    pt(0x60a1,'20f546',b'\x20'+w(code))
    pt(0x68b4,'13f6',b'\x13\xf5');pt(0x68bf,'a905',b'\xa9\x06');pt(0x68c2,'bdd668',b'\xbd'+w(dn));pt(0x68d3,'00060c',bytes([0,7,14]))
    pt(0x6907,'bdd368',b'\xbd'+w(X+0x56))     # NORMAL/ARCADE usava a mesma tabela da dificuldade
    return bytes(f)
