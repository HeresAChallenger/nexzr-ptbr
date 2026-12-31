# Notas técnicas

- **Disco:** a faixa 02 tem os dados (o índice 01 começa 224 setores depois do início do arquivo) e a 23 é uma cópia idêntica nas mesmas posições. As duas recebem as mudanças. `monta.py` refaz o EDC/ECC dos setores Mode 1.
- **Arquivos alterados** (setor inicial na faixa 02): `0x522` título, opções e decolagem; `0x5e2` final; `0x6a2` abertura; `0x742` cena antes do último chefe.
- **Cenas:** são roteiros com espera em quadros e um código de operação; o ponteiro fica em `$42/$43`. As vozes são faixas de áudio do CD: 17 abertura, 16 último chefe, 18 final, 15 decolagem. `tempo10.json` (abertura), `tempo15.json` (decolagem) e `tempo16.json` (último chefe) relacionam o quadro da cena com o setor do CD.
- **Legendas (`legenda.s`):** o mesmo motor serve à abertura (código em `$5880`, dados em `$9014`), à decolagem (`$5600` e `$8b44`) e à cena do último chefe (`$5b40` e `$7700`), em áreas vazias dos arquivos. São sprites de 32x16 com contorno, só onde há letra, na parte de baixo da tela.
- **Interrupções de linha:** o jogo muda a rolagem e as cores durante a imagem. Blocos longos de `tii`/`tia` ou `sei` atrasam essas mudanças e fazem a tela tremer, como na beta 1. O motor divide o trabalho em muitos quadros e só grava a paleta no retraço vertical.
- **Limites de sprites:** são 64 na tela e 16 unidades de 16 pontos por linha. No hangar os painéis já usam quase tudo, por isso o texto ali tem uma linha curta. Nas cenas de `TAMPA` a barra preta é feita de sprites do jogo, e a faixa do texto leva fundo preto para não abrir um buraco nela.
- **VRAM (`vram.json`):** padrões livres em cada trecho das cenas, medidos no emulador. `REGRAVA`, em `gera.py`, lista os que o jogo regrava com o mesmo conteúdo, que a medição não vê.
- **Menus (`menus.py`):** mapas de blocos em `0xa000` e `0xa740` do arquivo. Õ, Ç e Í ocupam os blocos `0x1d0` a `0x1d2`.
- **Créditos finais (`fim.py`, `sombra.s`):** lista em `$74a0`, contorno em `$5310`, metasprites `0x06` a `0x44`. As linhas já vão desenhadas, em vez de usar a fonte da BIOS. Cada registro carrega a linha seguinte e mostra a anterior. A VRAM `$1000-$2FFF` funciona como anel, e o programa confere que nenhuma linha visível é sobrescrita.
- **MISSÃO CUMPRIDA (`missao.py`):** cada letra é um sprite de 16x16. Ã, U, R, D e A não existem no original; o programa as desenha e as envia à VRAM quando o cursor aparece.
- **ca65:** use `a:$0002` para acessar o VDC; sem o `a:`, o montador troca por página zero.
