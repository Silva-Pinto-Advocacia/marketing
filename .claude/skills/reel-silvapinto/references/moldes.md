# Biblioteca de moldes (vídeo narrado, sem gravação)

Anúncio ou reel **sem o Casil na câmera**: a voz dele (clone CASIL no ElevenLabs) narra um roteiro e a tela
é toda motion graphics (números, datas, documento, brasão), no padrão do escritório. Cada **molde** é uma
composição pronta, que recebe o roteiro de um assunto novo e sai com o mesmo acabamento.

**Origem (10/12/2026).** O primeiro molde é o anúncio da PC PR sobre os candidatos que voltaram ao concurso
por ordem judicial. O dono aprovou em 10/12/2026 ("Eu gostei bastante desse vídeo") e pediu "uma biblioteca
de moldes e sortear aleatoriamente": cada vídeo novo sai de um molde sorteado, para os anúncios não ficarem
todos iguais.

## Quando usar

- "Faz um vídeo narrado", "anúncio sem gravação", "com a minha voz", "motion", "igual ao da PC PR".
- Notícia com números e datas oficiais (convocação, retorno por decisão judicial, resultado, prazo) que precisa
  sair rápido, sem esperar gravação.

Com gravação dele, o fluxo continua o do `SKILL.md` (reel editado). O clone em vídeo do HeyGen também continua
valendo quando ele quiser aparecer.

## Estrutura

```
moldes/
  temas.json                   # cores por órgão (PMERJ, PCPR, PCERJ, CBMERJ, TJRJ, PRF, PF, padrao), comuns a todos os moldes
  plantao_noticia_v1/          # segundo molde: plantão de telejornal (aprovado em 10/12/2026)
  dados_judiciais_v1/          # um molde = uma pasta
    molde.json                 # manifesto: id, nome, descrição, tipos_de_cena, formatos, aprovado_em...
    index.html                 # a composição (HTML/CSS/JS), toda guiada pelo roteiro
    exemplo/roteiro.json       # roteiro de exemplo (o anúncio da PC PR aprovado)
    exemplo/brasao_pcpr.png    # brasão usado pelo exemplo
scripts/narrado/
  fazer_narrado.py             # o comando único (narração, som, render, mixagem, folha)
  render.js                    # Playwright: eventos, prévia e vídeo (quadros divididos entre Chromiums)
  som.py                       # whoosh, impactos e tiques nos tempos que a página informa
```

A logo, as fontes e os ícones vêm de `assets/` da skill (não são copiados para o molde). O que é do assunto
(textos, números, datas, órgão, brasão, ordem das cenas, frases cinéticas) vem só do `roteiro.json`. O que é fixo
fica no molde: logo oficial (`assets/brand/logo_lockup.png`) no canto e no cartão final, WhatsApp (21)
99399-6262 / wa.me/5521993996262 e o aviso "OAB/RJ 189.781 · Conteúdo informativo (Provimento 205/2021 do
CFOAB)".

## O roteiro.json

```json
{
  "id": "pcpr_retornos_judiciais_2026-12-10",
  "titulo": "Eliminado da PC PR? A Justiça já está devolvendo candidatos ao concurso",
  "orgao": {"sigla": "PC PR", "nome": "Polícia Civil do Paraná", "brasao": "brasao_pcpr.png"},
  "fontes": ["a publicação oficial de onde saiu cada número e data"],
  "cenas": [ {"tipo": "gancho_carimbo", "fala": "Foi eliminado da Polícia Civil do Paraná? Presta atenção.", ...}, ... ]
}
```

- `fala` de cada cena é o que a voz lê. A narração é **uma** chamada com as falas juntas; os timestamps por
  caractere do ElevenLabs dão o tempo de cada palavra e cada palavra fica na cena da fala de onde veio. A cena
  começa 0,22 s antes da sua primeira palavra.
- `orgao.brasao` é relativo à pasta do roteiro (PNG com fundo transparente, ver `pipeline.md`, "Logo do órgão").
- `orgao.sigla` também escolhe o **tema de cor** (ver "Cores por órgão" abaixo); `"orgao": "PMERJ"` (só a
  sigla) também vale, mas aí não há brasão. `tema` (opcional) força outro tema ou acerta cores.
- `voz` (opcional) sobrepõe a do molde: `voice_id`, `model_id`, `speed`, `stability`, `similarity_boost`.
- `fontes` não aparece no vídeo: registra de onde vieram os fatos (regra abaixo).

