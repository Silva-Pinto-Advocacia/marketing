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
  virada_candidato_v1/         # terceiro: "a virada do candidato", narrativa de cinema (aprovado em 10/12/2026)
  prova_gabarito_v1/           # quarto: caderno de prova / gabarito (aprovado em 10/12/2026)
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
- `voz` (opcional) sobrepõe a do molde: `voice_id`, `model_id`, `speed`, `stability`, `similarity_boost`, `style`,
  `aquecimento` (frase dita antes e cortada) e `texto_anterior` (o `previous_text`). `"aquecimento": false` ou
  `"texto_anterior": false` desliga um deles; `"voz": false` desliga os dois (ver "Voz: versão E").
  `"dicionario": false` tira o dicionário de pronúncia da conta e `"masterizacao": true` liga a masterização da voz,
  que fica DESLIGADA por padrão desde 12/12/2026 (ver "Voz: masterização").
- `pronuncia` (opcional): `{"22.729": "vinte e dois mil setecentos e vinte e nove"}`, como a voz deve dizer uma sigla
  ou um número que o dicionário da conta não tem, ou outra forma só para este roteiro (ver "Pronúncia das siglas" abaixo). A fala continua com a sigla escrita.
- `anuncio_pago` / `palavra_chave` (opcionais): o anúncio é pago e a palavra-chave abre o vídeo (ver "Anúncio pago").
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
| `documento_marcatexto` | `documento` {titulo, marca_em, linha, processo, processo_info, texto, marca, fonte}, `frase` | o documento em destaque com marca-texto; com `processo`, o número grande sob o título (ver "Número do processo") |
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
| `pagina_diario_marcatexto` | `pagina` {titulo, subtitulo, selo, marcas [{em, linha, nota, nota_x}], processo, processo_rotulo, processo_alerta, processo_fonte}, `frase` | página de jornal (ilustração) que rola e aproxima, marca-texto e nota em cada marca; com `processo`, a tarja do número acima da página (ver "Número do processo") |
| `letreiro_destaque` | `antes` (frase riscada), `risca_em`, `faixa` {texto}, `depois`, `numero` {valor, de_em, em, rotulo} | "a banca disse não / a Justiça mandou voltar": faixa com letreiros correndo e número |
| `comparacao` | `manchete`, `divide_em`, `esquerda` {titulo, em, para_em, rotulo}, `direita` {titulo, em, titulo_em, rotulo}, `ou` | tela dividida: parado (cinza, ampulheta) x agora (quem voltou) |
| `cartao_final` | `frase`, `logo_em`, `linha_em`, `botao_em`, `link_em` | **obrigatório e por último**, igual ao do outro molde |

`vinheta` (raiz, opcional): `false` tira a vinheta PLANTÃO em tela cheia do começo, e a abertura (palavra-chave,
pergunta) já está na tela no quadro 0. É o padrão do anúncio pago (ver "Anúncio pago"); `"vinheta": true` a devolve.

Linhas de frase aceitam `barra` (`branca`, `primaria`, `preta`, `destaque`, `nenhuma`) e o efeito `fx: "digita"`
(máquina de escrever, com tique de tecla no som). `entrada`: `faixa`, `persiana`, `corte` ou `zoom`.

**Aceita os tipos genéricos.** O `molde.json` dele tem `aceita` (tipo genérico -> tipo próprio): `gancho_carimbo` ->
`abertura_plantao` (sem carimbo), `data_contador` e `contagem_regressiva` -> `manchete_digitada`, `cartoes_numeros` e
`linha_do_tempo` -> `painel_numeros`, `documento_marcatexto` -> `pagina_diario_marcatexto`, `total_explosao` ->
`letreiro_destaque`, `comparacao_espera` -> `comparacao`. Um roteiro escrito para o `dados_judiciais_v1` sai nos dois.

**Cores.** Saem do mesmo `moldes/temas.json` do outro molde (ver "Cores por órgão" abaixo), escolhidas do mesmo
jeito (`tema` > `orgao.sigla` > `padrao`). A cor `vermelho` das palavras vira a cor `alerta` do tema; a barra
`primaria` é a cor da tarja do tema.

### Tipos de cena do `virada_candidato_v1`

