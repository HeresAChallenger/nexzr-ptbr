; Motor de legendas para as cenas de Nexzr (HuC6280, ca65)
; Regras para nao atrasar as interrupcoes de linha do jogo: nada de blocos
; longos (tii/tia) nem de "sei" durante a imagem, e paleta so no retraco vertical.
.setcpu "huc6280"
.include "cfg.inc"
buf   = $bc00               ; letras, 32 colunas x 32 linhas, 1bpp (area livre do arquivo; $3400 e usado pela rolagem)
buf2  = $b800               ; contorno
clk   = $2d00
endt  = $2d02
nst   = $2d04
nen   = $2d06
st    = $2d08
show  = $2d09
up    = $2d0a
x0    = $2d0b
row   = $2d0c
tmp   = $2d0d
cnt   = $2d0e
gr    = $2d0f
bh    = $2d10
clr   = $2d11
ncel  = $2d12               ; celulas da proxima fala
acel  = $2d13               ; celulas da fala na tela
ndy   = $2d14               ; deslocamento vertical da proxima fala
ady   = $2d15
ndx   = $2d16               ; posicao horizontal da celula 0
adx   = $2d17
nfl   = $2d18               ; $ff = fundo preto (cenas em que a barra e feita de sprites do jogo)
nl    = $2d20               ; proxima fala: posicao da celula no buffer (32)
nlo   = $2d40               ; padrao (endereco/32), byte baixo
nhi   = $2d60
al    = $2d80               ; idem, da fala na tela
alo   = $2da0
ahi   = $2dc0
tp    = $60
g     = $62
p1    = $64
p2    = $66
cp    = $68
sr    = $6a
vr    = $6c
ct    = $6e
cn    = $6f
.macro MAWR                 ; escolhe o registrador 0 sem desligar interrupcoes
        stz $f7
        st0 #0
.endmacro
.macro VWR
        lda #2
        sta $f7
        st0 #2
.endmacro
        .org HOOK_ORG
init:   stz clk
        tii clk,clk+1,31
        lda #<cues
        sta cp
        lda #>cues
        sta cp+1
        lda #$bb
        sta CLRMASK
        stz ct
        stz cn
        cla
        jmp INIT_NEXT
; logo depois do retraco vertical: paleta das letras
vb:     jsr $45c0
        lda show
        beq @r
        lda #<(256+PAL*16+1)
        sta $0402
        lda #1
        sta $0403
        stz $0404           ; 1 = preto
        stz $0405
        lda #$ff            ; 2 e 3 = branco
        sta $0404
        lda #1
        sta $0405
        lda #$ff
        sta $0404
        lda #1
        sta $0405
@r:     rts
; dentro da interrupcao do retraco: sprites desligados ate a primeira linha da janela
vi:     stz RASTIDX
        lda show
        beq @r
        rmb6 $f3
@r:     rts
hook:   inc clk
        bne @1
        inc clk+1
@1:     lda show
        beq @2
        lda clk+1
        cmp endt+1
        bcc @2
        bne @off
        lda clk
        cmp endt
        bcc @2
@off:   stz show
.if CRED
@2:     ldx #1              ; na cena do desenho da nave cada passo do roteiro dura varios
        lda clk+1           ; quadros: adianta o trabalho para a fala nao atrasar
        cmp #>LENTO
        bcc @v
        bne @m
        lda clk
        cmp #<LENTO
        bcc @v
@m:     ldx #5
@v:     phx
        lda st
        asl a
        tax
        jsr disp
        plx
        dex
        bne @v
.else
@2:     lda st
        asl a
        tax
        jsr disp
.endif
.if CRED
        jsr cred
.endif
        ldx #$bb            ; sem legenda: sprites desligados na barra (original)
        lda show
        beq @3
        ldx #$fb
@3:     stx CLRMASK
        stz $1a
        lda show
        beq @5
        MAWR
        st1 #<SATB
        st2 #>SATB
        VWR
        clx
@n:     lda al,x
        cmp #16
        lda #<YTELA
        bcc @y
        lda #<(YTELA+16)
@y:     clc
        adc ady
        sta a:$0002
        st2 #>YTELA
        lda al,x
        and #15
        asl a
        asl a
        asl a
        asl a
        clc
        adc adx
        sta a:$0002
        cla
        rol a
        sta a:$0003
        lda alo,x
        sta a:$0002
        lda ahi,x
        sta a:$0003
        st1 #($80|PAL)
        st2 #1              ; 32x16: duas celulas por sprite
        inc $1a
        inx
        inx
        cpx acel
        bne @n