**Âncoras.** Todo campo `em`/`*_em` é uma palavra da fala daquela cena: `"oito"`, `"ao#1"` (2ª ocorrência),
`"2+0.42"` ou `"polícia-0.05"` (deslocamento em segundos). Acento e pontuação não importam. Âncora que não está
na fala para o render com a cena e a palavra.

**Frases cinéticas** (`titulo`, `frase`, `manchete`...): lista de linhas, cada linha uma lista de palavras
`{"t": "PC PR?", "em": "paraná", "cor": "ouro", "fx": "bate", "escala": 2.6, "giro": -6}`.
`cor`: `branco` (padrão), `ouro`, `vermelho`, `cinza` (`ouro` = a cor de destaque do tema e `vermelho` = a de
alerta: na PMERJ saem azul-claro e âmbar). `fx`: `sobe` (padrão; `dy` = distância), `bate` (entra grande e
assenta; `escala`, `giro`) ou `alarme` (treme e ganha um impacto na cor de alerta). Uma linha também pode ser
`{"tam": 140, "mt": -20, "palavras": [...]}`. Texto maior que o espaço encolhe sozinho.

### Tipos de cena do `dados_judiciais_v1`

| tipo | campos | uso |
|---|---|---|
| `gancho_carimbo` | `carimbo` {texto, em, racha_em, abre_em}, `titulo` (2 linhas), `selo` {texto, em} | a dor na abertura: brasão grande, carimbo vermelho que bate e racha |
| `data_contador` | `kicker` {texto}, `calendario` {mes, de, ate, em}, `contador` {valor, em, rotulo, rotulo_em, bonecos}, `frase`, `martelo` {inicio_em, em, frase} | "ontem, 9 de dezembro, oito candidatos..." |
| `cartoes_numeros` | `documento` {titulo, marca_em}, `cartoes` (1 ou 2) [{numero, rotulo, etiqueta, em, rotulo_em, seta_em, etiqueta_em}] | números por cargo/etapa sobre o comunicado |
| `documento_marcatexto` | `documento` {titulo, marca_em, linha}, `frase` | o documento em destaque com marca-texto |
| `linha_do_tempo` | `frase`, `linha_em`, `marcos` [{data, valor, em}], `total` {valor, de_em, em, frase} | datas com valores e o total que explode |
| `total_explosao` | `frase_topo`, `total` {valor, de_em, em}, `frase` | só o número grande |
| `comparacao_espera` | `manchete`, `esteira` {em, chega_em, destino}, `divide_em`, `esquerda` {titulo, em, trava_em, para_em, rotulo}, `direita` {titulo, em, titulo_em} | quem espera a banca x quem recupera a vaga |
| `contagem_regressiva` | `kicker` {texto, em}, `data` {dia, mes, de_em, em}, `risca_em`, `frase` | prazo: dias riscados até a data |
| `cartao_final` | `frase`, `logo_em`, `linha_em`, `botao_em`, `link_em` | **obrigatório e por último**: logo, WhatsApp e aviso da OAB |

Toda cena aceita `entrada` (`zoom`, `whip`, `whipUp`, `glitch`) e `vermelho` (0 a 1, a força do tom de clima do
fundo, que é a cor `secundaria` do tema: vermelho na PC PR, azul royal na PMERJ).
O exemplo completo, com todos os campos, é `moldes/dados_judiciais_v1/exemplo/roteiro.json`.

### Tipos de cena do `plantao_noticia_v1`

Look de plantão de telejornal: vinheta de abertura em tela cheia (faixas que cruzam, PLANTÃO que bate, barra URGENTE
piscando), selo fixo "URGENTE · PLANTÃO" (o dono trocou o "AO VIVO" por "URGENTE" em 10/12/2026: o vídeo não é ao vivo) com relógio e a data, letreiro embaixo com os itens do dia e "ÚLTIMA HORA"
piscando, estúdio com grade em perspectiva e riscos de luz, transições em faixa diagonal ou persiana. Nenhuma marca
de emissora: o nome é do escritório ("PLANTÃO · SILVA PINTO"); a página de jornal leva "ilustração" e linhas genéricas.

Campos da raiz que ele usa (o outro molde ignora): `data` (`"2026-12-10"`, vai para o selo, a vinheta e a página),
`letreiro` (lista de frases curtas do dia, com os números oficiais) e `tema` (cores, abaixo). `orgao.local` é opcional
(aparece com um alfinete no cartão do órgão).

