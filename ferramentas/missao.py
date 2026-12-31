"""MISSION COMPLETE -> MISSAO CUMPRIDA, no fim dos creditos (arquivo do setor 0x5e2)."""
import os,subprocess,tempfile
# letras que faltam no original, em 7x7, no mesmo estilo; o til ocupa as linhas de cima
LETRAS={
'Ã':('.##..#.','#..##..','.......','#######','#.....#','#.....#','#.....#','#.#####','#.....#','#.....#'),
'U':('#.....#','#.....#','#.....#','#.....#','#.....#','#.....#','#######'),
'R':('#######','#.....#','#.....#','#.....#','#.#####','#...#..','#....##'),
'D':('######.','#.....#','#.....#','#.....#','#.....#','#.....#','######.'),
'A':('#######','#.....#','#.....#','#.....#','#.#####','#.....#','#.....#')}
VRAM={'Ã':0x360,'U':0x366,'R':0x368,'D':0x36a,'A':0x374}      # N, L, E, T e uma celula livre
QUADRO={'M':0x49,'I':0x4a,'S':0x4b,'O':0x4c,'C':0x4e,'P':0x4f,'Ã':0x4d,'U':0x50,'R':0x51,'D':0x52,'A':0x53}
ORG=0x5400;B=0x4000;META=0x8a00
ASM='''.setcpu "HuC6280"
.org ${org:x}
ini_:   cla
        sta $3234,y             ; instrucoes trocadas pela chamada
        phy
        clx
@c:     stz $f7                 ; $f7 = registrador do VDC, para a interrupcao restaurar
        st0 #0
        lda lo,x
        sta a:$0002
        lda hi,x
        sta a:$0003
        lda #2
        sta $f7
        st0 #2
        lda ini,x
        phx
        pha
        tax
        lda #16                 ; plano 0: sombra
        sta $29
@s:     st1 #0
        lda sombra,x
        sta a:$0003
        inx
        dec $29
        bne @s
        lda #16                 ; plano 1: vazio
@v:     st1 #0
        st2 #0
        dec a
        bne @v
        lda #2                  ; planos 2 e 3: letra
        sta $2a
@p:     plx
        phx
        lda #16
        sta $29
@l:     st1 #0
        lda letra,x
        sta a:$0003
        inx
        dec $29
        bne @l
        dec $2a
        bne @p
        pla
        plx
        inx
        cpx #{n}
        bne @c
        ply
        rts
'''
def missao(f):
    f=bytearray(f)
    def pt(a,o,n):
        o=bytes.fromhex(o);assert f[a-B:a-B+len(o)]==o,(hex(a),f[a-B:a-B+len(o)].hex());f[a-B:a-B+len(n)]=n
    let=[];som=[]
    for c,G in LETRAS.items():
        g=[int(l.replace('#','1').replace('.','0'),2)<<1 for l in G]+[0]*(16-len(G))
        let+=g;som+=[(g[y-1]>>1 if y else 0)&~g[y] for y in range(16)]
    by=lambda n,v:f'{n}: .byte '+','.join(map(str,v))+'\n'
    s=ASM.format(org=ORG,n=len(LETRAS))+by('lo',[VRAM[c]*32&255 for c in LETRAS])+by('hi',[VRAM[c]*32>>8 for c in LETRAS])+by('ini',[i*16 for i in range(len(LETRAS))])+by('letra',let)+by('sombra',som)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/m.s','w').write(s);open(d+'/m.cfg','w').write('MEMORY{C:start=$%x,size=$400,file="%s/m.bin";}SEGMENTS{CODE:load=C,type=ro;}'%(ORG,d))
        subprocess.check_call(['ca65',d+'/m.s','-o',d+'/m.o']);subprocess.check_call(['ld65','-C',d+'/m.cfg','-o',d+'/x',d+'/m.o']);c=open(d+'/m.bin','rb').read()
    assert set(f[ORG-B:ORG-B+len(c)])=={255},'espaco ocupado';f[ORG-B:ORG-B+len(c)]=c
    pt(0x6c55,'62993432',b'\x20'+ORG.to_bytes(2,'little')+b'\xea')
    # os quadros 0 (vazio) e 1 saem de $80a6 para abrir lugar ao ponteiro do quadro 0x53
    ptr=lambda a:(a-0x8000+0xc000).to_bytes(2,'little')
    q=bytes(f[0x80a6:0x80a6+66]);assert f[0x8000:0x8004]==b'\xa6\xc0\xa7\xc0' and q[:2]==b'\0\x08'
    f[META:META+66]=q;f[0x8000:0x8004]=ptr(META)+ptr(META+1)
    m=META+66;f[m:m+9]=b'\x01\0\0\0\0'+VRAM['A'].to_bytes(2,'little')+b'\x80\0';f[0x80a6:0x80a8]=ptr(m)
    a=int.from_bytes(f[0x8000+2*0x4d:0x8002+2*0x4d],'little')-0xc000+0x8000;assert f[a+1:a+3]==b'\0\0';f[a+1:a+3]=b'\xfd\xff'   # sobe o til
    o=bytes.fromhex('2049204a204b204b204a204c404d00204e204c2049204f205020512052ff51');n=bytearray()
    T='MISSÃO CUMPRIDA'
    for i,c in enumerate(T): n+=b'\0' if c==' ' else bytes([0xff if i==len(T)-1 else 0x40 if T[i+1]==' ' else 0x20,QUADRO[c]])
    assert f[0x6cd8-B:0x6cd8-B+len(o)]==o and len(n)<=len(o);f[0x6cd8-B:0x6cd8-B+len(n)]=n
    pt(0x6633,'053002000102 40 00d800',bytes.fromhex('053002000102 44 00d800'))     # uma letra a menos: recentraliza
    return bytes(f)
