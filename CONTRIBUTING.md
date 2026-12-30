# Como contribuir

## Relatar um erro

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie o jogo, a BIOS nem links para eles**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

Os textos ficam na pasta `ferramentas`:

- `textos.py`: legendas da abertura e da decolagem (início e fim em segundos das faixas 17 e 15 do CD; `|` quebra a linha) e letreiros da equipe
- `menus.py`: tela de título e opções
- `fim.py`: créditos finais

## Gerar as faixas e os patches

Você precisa de Python 3 com Pillow, do ca65/ld65 (pacote `cc65`) e das fontes do X11 6x10, 7x13 e 7x13B (pacote `xfonts-base` no Debian e no Ubuntu).

```sh
cd ferramentas
python3 gera.py "/pasta/do/jogo/original" /pasta/de/saida
python3 bps.py original.bin traduzida.bin novo.bps
```

O programa para com um erro se um texto não couber no espaço. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