| tipo | campos | uso |
|---|---|---|
| `abertura_plantao` | `banner` {texto}, `manchete` (linhas em tarjas, digitadas), `selo` {texto, em}, `cartao_em` | cartão do órgão (brasão, sigla, nome, local) e a pergunta da dor |
| `manchete_digitada` | `chapeu` {texto, em}, `data` {dia, mes, em, rotulo}, `contador` {valor, em, rotulo, rotulo_em}, `manchete`, `rodape` {frase} | data em placas (split-flap), contador e manchete datilografada |
| `painel_numeros` | `titulo` {texto}, `total` {valor, em, de_em, rotulo, rotulo_em}, `manchete`, `paineis` (1 a 3) [{numero, rotulo, etiqueta, em, rotulo_em, etiqueta_em}] | painéis de notícia com número, régua e etiqueta |
| `pagina_diario_marcatexto` | `pagina` {titulo, subtitulo, selo, marcas [{em, linha, nota}]}, `frase` | página de jornal (ilustração) que rola e aproxima, marca-texto e nota em cada marca |
| `letreiro_destaque` | `antes` (frase riscada), `risca_em`, `faixa` {texto}, `depois`, `numero` {valor, de_em, em, rotulo} | "a banca disse não / a Justiça mandou voltar": faixa com letreiros correndo e número |
| `comparacao` | `manchete`, `divide_em`, `esquerda` {titulo, em, para_em, rotulo}, `direita` {titulo, em, titulo_em, rotulo}, `ou` | tela dividida: parado (cinza, ampulheta) x agora (quem voltou) |
| `cartao_final` | `frase`, `logo_em`, `linha_em`, `botao_em`, `link_em` | **obrigatório e por último**, igual ao do outro molde |

Linhas de frase aceitam `barra` (`branca`, `primaria`, `preta`, `destaque`, `nenhuma`) e o efeito `fx: "digita"`
(máquina de escrever, com tique de tecla no som). `entrada`: `faixa`, `persiana`, `corte` ou `zoom`.

**Aceita os tipos genéricos.** O `molde.json` dele tem `aceita` (tipo genérico -> tipo próprio): `gancho_carimbo` ->
`abertura_plantao` (sem carimbo), `data_contador` e `contagem_regressiva` -> `manchete_digitada`, `cartoes_numeros` e
`linha_do_tempo` -> `painel_numeros`, `documento_marcatexto` -> `pagina_diario_marcatexto`, `total_explosao` ->
`letreiro_destaque`, `comparacao_espera` -> `comparacao`. Um roteiro escrito para o `dados_judiciais_v1` sai nos dois.

**Cores.** Saem do mesmo `moldes/temas.json` do outro molde (ver "Cores por órgão" abaixo), escolhidas do mesmo
jeito (`tema` > `orgao.sigla` > `padrao`). A cor `vermelho` das palavras vira a cor `alerta` do tema; a barra
`primaria` é a cor da tarja do tema.

## Cores por órgão (temas)

**Origem (10/12/2026).** No anúncio narrado da PMERJ feito nesse dia com o `dados_judiciais_v1`, o dono disse:
"tem tons de vermelho, sendo que as cores da PMERJ são azul". O look do molde era o da PC PR (abertura
vinho, carimbo vermelho, detalhes dourados). Desde então o vídeo sai **nas cores do órgão**.

- `moldes/temas.json` guarda os temas, para todos os moldes. O `render.js` injeta o arquivo na página
  (`window.TEMAS`) e o molde escolhe: `roteiro.tema` > `roteiro.orgao` (sigla) > `padrao`. A sigla é comparada
  sem espaço, ponto ou hífen e aceita `apelidos` ("PC PR" = "PCPR", "PM RJ" = "PMERJ").
- Cada tema tem 5 cores simples (mais `legenda`, opcional), e o molde deriva delas todos os tons:

| cor | onde aparece no `dados_judiciais_v1` |
|---|---|
| `fundo` | fundo da tela (degradê radial, grade) |
| `primaria` | cartões, painéis, peças escuras, tinta do documento |
| `secundaria` | tom de clima do fundo (forte na abertura e na contagem), cabeçalho do calendário |
| `destaque` | o "ouro": números, palavras `ouro`, bordas, selos, raios, partículas, barra de progresso |
| `alerta` | carimbo, selo "presta atenção", palavra `vermelho`/`alarme`, ponteiro do relógio, dias riscados |
| `legenda` | a palavra que está sendo falada na legenda (padrão = `destaque`) |