@5:     ldy #$31
        rts
; cena da decolagem: substitui "jsr $62df" (escolhe o banco e monta os sprites)
cena:   lda #4
        clc
        adc $00
        tam #$40
        jsr hook
        jmp $62ea
disp:   jmp (jt,x)
jt:     .word s0,s0b,s1,s2,s3
; 0: carrega a proxima fala
s0:     ldy #1
        lda (cp),y
        cmp #$ff
        beq @r
        sta nst+1
        lda (cp)
        sta nst
        iny
        lda (cp),y
        sta nen
        iny
        lda (cp),y
        sta nen+1
        iny
        lda (cp),y
        sta ncel
        iny
        lda (cp),y
        sta ndy
        iny
        lda (cp),y
        sta ndx
        iny
        lda (cp),y
        sta nfl
        iny
        clx
@c:     lda (cp),y          ; por celula: posicao, padrao (2 bytes)
        sta nl,x
        iny
        lda (cp),y
        sta nlo,x
        iny
        lda (cp),y
        sta nhi,x
        iny
        inx
        cpx ncel
        bne @c
        tya
        clc
        adc cp
        sta tp
        lda cp+1
        adc #0
        sta tp+1
        stz clr
        inc st
@r:     rts
; limpa os buffers em 8 quadros
s0b:    ldx clr
        ldy #32
@z:     stz buf,x
        stz buf+$100,x
        stz buf+$200,x
        stz buf+$300,x
        lda nfl
        sta buf2,x
        sta buf2+$100,x
        sta buf2+$200,x
        sta buf2+$300,x
        inx
        dey
        bne @z
        stx clr
        cpx #0
        bne @r
        inc st
@r:     rts
; 1: desenha ate 3 letras por quadro
s1:     lda #3
        sta cnt
@l:     jsr nxt
        cmp #$fe
        bcc @ch
        beq @nl
        lda tp
        sta cp
        lda tp+1
        sta cp+1
        inc st
        rts
@nl:    jsr nxt
        sta x0
        jsr nxt
        sta row
        bra @l
@ch:    jsr glyph
        dec cnt
        bne @l
        rts
nxt:    lda (tp)
        inc tp
        bne @1
        inc tp+1
@1:     rts
glyph:  tax
        lda glo,x
        sta g
        lda ghi,x
        sta g+1
        phx
        lda #GH-1
        sta gr
        lda #>buf
        sta bh
        jsr gl
        plx
        phx
        lda dlo,x
        sta g
        lda dhi,x
        sta g+1
        lda #GH+1
        sta gr
        lda #>buf2
        sta bh
        dec x0
        dec row
        jsr gl
        inc x0
        inc row
        plx
        lda wid,x
        clc
        adc x0
        sta x0
        rts
gl:
        lda x0
        and #$38
        asl a
        asl a
        ora row
        sta p1
        clc
        adc #32
        sta p2
        lda x0
        rol a               ; preserva carry de p2 em bit0
        ror a
        php
        lda x0
        lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        ora bh
        sta p1+1
        plp
        adc #0
        sta p2+1
        ldy gr
@r:     stz tmp
        lda x0
        and #7
        tax
        lda (g),y
        cpx #0
        beq @w
@s:     lsr a
        ror tmp
        dex
        bne @s
@w:     ora (p1),y
        sta (p1),y
        lda tmp
        ora (p2),y
        sta (p2),y
        dey
        bpl @r
        rts
; 2: espera a hora
s2:     lda clk+1
        cmp nst+1
        bcc @r
        bne @g
        lda clk
        cmp nst
        bcc @r
@g:     stz show
        stz up
        inc st
@r:     rts
; 3: copia para a VRAM, 3 celulas por quadro. plano 0 = contorno, 1 = letra
s3:     lda #3
        sta cnt
@n:     ldx up
        lda nlo,x
        sta tmp
        lda nhi,x
        lsr a
        ror tmp
        lsr a
        ror tmp
        lsr a
        ror tmp             ; tmp = byte alto do endereco
        MAWR
        lda nlo,x
        asl a
        asl a
        asl a
        asl a
        asl a
        sta a:$0002
        lda tmp
        sta a:$0003
        VWR
.if CRED
        lda ndy
        bmi @pn
