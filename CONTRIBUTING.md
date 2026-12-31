# Como contribuir

## Relatar um erro

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie o jogo, a BIOS nem links para eles**, em relatos ou em pull requests. Capturas de tela podem.

## Ajudar com o japonês

Algumas falas ficaram em dúvida. Elas estão em [falas para revisar](docs/falas-para-revisar.md).

## Corrigir um texto

Os textos ficam na pasta `ferramentas`:

- `textos.py`: legendas da abertura, da decolagem e da cena antes do último chefe (início e fim em segundos das faixas 17, 15 e 16 do CD; `|` quebra a linha) e letreiros da equipe
- `menus.py`: tela de título e opções
- `fim.py`: créditos finais
- `missao.py`: "MISSÃO CUMPRIDA"

## Gerar as faixas e os patches

Você precisa de Python 3 com Pillow, do ca65/ld65 (pacote `cc65`) e das fontes do X11 6x10, 7x13 e 7x13B (pacote `xfonts-base` no Debian e no Ubuntu).

```sh
cd ferramentas
python3 gera.py "/pasta/do/jogo/original" /pasta/de/saida
python3 bps.py original.bin traduzida.bin novo.bps
```

O programa para com um erro se um texto não couber no espaço. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