- `"original": true` = a paleta original do molde, tom por tom (o tema `PCPR`: o exemplo da PC PR sai idêntico,
  conferido quadro a quadro em 10/12/2026). `"detalhe"` acerta um tom interno à mão (nomes no `TEMA_ORIGINAL` do
  `index.html`, ex.: `glitchA`/`glitchB`, as cores da aberração do glitch; `impCarimbo`/`impAlarme`, o clarão e
  as faíscas dos impactos).
- Temas de hoje: **PMERJ** (azul royal, branco e azul-claro/prata, carimbo e alarme âmbar; **nada de vermelho**,
  nem no glitch nem no clarão), **PCPR** (original), **PCERJ** (grafite e dourado), **CBMERJ** (vermelho e
  dourado), **TJRJ** (azul institucional e dourado), **PRF** (azul e amarelo), **PF** (azul-escuro e
  dourado) e **padrao** (azul-marinho e dourado) para órgão sem tema.
  O brasão do órgão e a logo oficial do escritório nunca mudam de cor.
- No roteiro: `"tema": "PMERJ"` força um tema; `"tema": {"preset": "PMERJ", "alerta": "#FFFFFF"}` acerta cores
  (com cor trocada, um tema `original` passa a derivar das cores simples dele); `"tema": {"detalhe": {...}}`.
- Órgão novo: acrescente o tema em `temas.json` com as cores oficiais dele antes do primeiro vídeo e confira a
  prévia (sem cor que o órgão não usa, texto legível, `destaque` distinto do branco). O comando mostra
  `tema de cor: <nome>` e grava o tema no `molde_usado.json`; `(sem tema para "X")` quer dizer que caiu no
  padrão.
- **Tons próprios de um molde** (`por_molde`). O `plantao_noticia_v1` usa 6 tons que não são os mesmos papéis das
  cores simples: `tarja` (tarjas, faixa do letreiro, painéis), `painel` (tom escuro dos painéis), `destaque` (palavra
  dita, etiquetas), `alerta`, `marca` (marca-texto) e `estudio` (fundo do estúdio). Um tema pode trazê-los em
  `"por_molde": {"plantao_noticia_v1": {...}}`; sem isso, o molde deriva: `tarja` = `secundaria`, `painel` =
  `primaria` escurecida, `destaque`/`alerta` = os do tema, `marca` = `destaque`, `estudio` = `fundo` bem escurecido.
  Têm tons próprios hoje: **PMERJ** (os do vídeo aprovado: tarja azul royal, ciano, alerta âmbar, **nada de
  vermelho**), **PCPR** (grafite e amarelo; o `original` vale só para o `dados_judiciais_v1`), **PRF** e **PF**. PCERJ,
  CBMERJ, TJRJ e padrao derivam das cores simples (a PCERJ sai grafite e dourada nos dois moldes).
- No roteiro, para o plantão: as cores simples de `tema` valem com o mesmo papel (`secundaria` vira a tarja, `fundo`
  o estúdio...) e `"tema": {"preset": "PMERJ", "plantao_noticia_v1": {"tarja": "#0E4BB8"}}` acerta um tom à mão.
- Molde novo: leia `window.TEMAS` e respeite as cores simples (pelo menos `fundo`, `destaque` e `alerta`); tons que
  não saem delas vão em `por_molde.<id do molde>`, com derivação das cores simples para os temas que não os têm.

## O comando

```bash
SK=<caminho da skill>
python3 $SK/scripts/narrado/fazer_narrado.py roteiro.json --saida DIR --previa          # 1º: prévia (PNGs + folha)
python3 $SK/scripts/narrado/fazer_narrado.py roteiro.json --saida DIR --audio DIR/audio/resp.json   # 2º: vídeo, sem pagar a voz de novo
```

