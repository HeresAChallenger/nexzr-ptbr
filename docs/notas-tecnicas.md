# Notas técnicas

- **Disco:** a faixa 02 tem os dados (o índice 01 começa 224 setores depois do início do arquivo) e a 23 é uma cópia idêntica nas mesmas posições. As duas recebem as mudanças. `monta.py` refaz o EDC/ECC dos setores Mode 1.
- **Arquivos alterados** (setor inicial na faixa 02): `0x522` título, opções e decolagem; `0x5e2` final; `0x6a2` abertura. A cena do último chefe está em `0x742` e ainda não foi mexida.
- **Cenas:** são roteiros com espera em quadros e um código de operação; o ponteiro fica em `$42/$43`. As vozes são faixas de áudio do CD: 17 abertura, 16 último chefe, 18 final, 15 decolagem. `tempo10.json` relaciona o quadro da cena com o setor do CD.
- **Legendas (`legenda.s`):** código em `$5880`, textos e fonte em `$9014`, áreas vazias do próprio arquivo. Nas cenas com barra preta, 16 sprites de 32x16 na linha 208. Na narração, letras com contorno, sem tarja.
- **Menus (`menus.py`):** mapas de blocos em `0xa000` e `0xa740` do arquivo. Õ, Ç e Í ocupam os blocos `0x1d0` a `0x1d2`.
- **Créditos finais (`fim.py`, `sombra.s`):** lista em `$74a0`, contorno em `$5310`, metasprites `0x06` a `0x44`. As linhas já vão desenhadas, em vez de usar a fonte da BIOS. Cada registro carrega a linha seguinte e mostra a anterior. A VRAM `$1000-$2FFF` funciona como anel, e o programa confere que nenhuma linha visível é sobrescrita.
- **ca65:** use `a:$0002` para acessar o VDC; sem o `a:`, o montador troca por página zero.
