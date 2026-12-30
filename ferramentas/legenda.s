; Motor de legendas para as cenas de Nexzr (HuC6280, ca65)
.setcpu "huc6280"
.include "cfg.inc"          ; HOOK_ORG, INIT_NEXT, CLRMASK (operando do AND no fim da barra)
buf   = $3400               ; 32 colunas x 32 linhas, 1bpp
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
nmd   = $2d0f              ; modo da proxima fala: 0 barra, 1 contorno
md    = $2d10
gr    = $2d11
bh    = $2d12
nx7   = $2d14              ; proxima fala, modo 1: Y(2), celula e quantidade da linha 1, idem linha 2
ax7   = $2d1a              ; idem, da fala na tela
buf2  = $b800              ; contorno (area livre do banco de $a000)
tp    = $60
g     = $62
p1    = $64
p2    = $66
cp    = $68
sr    = $6a
vr    = $6c
ct    = $6e                ; indice na tabela de creditos
cn    = $6f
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
@2:     lda st
        asl a
        tax
        jsr disp
        jsr cred
        ldx #$bb            ; sem legenda: sprites desligados na barra (original)
        lda show
        beq @3
        ldx #$fb
@3:     stx CLRMASK
        lda show
        bne @4
        stz $1a
        bra @5
@4:     jsr pal
        lda #2
        sta $f7
        sei
        st0 #0
        st1 #<SATB
        st2 #>SATB
        st0 #2
        cli
        lda md
        bne @s1
        tia sat,$0002,32
        tia sat+32,$0002,32
        tia sat+64,$0002,32
        tia sat+96,$0002,32
        lda #16
        sta $1a
        bra @5
@s1:    stz $1a
        clx
        jsr linha
        lda ax7
        clc
        adc #16
        sta ax7
        bcc @s2
        inc ax7+1
@s2:    ldx #2
        jsr linha
        lda ax7
        sec
        sbc #16
        sta ax7
        bcs @5
        dec ax7+1
@5:     ldy #$31
        rts
; emite so as celulas com texto; X = 0 (linha 1) ou 2 (linha 2)
linha:  lda ax7+3,x
        beq @f
        sta cnt
        lda ax7+2,x
        tax
@n:     lda ax7
        sta a:$0002
        lda ax7+1
        sta a:$0003
        txa
        and #15
        asl a
        asl a
        asl a
        asl a
        clc
        adc #32
        sta a:$0002
        cla
        rol a
        sta a:$0003
        lda tl,x
        sta a:$0002
        lda th,x
        sta a:$0003
        lda #$89
        sta a:$0002
        st2 #0
        inc $1a
        inx
        dec cnt
        bne @n
@f:     rts
disp:   jmp (jt,x)
jt:     .word s0,s1,s2,s3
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
cel:    lda #2
        sta $f7
        sei
        st0 #0
        lda vr
        sta a:$0002
        lda vr+1
        sta a:$0003
        st0 #2
        cli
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
; 0: carrega a proxima fala e limpa o buffer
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
        sta nmd
        clc
        lda cp
        adc #5
        ldy nmd
        beq @z0
        adc #6
@z0:    pha
        lda cp+1
        adc #0
        sta tp+1
        pla
        sta tp
        ldy #5
@z1:    lda (cp),y          ; 6 bytes extras (so usados no modo 1)
        sta nx7-5,y
        iny
        cpy #11
        bne @z1
        stz buf
        tii buf,buf+1,527
        tii buf+527,buf+528,496
        stz buf2
        tii buf2,buf2+1,527
        tii buf2+527,buf2+528,496
        inc st
@r:     rts
; 1: desenha ate 6 letras por quadro
s1:     lda #6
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
        lda nmd
        beq @fim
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
@fim:   plx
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
; 3: copia para a VRAM, 8 celulas por quadro
s3:     lda #2
        sta $f7
        lda nmd
        beq @m0
        jmp up1
@m0:    lda up
        bne @c
        ldx #11             ; plano 3 sempre ligado: fundo opaco