| opção | uso |
|---|---|
| `--molde auto` \| `<id>` | `auto` (padrão) sorteia; um id fixa o molde (quando o dono pedir um look) |
| `--formatos 9x16,4x5` | 9:16 1080x1920 (Reels, Stories) e 4:5 1080x1350 (feed); 30 fps |
| `--previa` | só PNGs e a folha de contatos (`<id>_<formato>_folha.png`), sem o render completo |
| `--audio` | reaproveita a narração: o `resp.json` do ElevenLabs, ou `raw.mp3` com `--alinhamento align.json` |
| `--tempos` | instantes da prévia/folha (padrão: 3 por cena) |
| `--paginas` | Chromiums em paralelo (padrão 3) |
| `--semente` | fixa o sorteio |

O que ele faz: narração no ElevenLabs (`/v1/text-to-speech/<voz>/with-timestamps`, voz CASIL
`NfCMnQZOo8WgX2GhT66A`, `eleven_multilingual_v2`, velocidade 1.1, estabilidade 0.5, similaridade 0.8; a chave é
injetada pelo proxy de rede no `xi-api-key`, **nunca** escreva a chave em arquivo ou comando) → corta silêncios
acima de 0,35 s (deixa 0,15 s de cada lado) e normaliza em -16 LUFS → palavras com tempo → a página informa os
instantes de troca de cena, impacto e tique → `som.py` gera os efeitos e mixa com limitador → render quadro a
quadro → MP4 H.264 High yuv420p (CRF 17, teto 10 Mb/s) + AAC 48 kHz 192k, `+faststart` → folha de contatos do
MP4. Em `DIR/audio/` ficam `resp.json`, `raw.mp3`, `align.json`, `words.json`, `events.json`, `narr.wav`,
`sfx.wav` e `mix.wav`.

Sempre a prévia antes do vídeo, com a folha conferida (texto cortado, número errado, brasão do órgão certo).
A prévia já gera a narração; o vídeo vem com `--audio DIR/audio/resp.json`, sem custo de voz.

**Tempo de render** (anúncio da PC PR, 42 s, 1263 quadros a 1080x1920): antes, um Chromium com
`page.screenshot` levava 0,88 s por quadro (~18 min para o 9:16). Agora a captura é pelo CDP
(`Page.captureScreenshot` com `optimizeForSpeed`, o mesmo PNG sem perda, 2,7x mais rápida) e os quadros são
divididos em blocos contínuos, um Chromium e um ffmpeg por bloco, emendados sem recodificar. Abas no mesmo
navegador quase não ganham (dividem o processo de composição); acima de 3 Chromiums numa máquina de 4 núcleos
também não. Medido em 10/12/2026, na mesma máquina (4 núcleos): o 9:16 completo saiu em **2 min 34 s** de render
(0,12 s por quadro) e **2 min 47 s** com mixagem e folha, contra ~19 min antes (17 min 53 s de quadros + ~1 min 20 s
de recodificação final, que agora não existe: o vídeo já sai na qualidade final e a mixagem só copia). Prévia de 18
quadros: ~20 s.

## O sorteio

- **Aptos**: os moldes cujo `tipos_de_cena` (mais as chaves de `aceita`) cobre todos os tipos do roteiro e cujas exigências (`exige`: última
  cena `cartao_final`, brasão do órgão) o roteiro cumpre. Nenhum apto: o comando para e diz o que falta em cada um.
- **Não repetir o último**: lê o histórico; se houver mais de um apto, tira o molde do último vídeo e sorteia
  entre os outros (`random.SystemRandom`, ou `--semente`). Com um só apto, usa ele.
- **Histórico**: `~/.cache/reel-silvapinto/moldes_historico.json` (até 50 entradas: quando, molde, roteiro,
  saída, tempos), mudável com `--historico`. Só o vídeo completo entra no histórico; a prévia não conta, para a
  prévia e o vídeo do mesmo roteiro saírem do mesmo molde (use `--molde <id>` no vídeo se a prévia foi sorteada
  entre vários). Cada saída guarda o seu `molde_usado.json` com o molde e como foi escolhido.
- Na entrega, diga qual molde saiu ("molde dados_judiciais_v1, sorteado entre 2").

Com os dois moldes, um roteiro só com tipos genéricos é apto nos dois e o sorteio varia; um roteiro com tipos próprios
do `plantao_noticia_v1` só sai nele. Um molde em teste (`aprovado_em: null`) já entra no sorteio quando está na pasta:
só faça o merge dele depois da aprovação do dono.

## Como acrescentar um molde

