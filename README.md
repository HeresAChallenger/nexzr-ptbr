# Nexzr (PC Engine Super CD-ROM²): tradução não oficial para português do Brasil

Tradução de fãs de **Nexzr** (Inter State / Naxat Soft, 1992), com acentos e cedilha. A abertura, que no original é só falada em japonês, ganhou legendas.

> **Status: versão 1.0.1.** Todas as cenas com história, os menus e os créditos finais estão em português. Os avisos falados durante as fases ainda não têm legenda. Se você jogar, [relate o que encontrar](../../issues/new/choose).

![Cenas da abertura e da decolagem com legendas em português](docs/imagens/amostra.png)

## O que foi traduzido

- **Abertura:** legendas nas falas e na narração, e letreiros da equipe
- **Decolagem:** legendas na conversa de Randy com o computador e nos avisos do hangar
- **Antes do último chefe:** legendas em toda a cena
- **Menus:** tela de título e opções
- **Créditos finais:** funções em português e nomes em letras latinas, e "MISSÃO CUMPRIDA" no fim

## O que falta

- Avisos falados durante as fases

STAGE, START e GAME OVER já são em inglês no original e ficaram como estavam.

As vozes continuam em japonês. As falas foram transcritas com reconhecimento de voz e podem ter erros. Vários nomes da equipe estão em kanji e aceitam mais de uma leitura; usamos a mais provável.

**Entende japonês ou conhece bem o jogo?** Veja as [falas para revisar](docs/falas-para-revisar.md). As duas principais são o código da máquina inimiga e o nome da nave destruída, na cena antes do último chefe.

## O que você precisa

Uma cópia feita a partir do seu próprio disco, em `.cue` com uma faixa por arquivo `.bin`. **Este repositório não contém o jogo nem a BIOS**, e pedidos deles serão fechados.

Só duas faixas mudam. A 23 é uma cópia de segurança dos dados que já existe no disco original.

| | Tamanho | SHA-256 |
|---|---|---|
| Faixa 02 original | 6.378.624 bytes | `2c9ec405eace6177c8c42a7f35061c5cbb516dd0d9f2001b9d9288efeb4c88ed` |
| Faixa 02 em português (versão 1.0.1) | 6.378.624 bytes | `b631a2074d27605b635e0b01537811dddd65fe322bc6bde0a28726a41483524e` |
| Faixa 23 original | 6.028.176 bytes | `f1eacc69740e431198f60d0639be406ded6fa59f2accc92eea3fa091d5622fb3` |
| Faixa 23 em português (versão 1.0.1) | 6.028.176 bytes | `52a0fd62b455a23efe33e6110d9d0c77ff3bb22c686264d86bcca20f91113fff` |

O patch não foi feito para a versão Nexzr Special nem para imagens em arquivo único ou `.chd`.

## Como aplicar

1. Faça uma cópia da pasta do jogo **sem tradução** e trabalhe na cópia. Se você já usava outra versão da tradução, comece de novo pelas faixas originais.
2. Baixe [`Nexzr-ptbr-v1.0.1-faixa02.bps`](patch/Nexzr-ptbr-v1.0.1-faixa02.bps) e [`Nexzr-ptbr-v1.0.1-faixa23.bps`](patch/Nexzr-ptbr-v1.0.1-faixa23.bps).
3. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) no navegador ou o Floating IPS (Flips) no computador.
4. Aplique o patch da faixa 02 em `NEXZR (Japan) (Track 02).bin` e o da faixa 23 em `NEXZR (Japan) (Track 23).bin`.
5. Coloque os dois resultados no lugar dos originais, **com os mesmos nomes**, e abra o `.cue` de sempre.

Se o programa avisar que o arquivo não confere, compare o SHA-256 dele com o da tabela.

O jogo é Super CD-ROM² e precisa da System Card 3.0 ou de um console que já a tenha.

## O que já foi conferido

| Parte | PC Engine com Super SD System 3 | MiSTer FPGA | Emulador (Beetle PCE Fast) |
|---|---|---|---|
| Abertura, decolagem e tela de título | Sim | Sim | Sim |
| Fase 1 | Sim, na beta 1 | Sim, na beta 1 | Só o começo |
| Cena antes do último chefe | Sem registro | Sem registro | Sim, indo direto para a cena |
| Tela de opções | Sem registro | Sem registro | Sim |
| Créditos finais | Não | Não | Sim, indo direto para a cena |
| Partida do começo ao fim | Não | Não | Não |

## Encontrou um erro?

[Abra um relato](../../issues/new/choose) se vir erro de português, legenda fora de hora ou travamento. Mande uma foto da tela e diga em que parte do jogo estava. Para propor a correção você mesmo, leia o [CONTRIBUTING.md](CONTRIBUTING.md).

## Créditos e aviso legal

**Projeto e curadoria:** Rafael "Riris" Barbosa ([@HeresAChallenger](https://github.com/HeresAChallenger)).

**Coautoria:** Claude (Anthropic), que fez a maior parte do trabalho técnico e da tradução.

Nexzr pertence aos seus detentores de direitos. Este é um projeto de fãs, gratuito, sem fins comerciais e sem vínculo com a Naxat Soft, a Inter State ou a Kaneko, nem apoio delas.

As ferramentas têm [licença MIT](LICENSE). A licença não cobre o jogo, nem a tradução dos textos dele.