**Origem (10/12/2026).** O dono: "Vamos precisar de mais moldes diferentes, porque são 5 concursos [...] para o mesmo
público. Todos os candidatos vão ver vários anúncios. Precisamos variar para não ficar enjoativo." Terceiro look, longe
do telejornal e do painel de dados: **"A VIRADA DO CANDIDATO"**, narrativa de cinema da jornada de um candidato.
Testado no anúncio do CBM Maranhão (campanha Maranhão, 10/12/2026) e aprovado pelo dono em 10/12/2026 ("aprova os
modelos").

Look: faixas de cinema (letterbox) com a logo e o brasão na de cima e a legenda e o aviso na de baixo, raios de luz e
poeira no ar, grão de filme, empurrão lento de câmera em toda cena, tipografia grande (Bebas Neue; Fraunces na frase
"antes") que entra por máscara. Uma **silhueta genérica** (sem rosto, sem farda, de mochila: nenhuma pessoa real nem
corporação) fica parada de cabeça baixa no frio e anda até a luz. O **clima** vai do azul-acinzentado dessaturado ao
dourado conforme a história vira, por cima das cores do tema (`destaque` = números, palavras `ouro`, trilha acesa;
`alerta` = palavras `vermelho`/`alarme`). **Trilha da jornada** fixa sob as cenas: INSCRIÇÃO → PROVA → ELIMINADO →
RECURSO NEGADO → JUSTIÇA → CONVOCADO?, com as etapas frias em cinza, as quentes em dourado e uma silhueta pequena
andando até a etapa de cada cena (a 1ª cena fica em ELIMINADO, o cartão final em CONVOCADO?, as do meio entre as duas).
A última etapa é sempre pergunta e o cartão final diz "o caminho existe": **nunca** resultado garantido; os números são
os fatos do roteiro, nunca casos do escritório.

| tipo | campos | uso |
|---|---|---|
| `abertura_virada` | `kicker` {texto, em}, `titulo` (linhas), `racha` {texto, em, racha_em}, `selo` {texto, em} | palavra-chave e pergunta; a palavra que racha (ELIMINADO) em tom frio; silhueta parada |
| `jornada_marcos` | `frase`, `linha_em`, `marcos` [{texto, valor, em, estado}], `total` {valor, de_em, em, frase} | o caminho em diagonal com as etapas que acendem e a silhueta subindo; `estado` `frio`/`quente`/`neutro` (sem ele, sai do texto: ELIMINADO, NEGADO... frio; JUSTIÇA, CONVOCADO... quente) |
| `numero_titulo` | `kicker`, `frase_topo`, `numero` {valor, de_em, em, rotulo, rotulo_em}, `frase`, `cartoes` (até 3) [{numero, rotulo, etiqueta, em, rotulo_em, etiqueta_em}] | número como título de cinema (sobe contando, raios atrás); sem `numero`, os cartões viram os números grandes |
| `contador_dias` | `kicker`, `data` {dia, mes, de, de_em, em, rotulo}, `contador` {valor, em, rotulo, rotulo_em}, `modo` (`acende`/`apaga`), `risca_em`, `frase`, `frase2` | data como título, contador e a régua de dias (de `data.de` até `data.dia`, ou 14) que acende com a silhueta andando, ou se apaga dia a dia (`apaga`, a partir de `risca_em`); sem `data`, sem régua |
| `documento_luz` | `documento` {titulo, subtitulo, selo, processo, processo_info, processo_alerta, texto, marca, fonte, marcas [{em, linha, nota}]}, `frase` | documento sob um facho de luz, marca-texto e notas; `processo` numa tarja grande acima da folha (ver "Número do processo") |
| `virada_frase` | `antes`, `risca_em`, `faixa` {texto}, `depois`, `numero` {valor, de_em, em, rotulo} | a virada: a frase fria racha e cai, a linha de luz do horizonte acende (o clima vai para o quente), a frase "depois" entra só depois |
| `parado_movimento` | `manchete`, `divide_em`, `esquerda` {titulo, em, para_em, rotulo}, `direita` {titulo, em, titulo_em, rotulo}, `ou` | tela dividida na diagonal: PARADO (frio, relógio que para, cabeça baixa) × EM MOVIMENTO (quente, silhueta andando) |
| `cartao_final` | `frase`, `kicker` (padrão "O caminho existe"; `""` tira), `logo_em`, `linha_em`, `botao_em`, `link_em` | **obrigatório e por último**: a silhueta entra na luz, logo oficial, WhatsApp e aviso da OAB |

Campos de toda cena: `entrada` (`luz`, `mascara`, `corte`, `zoom`; os nomes dos outros moldes viram o mais parecido),
`clima` (`frio`, `quente`, número 0 a 1 ou `[início, fim]`) e `etapa` (índice ou texto da etapa da trilha). Na raiz:
`jornada` (lista de etapas, no lugar da padrão; `false` tira a trilha). Palavras: `fx` também aceita `revela` (letras
que se fecham do espaçado) e `cor` também `quente`; linha com `"fonte": "serif"` sai em Fraunces. O `tam` do roteiro
sai 18% maior na Bebas (ela é estreita).

**Aceita os tipos genéricos** (`aceita` no `molde.json`): `gancho_carimbo` e `abertura_plantao` -> `abertura_virada`
(o carimbo vira a palavra que racha; a faixa do plantão, o kicker), `data_contador`, `contagem_regressiva` (`apaga`) e
`manchete_digitada` -> `contador_dias`, `cartoes_numeros`, `painel_numeros` e `total_explosao` -> `numero_titulo`,
`linha_do_tempo` -> `jornada_marcos` (data e valor de cada marco viram a etapa), `documento_marcatexto` e
`pagina_diario_marcatexto` -> `documento_luz`, `letreiro_destaque` -> `virada_frase`, `comparacao_espera` e `comparacao`
-> `parado_movimento`. Um roteiro dos outros dois moldes sai neste.

**Cores.** As do `temas.json`, como nos outros. Tons próprios em `por_molde.virada_candidato_v1`: `frio` (tom frio do
fundo e da dessaturação), `quente` (dourado do fim), `luz` (raios, poeira, linha da virada), e também `destaque`,
`alerta`, `legenda`; sem eles, `frio` = `fundo` puxado para o azul-acinzentado, `quente` = âmbar com um pouco do
`destaque`, `luz` = creme com um pouco do `destaque`. No roteiro: `"tema": {"virada_candidato_v1": {"luz": "#FFE0A8"}}`.

**Som** (`perfil: virada` no `som.py`, todo sintetizado): drone grave que vai de um acorde menor a um maior seguindo
`EVENTS.clima`, riser antes de cada troca, impacto grave com cauda nos fortes e batida surda nos leves, tique de relógio
na régua, sino suave nas etapas quentes, swell na virada (`EVENTS.virada`) e acorde maior no cartão final. Efeitos ~16 dB
abaixo da voz.

### Tipos de cena do `prova_gabarito_v1`

**Origem (10/12/2026).** O dono: "Vamos precisar de mais moldes diferentes, porque são 5 concursos [...] para o mesmo
público. Todos os candidatos vão ver vários anúncios. Precisamos variar para não ficar enjoativo." Teste: o anúncio do
TCE Maranhão da campanha do Maranhão (`exemplo/roteiro.json`, versão 2 com as regras de 10/12/2026: "TCE" /
"MARANHÃO" em linhas separadas, palavra-chave em frase própria, sem número de questão). Aprovado pelo dono em 10/12/2026 ("aprova os modelos").

Look de **caderno de prova / gabarito**: folhas de papel (grão, pilha de folhas) sobre a mesa do candidato nas cores do
órgão, que deslizam, caem ou viram como página de caderno; caneta de correção (círculos, vistos, xis, sublinhado),
carimbo, marca-texto, post-its, letra de mão (Caveat/Kalam, locais em `moldes/prova_gabarito_v1/fontes/`) com o Manrope;
sigla do concurso numa fita crepe ao lado do brasão; legenda numa tira de papel com a palavra dita no marca-texto; lápis
que risca a barra de progresso; capa do caderno com a logo no cartão final. Som `perfil: prova` no `som.py` (papel,
caneta, lápis, carimbo, sintetizados).
Limites: questão **genérica** (só "QUESTÃO" e "matéria: ECA", linhas cinza; **nunca o número da questão**, regra do
dono de 10/12/2026, nem texto de prova real nem tipo de caderno);
classificação e páginas marcadas "ilustração", sem nomes; carimbo "PASSÍVEL DE ANULAÇÃO" (ou com "?"), **nunca** "ANULADA".

| tipo | campos | uso |
|---|---|---|
| `capa_prova` | `cabecalho`, `rotulo_orgao`, `manchete`, `selo` {texto, em} (post-it), `carimbo` {texto, em} | abertura: cabeçalho do caderno com brasão e sigla, a pergunta |
| `questao_alternativas` | `cabecalho`, `manchete`, `questao` {materia} (sem número), `alternativas` (2 a 5), `marcas` [{alt, tipo: circulo\|x\|certo, em}] (ou `corretas` ["B","D"]), `carimbo`, `nota` | a questão com duas alternativas marcadas certas e o carimbo; serve de abertura com a palavra-chave na `manchete` (com 5 linhas ou mais, a manchete ganha mais altura e a questão fica mais compacta) |
| `cartao_resposta` | `titulo`, `contador` {valor, de_em, em, rotulo, rotulo_em}, `marcadas`, `carimbo`, `notas` (até 3: {numero, rotulo, etiqueta, em, rotulo_em, etiqueta_em}), `manchete` | bolhas a lápis, questões circuladas, "8 QUESTÕES" à mão |
| `ranking_sobe` | `titulo`, `manchete`, `vagas` {valor, rotulo}, `de`, `para`, `sobe_em`, `sobe_dur`, `nota`, `rotulo_voce` | classificação ilustrativa: VOCÊ sobe de `de` para `para` e passa a linha de corte |
| `post_its` | `titulo`, `manchete`, `total` {valor, de_em, em, rotulo, rotulo_em}, `notas` (1 a 3) | números em post-its; total à mão e circulado |
| `prazo_calendario` | `chapeu` {texto, em}, `data` {dia, de, mes, em, rotulo}, `risca_em`, `contador`, `manchete`, `rodape` {frase} | calendário de mesa que vira até o dia, circulado |
| `bilhete_destaque` | `antes`, `risca_em`, `risca` (false = não risca), `depois` (escrita à mão), `numero` {valor, de_em, em, rotulo}, `fita` | a frase forte em folha pautada |
| `pagina_anotada` | `pagina` {titulo, subtitulo, marcas [{em, linha, nota}], texto, marca, processo, processo_rotulo, processo_alerta, processo_fonte}, `frase` | documento com marca-texto e notas à caneta; `processo` grande numa ficha com clipe (ver "Número do processo") |
| `duas_folhas` | `manchete`, `divide_em`, `esquerda` {titulo, em, para_em, rotulo}, `direita` {titulo, em, titulo_em, rotulo}, `ou` | parado (cinza, ampulheta, riscado) x agora (vistos) |
| `cartao_final` | `frase`, `logo_em`, `linha_em`, `botao_em`, `link_em` | **obrigatório e por último** |

`entrada`: `desliza`, `pagina` ou `cai`. Linhas de frase: `barra` `marca` (marca-texto) ou `sublinha` (caneta); as barras
dos outros moldes viram uma delas (`vermelha`/`primaria` = sublinha, `destaque`/`amarela`/`preta` = marca, `branca` = nada).
`fx: "escreve"` (ou `digita`) = escrito à mão, com som de caneta; `sobe`, `bate`, `alarme` como nos outros.
**Aceita** todos os tipos genéricos dos outros dois: `gancho_carimbo`/`abertura_plantao` -> `capa_prova`; `data_contador`,
`contagem_regressiva`, `manchete_digitada` -> `prazo_calendario`; `cartoes_numeros`, `linha_do_tempo` -> `post_its`;
`painel_numeros` -> `post_its` (ou `cartao_resposta` quando o rótulo do total tem "QUESTÕES"); `documento_marcatexto`,
`pagina_diario_marcatexto` -> `pagina_anotada`; `total_explosao`, `letreiro_destaque` -> `bilhete_destaque` (a faixa
"PLANTÃO" não entra); `comparacao_espera`, `comparacao` -> `duas_folhas`.
**Cores**: `por_molde.prova_gabarito_v1` = `caneta`, `tinta`, `marca`, `postit`, `capa`, `mesa`; sem eles, derivados das
cores simples (caneta = `alerta`, escurecida se clara demais para o papel; tinta = `primaria` escurecida; marca =
`destaque`; postit = `destaque` clareado; capa = `primaria` escurecida; mesa = `fundo` escurecido). O papel não muda de cor.

## Anúncio pago: palavra-chave no primeiro quadro

**Origem (10/12/2026).** Nos anúncios de heteroidentificação, o dono: "tem que ser rápido a gente falar
heteroidentificação [...] essa palavra vem lá para os 3 segundos [...] tem que fazer com que ela venha logo de
início". Vale para todo anúncio pago, em todos os moldes.

- **A palavra-chave (o concurso ou a etapa) é a PRIMEIRA palavra falada** e já está na tela no quadro 0:
  "Heteroidentificação. Vai aceitar uma eliminação injusta?", "PMERJ. Vai aceitar a reprovação injusta?".
- No roteiro: `"anuncio_pago": true` e `"palavra_chave": "Heteroidentificação"` (só `palavra_chave` já marca o
  anúncio como pago; `"anuncio_pago": false` desliga). O comando para se a primeira palavra da fala não for a
  palavra-chave.
- O que o molde faz sozinho no anúncio pago: na 1ª cena, toda âncora na 1ª palavra **sem deslocamento** vale 2,5 s
  antes dela, então o que entra nela (a linha da palavra-chave, a pergunta) já está assentado no quadro 0 (âncora com
  deslocamento, como `"heteroidentificação+0.4"`, fica como está); e o `plantao_noticia_v1` sai sem a vinheta em tela
  cheia (`vinheta` false). Ponha a palavra-chave na 1ª linha do `titulo`/`manchete` da 1ª cena e ancore nela as
  linhas que devem estar na tela desde o início.
- **Concurso pelo nome do estado, nunca a sigla da UF** (o dono, 10/12/2026: "temos que parar de falar PMMA e falar
  PM Maranhão. E assim com todos os outros concursos."): na fala e na tela, "CBM Maranhão", "TCE Maranhão", nunca
  "CBM MA" nem "TCE-MA" (nem "PM MA": "PM Maranhão"); a sigla do órgão é dita letra a letra (`pronuncia`: `{"CBM": "cê-bê-ême"}`,
  `{"TCE": "tê-cê-é"}`) e o estado por extenso. As siglas do Rio em ERJ continuam como estão (PMERJ = "Pemérje", PCERJ = "Pecérje",
  CBMERJ = "Cebemérje": o "ERJ" não vira "Rio de Janeiro").
- **Palavra-chave em frase própria, com pausa** (o dono, 10/12/2026: na mesma frase da provocação "está dando uma
  fonética muito ruim"): a fala começa com a palavra-chave e um ponto, e a provocação vem depois:
  `"fala": "TCE Maranhão. Estudou anos e vai desistir por causa de uma questão?"`. O comando põe um
  `<break>` do ElevenLabs depois do ponto e o corte de silêncios mantém essa pausa (`pausa_palavra_chave`, padrão
  0,5 s; `0` tira). **Na tela, sigla e estado em linhas diferentes** ("TCE" / "MARANHÃO"; "está muito junto"), as
  duas ancoradas na 1ª palavra.
- **Prova objetiva: o número de questões anuláveis logo depois da provocação** (o dono, 10/12/2026): no anúncio
  sobre questões passíveis de anulação, a fala seguinte à provocação de abertura já diz quantas são ("Identificamos
  até oito questões passíveis de anulação"), por cargo quando variar, **sem o tipo de caderno e sem o número das
  questões** (na fala e na tela).
- **Provocações do banco.** Todo anúncio pago leva uma provocação de **abertura** e uma **antes do convite final**,
  sorteadas do banco de provocações do segundo cérebro (repositório `Silva-Pinto-Advocacia/segundo-cerebro`,
  `banco/provocacoes.md`): sorteio aleatório (ninguém escolhe a dedo), sem repetir as usadas nos últimos 5 anúncios
  (tabela "Usadas" de lá) nem o mesmo par; a de abertura reescrita com a palavra-chave na frente; a que não combina
  com o assunto sai e sorteia de novo. Depois de usar, registre a linha na tabela "Usadas" do banco. Os limites do
  banco valem (sem promessa de resultado, sem atributo pessoal de quem assiste, sem dizer que a decisão é nossa).

## Pronúncia das siglas

**A fala do roteiro tem a sigla escrita** ("TRF1", "PMERJ"): é ela que aparece na legenda e serve de âncora. A voz
diz a forma aprovada por dois caminhos, nesta ordem:

1. **Dicionário de pronúncia da conta ElevenLabs** (o dono aprovou em 12/12/2026, no lugar de escrever a sigla "do
   jeito que se fala" no texto): "Silva Pinto — siglas", id `zBRpTCoyXtRiMDRozXav`, versão `Yi3YHyhSpHYSRVt2U5fD`,
   regras `alias` (funcionam no `eleven_multilingual_v2`, que diferencia maiúsculas e só troca a palavra inteira).
   Os ids e as regras estão em `moldes/pronuncia.json`; toda narração manda `pronunciation_dictionary_locators` com
   eles. O texto e o alinhamento por caractere voltam com a sigla escrita (a troca acontece dentro do ElevenLabs),
   então legenda e âncoras não mudam. Regras (só siglas com pronúncia já aprovada):

   | sigla | a voz diz | de onde veio |
   |---|---|---|
   | PMERJ, PCERJ, CBMERJ | Pemérje, Pecérje, Cebemérje | regra das siglas em ERJ (`SKILL.md`), o dono 09/10/2026 |
   | ALERJ, UERJ | Alérje, Uérje | idem |
   | PM | Pê-Ême | anúncios PM Espírito Santo, 11/12/2026 |
   | CBM, TCE | cê-bê-ême, tê-cê-é | anúncios CBM e TCE Maranhão, 10/12/2026 |
   | TRF1, TJRN, TJSP | tê-érre-éfe um, tê-jota-érre-ene, tê-jota-ésse-pê | anúncios de heteroidentificação, 10/12/2026 |

   Sigla aprovada nova: acrescente a regra no dicionário da conta (cada mudança gera uma versão nova; o
   `pronunciation_dictionaries_write` não está na chave do proxy, então use o conector ElevenLabs ou o site), troque
   `version_id` e acrescente a linha em `moldes/pronuncia.json` e nesta tabela.
2. **Troca no texto** (só o texto que vai ao ElevenLabs; as palavras faladas voltam a ser a sigla escrita na
   legenda): as siglas do Rio em ERJ que o dicionário não tem, pela regra do `SKILL.md` ("DPERJ" = "Depérje"), e
   `roteiro.pronuncia`, por roteiro (`{"22.729": "vinte e dois mil setecentos e vinte e nove"}`, ou uma sigla aprovada
   que ainda não entrou no dicionário). A chave é uma palavra da fala, sem a pontuação
   em volta; o valor pode ter mais de uma palavra. Ela vence o dicionário (a sigla trocada no texto não chega a ele);
   a sigla como valor (`{"PMERJ": "PMERJ"}`) desliga a troca no texto, e aí vale o dicionário.

- `"voz": {"dicionario": false}` não manda o dicionário; as regras dele viram troca no texto, como antes.
- O comando mostra `pronúncia pelo dicionário da conta: ...` e `pronúncia no texto da voz: ...` antes de narrar.
  Sigla nova: ouça a prévia antes do vídeo, e só a ponha no dicionário depois que o dono aprovar.
- Narrações antigas (com "Pemérje" ou "Pê-Ême" escrito no texto) continuam valendo no `--audio`: a legenda volta à
  sigla escrita pelas formas faladas conhecidas (roteiro, dicionário e regra ERJ).
- Não escreva a sigla como se pronuncia na fala ("Pemérje"): ela sairia assim na legenda.

## Número do processo

Decisão citada no vídeo mostra o número do processo **grande e legível**, com o tribunal (pedido nos anúncios de
heteroidentificação, 10/12/2026). Os campos são do documento da cena e valem nos dois moldes (o plantão aceita os do
`dados_judiciais_v1` pelo `aceita`):
- `dados_judiciais_v1`, `documento`: `processo` (o número, em mono, sob o título; o selo some), `processo_info`
  (rótulo pequeno acima do número, ex. "Processo nº · 15/06/2026"), `texto` (o trecho da decisão no lugar das
  linhas genéricas; texto longo encolhe), `marca` (trecho de `texto` que ganha o marca-texto em `marca_em`) e
  `fonte` (linha no pé, ex. "Fonte: Migalhas, jun/2026").
- `plantao_noticia_v1`, `pagina`: `processo` (tarja fixa acima da página, número grande), `processo_rotulo`
  (ex. "TJRN · PROCESSO"), `processo_alerta` (ex. "AINDA CABE RECURSO", na cor de alerta) e `processo_fonte`.
- Processo de terceiro: a regra "Nunca dizer que a decisão é do escritório" vale; o número é público e vem da fonte.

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
| `--aceitar-narracao` | monta mesmo com a conferência reprovada; só depois de **ouvir** e ver que a voz está certa |
| `--tempos` | instantes da prévia/folha (padrão: 3 por cena) |
| `--paginas` | Chromiums em paralelo (padrão 3) |
| `--semente` | fixa o sorteio |

O que ele faz: narração no ElevenLabs (`/v1/text-to-speech/<voz>/with-timestamps`, voz CASIL
`NfCMnQZOo8WgX2GhT66A`, `eleven_multilingual_v2`, velocidade 1.1, estabilidade 0.4, similaridade 0.75, estilo 0,
com aquecimento e texto anterior, ver "Voz: versão E" abaixo; a chave é
injetada pelo proxy de rede no `xi-api-key`, **nunca** escreva a chave em arquivo ou comando) → corta silêncios
acima de 0,35 s (deixa 0,15 s de cada lado), masteriza a voz e normaliza em -16 LUFS (ver "Voz: masterização") →
palavras com tempo → a página informa os instantes de troca de cena, impacto e tique → `som.py` gera os efeitos e
mixa, com a mistura em -16 LUFS e pico real até -1,5 dBTP (o comando loga `mixagem: X LUFS, pico real Y dBTP`) → render quadro a
quadro → MP4 H.264 High yuv420p (CRF 17, teto 10 Mb/s) + AAC 48 kHz 192k, `+faststart` → folha de contatos do
MP4. Em `DIR/audio/` ficam `resp.json` (já sem o aquecimento), `resp_bruto.json` e `raw_bruto.mp3` (a resposta
inteira, com o aquecimento, só para conferência), `req.json`, `raw.mp3`, `align.json`, `words.json`, `events.json`,
`narr.wav`, `sfx.wav` e `mix.wav`.

### Voz: versão E (aquecimento + texto anterior)

O dono, 12/12/2026, depois de um teste A/B de seis versões da mesma narração: **"Gostei mais da E"**. O problema que
ela resolve, nas palavras dele: "as primeiras frases ficam bem ruins. A pronúncia é incorreta, um pouco travada...
ao longo do texto ele melhora na pronúncia e também na entonação". A voz clonada "esquenta" com o texto; a E faz
ela já começar quente:

- **Aquecimento**: o texto vai ao ElevenLabs com a frase "Olá, tudo bem? Hoje eu tenho uma notícia importante para
  quem fez concurso." na frente. Depois, com o alinhamento por caractere do `with-timestamps`, o áudio é cortado
  0,05 s antes do 1º caractere do texto de verdade e os tempos de todos os caracteres são deslocados; legendas,
  âncoras e a pausa da palavra-chave ficam no tempo certo. A frase de aquecimento custa ~76 caracteres a mais.
- **Texto anterior** (`previous_text` do ElevenLabs, não é falado, só dá o tom): "Pessoal, presta atenção, porque
  isso é sério e muita gente está perdendo a vaga sem saber."
- Controles: `eleven_multilingual_v2`, velocidade 1.1, estabilidade **0.4**, similaridade **0.75**, estilo 0 (padrão desde
  22/12/2026; antes 0.5 e 0.8). O dono ouviu seis versões do anúncio da PC Paraná: gostou da expressão da 0.4/0.75, achou
  0,95 "muito lenta" e fechou em 1.1: "de resto ficou perfeita", "Esse será nosso padrão".

O `resp.json` já sai cortado, então `--audio DIR/audio/resp.json` não corta de novo (e narrações antigas, sem
aquecimento, continuam valendo como estão). Por roteiro: `"voz": {"aquecimento": "outra frase", "texto_anterior":
"outro tom"}`, ou `false` em cada um para desligar (`"voz": false` desliga os dois). Confira sempre que a 1ª
palavra do áudio é a 1ª da fala (o comando loga `aquecimento cortado: X s`).

### Conferência da narração e correções prévias (obrigatória)

O dono, 22/12/2026: "Tem como prevenir esses erros? Eles têm sido frequentes" e "Faça isso. Esse será nosso padrão. E
coloque no prompt as conferências e correções prévias". Vale para TODO vídeo narrado.

**Antes de narrar (correções prévias no roteiro):**
1. Rode o comando e leia as linhas `CUIDADO, cena N`: são os trechos que já deram problema (`moldes/cuidados_fala.json`).
   Corrija a fala antes de gerar. Exemplos: "para Agente" soa "para a gente" (use "para o cargo de Agente"); pergunta vira
   afirmação; número por extenso na fala, algarismo só na tela; estado por extenso.
2. Texto que cabe na voz: 145 a 165 palavras por minuto (45 s = 109 a 124 palavras). Passou, corte texto; não acelere a voz.
3. Fechamento padrão dos anúncios: "Fala comigo, que a minha equipe vai analisar o teu caso de forma totalmente gratuita,
   e nós vamos te informar quanto aos seus direitos."

**Depois de narrar (automático, `scripts/narrado/conferencia.py`):**
1. Transcreve o áudio (faster-whisper small) e compara palavra por palavra com o texto. A frase só é reprovada se o erro
   aparece na transcrição inteira **e** na do trecho sozinho.
2. Regrava **só a frase reprovada** (até 3 tomadas, com a vizinhança como contexto), emenda na pausa e corrige os tempos.
3. Confere tudo de novo. `limpa` ou `consertada` segue; `reprovada` ou `nao_conferida` **trava o vídeo** e diz o segundo.
   O resultado fica em `DIR/audio/conferencia.json`.

**O que ela não pega:** entonação, sotaque, ritmo e palavras de som igual ("para Agente"/"para a gente"). Por isso o dono
ouve antes de aprovar, e a entrega diz se houve frase consertada. **Erro novo que ele apontar entra em
`cuidados_fala.json`** no mesmo dia. `"voz": {"conferir": false}` desliga (só para teste). Medido em 22/12/2026 com seis
narrações: pegou os três erros reais ("minhas requipe", "boa objetiva", "team equipe") e liberou as limpas.

### Voz: masterização

**Desligada por padrão desde 12/12/2026.** O dono comparou e preferiu a versão E original, sem masterização ("É original"). Para ligar num roteiro: `"voz": {"masterizacao": true}`. O histórico abaixo fica como registro.

O dono aprovou em 12/12/2026: a voz passa por uma masterização leve de estúdio antes de entrar na mixagem com os
efeitos. Cadeia (`MASTER_VOZ` no `fazer_narrado.py`), depois do corte de silêncios e antes do `loudnorm` da voz:

- passa-altas em 80 Hz (tira ronco e graves que embolam no celular);
- -1,5 dB em 250 Hz (som "embolado") e +2 dB de presença em 3,5 kHz (inteligibilidade);
- de-esser (`deesser`, intensidade 0,35) contra o "s" chiado;
- compressor leve (limiar -20 dB, 2,5:1, ataque 8 ms, soltura 120 ms, +2 dB).

Na mixagem (`som.mixar(..., normalizar=True)`), a soma voz + efeitos é medida (EBU R128) e levada a **-16 LUFS
integrado**, com limitador de pico (o `alimiter` com `latency=1`) até **-1,5 dBTP de pico real**; o comando mede de
novo e ajusta se passar. Nenhum filtro muda o número de amostras nem desloca o som: legendas e âncoras ficam no
mesmo tempo (conferido amostra a amostra). Com a masterização desligada, a cadeia antiga continua igual, e ela
deixava a mistura ~5 ms (239 amostras) atrasada em relação à voz, pelo limitador sem compensação de latência; a
nova não atrasa.

`"voz": {"masterizacao": false}` no roteiro desliga (volta exatamente o som de antes). Medido em 12/12/2026 na
narração do anúncio PM Espírito Santo (41,7 s, mesma voz, sem gerar de novo): antes -15,6 LUFS e -1,5 dBTP; depois
-16,0 LUFS e -2,1 dBTP.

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

Com os quatro moldes aprovados (`dados_judiciais_v1`, `plantao_noticia_v1`, `virada_candidato_v1`,
`prova_gabarito_v1`), um roteiro só com tipos genéricos é apto nos quatro e o sorteio varia; um roteiro com tipos
próprios de um molde só sai nele (ou nos que o aceitam). Um molde em teste (`aprovado_em: null`) já entra no sorteio quando está na pasta:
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
- Na fala, sem ano do concurso e sem nome de autoridade; siglas como o candidato fala, escritas na fala, com a
  pronúncia pelo mecanismo acima ("Pronúncia das siglas"). Na tela a sigla aparece escrita.
- Anúncio pago: palavra-chave primeiro e provocações do banco (ver "Anúncio pago").
- O brasão é sempre o do órgão de que a fala trata, e o vídeo não pode parecer comunicação oficial do órgão.
- O cartão final com a logo oficial, o WhatsApp e o aviso do Provimento 205 fica sempre.
- Entrega como nos reels: biblioteca "Vídeos do escritório" e, aprovado, envio ao Redes (`SKILL.md`, Fluxo 6 e 7),
  com a copy do anúncio tirada da fala.

## Moldes

| id | aprovado em | look | cenas |
|---|---|---|---|
| `virada_candidato_v1` | 10/12/2026 ("aprova os modelos", depois do vídeo de teste do CBM Maranhão) | "a virada do candidato": narrativa de cinema com letterbox, raios de luz, poeira, grão, silhueta genérica que anda do frio ao quente, trilha da jornada INSCRIÇÃO → ... → CONVOCADO?; som de cinema sintetizado (`perfil: virada` no `som.py`) | os 8 tipos próprios + os 14 genéricos por `aceita` |
| `prova_gabarito_v1` | 10/12/2026 ("aprova os modelos", depois do vídeo de teste do TCE Maranhão) | caderno de prova / gabarito: folhas sobre a mesa nas cores do órgão, caneta de correção, cartão-resposta, carimbo PASSÍVEL DE ANULAÇÃO, classificação ilustrativa, post-its, calendário, bilhete, capa do caderno no cartão final; som de papel e caneta sintetizado (`perfil: prova` no `som.py`) | os 10 tipos próprios + os genéricos por `aceita` |
| `plantao_noticia_v1` | 10/12/2026 ("sim", depois do vídeo de teste da PMERJ) | plantão de telejornal nas cores do órgão: vinheta URGENTE, selo URGENTE, letreiro, tarjas digitadas, placas, painéis, página com marca-texto, faixa de destaque, tela dividida; som de telejornal sintetizado (`perfil: plantao` no `som.py`) | os 7 tipos próprios + os 8 genéricos por `aceita` |
| `dados_judiciais_v1` | 10/12/2026 ("Eu gostei bastante desse vídeo"); temas por órgão em 10/12/2026 | nas cores do órgão (`temas.json`; original = PC PR: azul-noite com grade e partículas douradas, carimbo vermelho), carimbo, calendário, contadores, documento com marca-texto, linha do tempo, tela dividida, contagem regressiva; transições zoom/chicote/glitch e som | os 9 tipos da tabela acima |