@f:     sei
        st0 #0
        lda flo,x
        sta a:$0002
        lda fhi,x
        sta a:$0003
        st0 #2
        cli
        ldy #16
@ff:    st1 #$ff
        st2 #$ff
        dey
        bne @ff
        dex
        bpl @f
@c:     lda #8
        sta cnt
@n:     ldx up
        sei
        st0 #0
        lda clo,x
        sta a:$0002
        lda chi,x
        sta a:$0003
        st0 #2
        cli
        txa
        and #15
        lsr a
        lsr a
        ora #>buf
        sta p1+1
        sta p2+1
        txa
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
        cly
        cpx #16
        bcc @t
        ldy #16
@t:     ldx #16
@w:     lda (p2),y
        sta a:$0002
        lda (p1),y
        sta a:$0003
        iny
        dex
        bne @w
        inc up
        dec cnt
        bne @n
fimup:  lda up
        cmp #32
        bne upr
        lda nen
        sta endt
        lda nen+1
        sta endt+1
        lda nmd
        sta md
        tii nx7,ax7,6
        lda #1
        sta show
        stz st
upr:    rts
; modo 1: plano 0 = contorno, plano 1 = letra, planos 2 e 3 = 0
up1:    lda #8
        sta cnt
@n:     ldx up
        sei
        st0 #0
        lda ol,x
        sta a:$0002
        lda oh,x
        sta a:$0003
        st0 #2
        cli
        txa
        and #15
        lsr a
        lsr a
        sta tmp
        ora #>buf2
        sta p1+1
        sta p2+1
        txa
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
        jsr pl16
        lda tmp
        ora #>buf
        sta p1+1
        sta p2+1
        jsr pl16
        ldy #32
@z:     st1 #0
        st2 #0
        dey
        bne @z
        inc up
        dec cnt
        bne @n
        jmp fimup
pl16:   cly
        cpx #16
        bcc @t
        ldy #16
@t:     phx
        ldx #16
@w:     lda (p2),y
        sta a:$0002
        lda (p1),y
        sta a:$0003
        iny
        dex
        bne @w
        plx
        rts
pal:    lda md
        beq pal0
        sei
        lda #$90
        sta $0402
        lda #1
        sta $0403
        tia pl3,$0404,8
        cli
        rts
pal0:   ldx #2
@l:     sei
        lda ctl,x
        sta $0402
        lda #1
        sta $0403
        phx
        txa
        asl a
        tax
        jsr @go
        cli
        plx
        dex
        bpl @l
        rts
@go:    jmp (@j,x)
@j:     .word @a,@b,@d
@a:     tia pl0,$0404,16
        rts
@b:     tia pl1,$0404,16
        rts
@d:     tia pl2,$0404,16
        rts
ctl:    .byte $68,$78,$88
WH = $1ff
pl0:    .word 0,WH,0,WH,0,WH,0,WH
pl1:    .word 0,0,WH,WH,0,0,WH,WH
pl2:    .word 0,0,0,0,WH,WH,WH,WH
pl3:    .word 0,0,0,WH
VB = $a80
sat:
.repeat 16,I
        .word 64+BAR+(I/8)*16, 32+(I .mod 8)*32, (VB/64+2*(I/3))*2, $0180+6+(I .mod 3)
.endrepeat
.include "celulas.inc"
flo:
.repeat 12,I
        .byte <(VB+I*64+48)
.endrepeat
fhi:
.repeat 12,I
        .byte >(VB+I*64+48)
.endrepeat
clo:
.repeat 32,C
        .byte <(VB+((C/2)/3*2+(C .mod 2))*64+((C/2) .mod 3)*16)
.endrepeat
chi:
.repeat 32,C
        .byte >(VB+((C/2)/3*2+(C .mod 2))*64+((C/2) .mod 3)*16)
.endrepeat
code_end:
.export code_end, init, hook
        .segment "DATA"
        .org DATA_ORG
.include "dados.inc"
