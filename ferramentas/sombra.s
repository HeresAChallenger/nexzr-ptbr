; contorno preto nas letras dos creditos finais (plano 2 = cor 4)
.setcpu "HuC6280"
.org $5310
S=$28e0
T=$2882
 ldx #0
p0: lda S+1,x
 sta a:$0002
 lda S,x
 sta a:$0003
 inx
 inx
 cpx #32
 bne p0
 ldx #16
lz: stz a:$0002
 stz a:$0003
 dex
 bne lz
 stz T-2
 stz T-1
 stz T+32
 stz T+33
 ldx #0
d: lda S+1,x
 asl a
 sta T+1,x
 lda S,x
 rol a
 sta T,x
 lda S,x
 lsr a
 ora T,x
 ora S,x
 sta T,x
 lda S+1,x
 ror a
 ora T+1,x
 ora S+1,x
 sta T+1,x
 inx
 inx
 cpx #32
 bne d
 ldx #0
o: lda S+1,x
 eor #$ff
 sta $f8
 lda T-1,x
 ora T+1,x
 ora T+3,x
 and $f8
 sta a:$0002
 lda S,x
 eor #$ff
 sta $f8
 lda T-2,x
 ora T,x
 ora T+2,x
 and $f8
 sta a:$0003
 inx
 inx
 cpx #32
 bne o
 rts