1. Faça o vídeo novo como peça única e mostre ao dono. Só entra na biblioteca **depois da aprovação dele**.
2. Crie `moldes/<id>_v1/` (id curto em minúsculas; versão nova de um look = `_v2`, o antigo fica).
3. `index.html`: parta de um molde existente. O contrato com o `render.js`:
   - lê `window.ROTEIRO` e `window.WORDS` (palavras `{w, s, e, p}`, `p` = índice da cena), e `?w=&h=` na URL;
   - expõe `window.READY` (promessa: `true` pronto, `false` com o motivo em `window.ERRO`), `window.DUR`
     (duração em s), `window.setTime(t)` (desenha o instante t, sem depender do quadro anterior) e
     `window.EVENTS` (`{B, imp: [{t, forte}], ticks: [{t, g, tipo?}], dur}` para o som; opcionais `perfil` (ex.: `plantao`, que troca o desenho de som do `som.py`) e `sting: [{t, tipo: abre|fecha}]`);
   - marca e fontes por `/assets/...`; o brasão do órgão por `/roteiro/<orgao.brasao>`;
   - cores pelo tema do órgão (`window.TEMAS`, ver "Cores por órgão"), com o look aprovado como tema `original`;
   - mantém as partes fixas (logo oficial, WhatsApp, aviso da OAB) e a legenda palavra a palavra.
   Reaproveite os nomes de tipo de cena que já existem quando a cena tiver o mesmo papel e campos: é isso que
   deixa um roteiro servir em mais de um molde e o sorteio funcionar.
4. `molde.json`: `id`, `nome`, `descricao`, `tipos_de_cena`, `aceita` (opcional: tipo genérico -> tipo próprio), `exige`, `formatos`, `fps`, `voz`, `partes_fixas`,
   `adicionado_em`, `aprovado_em`, `aprovado_por` (a frase dele) e `exemplo`.
5. `exemplo/roteiro.json` com o vídeo aprovado. Confira com `--previa --audio` (sem gastar voz) que o exemplo
   sai igual ao aprovado; não suba MP4 nem prévias para o repositório.
6. Registre aqui embaixo, em "Moldes", com a data e a frase da aprovação.

## Regras (valem para todo roteiro)

- **Fatos só de fonte oficial** (diário oficial, edital, comunicado da banca, site do órgão, decisão publicada):
  cada número e data do roteiro tem a fonte em `fontes`. Sem fonte, não entra.
- **Nunca dizer que a decisão é do escritório** quando não for: "a Justiça devolveu", "por ordem judicial", nunca
  "nós conseguimos" para processo de terceiro. Vitória de cliente nosso segue `SKILL.md` (destaque sem identificar
  o cliente).
- **Sem promessa de resultado**: "pode ser possível", "analisamos o seu caso individualmente"; nunca "garantido",
  "você vai voltar", "com certeza". A urgência vem do fato (data da prova), não de pressão.
- Na fala, sem ano do concurso e sem nome de autoridade; siglas como o candidato fala e, se a voz soletrar,
  escritas na fala como se pronunciam (`SKILL.md`). Na tela a sigla aparece escrita.
- O brasão é sempre o do órgão de que a fala trata, e o vídeo não pode parecer comunicação oficial do órgão.
- O cartão final com a logo oficial, o WhatsApp e o aviso do Provimento 205 fica sempre.
- Entrega como nos reels: biblioteca "Vídeos do escritório" e, aprovado, envio ao Redes (`SKILL.md`, Fluxo 6 e 7),
  com a copy do anúncio tirada da fala.

## Moldes

| id | aprovado em | look | cenas |
|---|---|---|---|
| `plantao_noticia_v1` | 10/12/2026 ("sim", depois do vídeo de teste da PMERJ) | plantão de telejornal nas cores do órgão: vinheta URGENTE, selo URGENTE, letreiro, tarjas digitadas, placas, painéis, página com marca-texto, faixa de destaque, tela dividida; som de telejornal sintetizado (`perfil: plantao` no `som.py`) | os 7 tipos próprios + os 8 genéricos por `aceita` |
| `dados_judiciais_v1` | 10/12/2026 ("Eu gostei bastante desse vídeo"); temas por órgão em 10/12/2026 | nas cores do órgão (`temas.json`; original = PC PR: azul-noite com grade e partículas douradas, carimbo vermelho), carimbo, calendário, contadores, documento com marca-texto, linha do tempo, tela dividida, contagem regressiva; transições zoom/chicote/glitch e som | os 9 tipos da tabela acima |