.endif
        lda nl,x
        pha
        and #15
        lsr a
        lsr a
        sta tmp
        pla
        pha
        and #3
        asl a
        asl a
        asl a
        asl a
        asl a
        asl a
        sta p1
        ora #32
        sta p2
        pla
        and #16
        sta gr
        lda tmp
        ora #>buf2
        jsr pl16
        lda tmp
        ora #>buf
        jsr pl16
        ldy #32
@z:     st1 #0
        st2 #0
        dey
        bne @z
        bra @pr
.if CRED
@pn:    jsr painel
.endif
@pr:    inc up
        lda up
        cmp ncel
        beq @fim
        dec cnt
        beq @r3
        jmp @n
@r3:    rts
@fim:   lda nen
        sta endt
        lda nen+1
        sta endt+1
        lda ndy
        sta ady
        lda ndx
        sta adx
        ldx ncel
        stx acel
@k:     dex
        lda nl,x
        sta al,x
        lda nlo,x
        sta alo,x
        lda nhi,x
        sta ahi,x
        cpx #0
        bne @k
        lda #1
.if CRED
        bit ndy             ; fala dentro do painel: nenhum sprite nosso
        bpl @sh
        cla
@sh:
.endif
        sta show
        stz st
        rts
.if CRED
; cena da nave: a fala e desenhada na propria celula do painel do jogo.
; cores do jogo: 1 = fundo, 2 = linha do quadriculado, 12 = preto, 15 = branco
painel: lda nl,x
        pha
        lsr a
        lsr a
        ora #>buf
        sta p1+1
        eor #>(buf ^ buf2)
        sta p2+1
        pla
        and #3
        asl a
        asl a
        asl a
        asl a
        asl a
        asl a
        sta p1
        sta p2
        ldx #0              ; planos 0 e 1: (quadriculado fora do contorno) + letra
@p:     cly
@w:     tya
        and #7
        beq @li
        lda qm,x
        bra @g
@li:    lda ql,x
@g:     sta tmp
        smb5 p1
        smb5 p2
        jsr pbyte
        sta a:$0002
        rmb5 p1
        rmb5 p2
        jsr pbyte
        sta a:$0003
        iny
        cpy #16
        bne @w
        inx
        cpx #2
        bne @p
@q:     cly                 ; planos 2 e 3: contorno e letra
@v:     smb5 p2
        lda (p2),y
        sta a:$0002
        rmb5 p2
        lda (p2),y
        sta a:$0003
        iny
        cpy #16
        bne @v
        inx
        cpx #4
        bne @q
        rts
pbyte:  lda (p2),y
        eor #$ff
        and tmp
        ora (p1),y
        rts
qm:     .byte $fe,$01
ql:     .byte $00,$ff
.endif
pl16:   sta p1+1
        sta p2+1
        ldy gr
        ldx #16
@w:     lda (p2),y
        sta a:$0002
        lda (p1),y
        sta a:$0003
        iny
        dex
        bne @w
        rts
.if CRED
;---- creditos: letreiros prontos (1bpp, 32 bytes por celula 16x16)
; op 8 do roteiro (fonte da BIOS): sobe os dois primeiros letreiros
op8:    jsr cprep
        jsr cgo
        jsr cprep
        jsr cgo
        lda #<OP8_FIM
        sta $42
        lda #>OP8_FIM
        sta $43
        jmp OP_PROX
cgo:    jsr cel
        dec cn
        bne cgo
        rts
cprep:  ldx ct
        lda cvl,x
        sta vr
        lda cvh,x
        sta vr+1
        lda cbl,x
        sta sr
        lda cbh,x
        sta sr+1
        lda cnn,x
        sta cn
        inc ct
        rts
cred:   lda cn
        bne @u
        ldx ct
        lda cth,x
        cmp clk+1
        bne @r
        lda ctl2,x
        cmp clk
        bne @r
        jmp cprep
@u:     lda #3
        sta cnt
@n:     jsr cel
        dec cn
        beq @r
        dec cnt
        bne @n
@r:     rts
cel:    MAWR
        lda vr
        sta a:$0002
        lda vr+1
        sta a:$0003
        VWR
        ldx #4
@p:     cly
@w:     lda (sr),y
        sta a:$0002
        iny
        lda (sr),y
        sta a:$0003
        iny
        cpy #32
        bne @w
        dex
        bne @p
        clc
        lda vr
        adc #64
        sta vr
        bcc @1
        inc vr+1
        clc
@1:     lda sr
        adc #32
        sta sr
        bcc @2
        inc sr+1
@2:     rts
.endif
code_end:
.export code_end, init, hook, vb, vi
        .segment "DATA"
        .org DATA_ORG
.include "dados.inc"
