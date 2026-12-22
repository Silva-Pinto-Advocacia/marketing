---
name: reel-silvapinto
description: Edita vídeos curtos verticais (reels, shorts, stories) do Dr. Casil / Silva Pinto Advocacia a partir de uma gravação dele falando para a câmera, no estilo aprovado pelo escritório - legendas palavra a palavra, cortes de pausa, jump cuts com troca de enquadramento, zoom-hits, textos cinéticos dourados, infográficos na base e encerramento com WhatsApp. Use SEMPRE que o usuário pedir para editar, cortar, montar, legendar, "dar um trato", deixar dinâmico ou publicar um vídeo, reel, short, story ou "esse vídeo" (link do Drive, Google Photos, YouTube ou arquivo), mesmo sem dizer a palavra "reel", e também quando pedir para analisar o estilo de um vídeo de referência ou ajustar um reel já feito. Use também quando ele pedir pauta, roteiro, gancho ou ideia de vídeo, ou perguntar o que gravar, como gravar ou como publicar um reel. Use também para vídeo narrado sem gravação (anúncio com a voz dele em motion graphics, pela biblioteca de moldes sorteados).
---

# Reels Silva Pinto

Skill que reproduz o estilo de edição desenvolvido com o Casil (13 versões do reel PMERJ, setembro de
2026) para qualquer vídeo novo em que ele fala para a câmera. O resultado é um MP4 1080x1920 a 24 fps
(em pé, o padrão: Reels e Stories; com `"formato": "deitado"`, 1920x1080, ver `references/estilo.md`, seção 1)
com o vídeo dele em tela cheia, sem painéis nem caixas, legendas dinâmicas, cortes e zooms medidos nos
vídeos de referência que ele gosta, textos grandes dourados nos momentos-chave, infográficos
sincronizados com a fala e encerramento com o WhatsApp do escritório.

Leia antes de começar:
- `references/estilo.md`: o estilo em si, com o que ele aprovou e, sobretudo, o que rejeitou. Não
  reintroduzir nada da lista de rejeitados (barras opacas, fundo azul, rodapé, corte a cada frase,
  zoom contínuo, abertura desfocada, emenda de cabeça e tronco).
- `references/pipeline.md`: comandos, estrutura do projeto e o esquema do `config.json`.
- `references/formatos.md`: os formatos, cortes, transições e elementos gráficos dos reels que mais
  engajaram nos concorrentes. Ler antes de propor o formato de um vídeo novo.
- `references/youtube.md`: o formato do YouTube (16:9), aprovado em 04/10/2026. **Não é o reel deitado**: o
  apresentador com o fundo original em faixa ou close, alternando em cortes com imagens do assunto (licença livre,
  com crédito), documentos e infográficos. Código em `scripts/youtube/`, exemplo completo em
  `examples/youtube_pmerj2014/`. Use sempre que o pedido for vídeo para o YouTube.
- `references/misto.md`: **o estilo misto** (aprovado em 29/10/2026): ele em tela cheia, b-roll em tela cheia e,
  de vez em quando, a tela dividida, sorteados por trecho com regras (rosto em 55% do vídeo, no máximo 6 s
  sem ele). Código em `scripts/misto/`, exemplo em `examples/misto_vsl/`. Use quando ele pedir "o estilo
  misto", "com b-roll", "alternando" ou "igual ao reel de teste". Traz a conferência automática "nada
  sobre o rosto" e a regra do concurso específico (brasão grande na primeira menção e no canto,
  infográficos com os dados, imagens da instituição e da carreira).
- `references/atencao.md`: **o guia de pauta, gancho, título, capa, ponte judicial e chamada** (texto do
  Casil, aprovado em 05/10/2026). Vale sobre `roteiro.md` onde os dois divergirem. Ler antes de qualquer
  pauta, roteiro, gancho, título ou capa. Exemplo aplicado: `examples/guia_atencao/`.
- `references/roteiro.md`: a pauta, a estrutura de 30 a 60 s, a gravação e a publicação, com os
  números da comparação com 14 concorrentes (setembro de 2026). É o guia do Casil para gravar; use
  para conferir a pauta antes de editar e para responder pedidos de roteiro.
- `references/moldes.md`: **vídeo narrado / anúncio sem gravação → moldes.** A voz dele (CASIL, ElevenLabs) narra
  um `roteiro.json` e a tela é toda motion graphics, a partir de uma biblioteca de moldes sorteados (o 1º,
  `dados_judiciais_v1`, é o anúncio da PC PR aprovado em 10/12/2026: "uma biblioteca de moldes e sortear
  aleatoriamente"; o 2º, `plantao_noticia_v1`, plantão de telejornal, aprovado no mesmo dia; o 3º, `virada_candidato_v1`, narrativa de cinema, e o 4º,
  `prova_gabarito_v1`, caderno de prova, também aprovados em 10/12/2026), nas cores do órgão
  (`moldes/temas.json`, comum aos moldes). **Toda narração passa pela conferência automática e pelas correções prévias do
  roteiro** (`moldes.md`, "Conferência da narração"): nunca entregue vídeo com narração reprovada. Um comando: `scripts/narrado/fazer_narrado.py roteiro.json --saida DIR [--previa]`.

## Quando o dono gera o clone no app do HeyGen (09/10/2026)

Ele passou a gerar o clone direto no app (sai cerca de 3 vezes mais barato por minuto que pela API). Todo
texto que for para lá vai com a **configuração do app junto**. O reel da PCMG saiu num look deitado dentro do
quadro em pé (faixas brancas, imagem numa tira de 1080x604) e com "PRÁTICA JURÍDICA" gravado na foto. Ele
pediu: "quando eu fizer um vídeo de Reels, você me dá um prompt em que ele saia no formato vertical. Quando eu
fizer YouTube, no formato horizontal."

| | Reel / Story | YouTube |
|---|---|---|
| Formato | Create > Create a Video > **Portrait (9:16)** | **Landscape (16:9)** |
| Look | **"Terno Bege"** (de frente, de terno) | **"Professional in white shirt"** (o escritório) |
| Motor | Advanced Settings > **Avatar IV** (o app abre no V, que gasta ~50% mais) | Avatar IV |
| Voz | "CASIL" (maiúsculas), ElevenLabs Multilingual v2, Speed 1.1 | "CASIL", Multilingual v2, Speed 1.05, uma cena por bloco (até 1.000 caracteres) |
| Tamanho | a fala inteira com até 5.000 caracteres | a fala inteira com até 5.000 caracteres (mire 4.800): um vídeo só, nunca em partes |

- **Nunca** os looks "Casil in his law office" e "Casil in his professional office": têm "PRÁTICA JURÍDICA" e
  "RECURSO EM CONCURSOS" gravados na foto. Nem o "Terno Bege -- 9" (sentado, só para entrevista).
- Na prévia ele ocupa a tela inteira; faixa em cima e embaixo (reel) ou dos lados (YouTube) é look do formato
  errado.
- **Cole só a fala**: título de cena, colchete de observação e marcação de entonação são lidos em voz alta
  (as marcações [normal]/[empathetic] só valem no motor ElevenLabs V3).
- **Todo roteiro cabe em 5.000 caracteres** (decisão do dono, 09/10/2026: "a partir de agora faça sempre
  vídeos limitando os caracteres ao limite do heygen"). O app corta o texto aí sem avisar: o YouTube da PCMG
  parou em "verificar agora se aquela pontuação..." e ele teve de gerar uma parte 2. Conte com `len()` o texto
  exato que ele vai colar (só a fala) e mire **4.800**, para sobrar folga. Na prática, 5.000 caracteres dão
  ~5:30 de fala no app e ~5 min depois da aceleração 1.1x: é o tamanho máximo de um YouTube. Se o assunto não
  cabe, corte explicação, nunca o gancho, a ponte judicial nem o CTA; ou proponha dois vídeos com assuntos
  separados, cada um completo. Ao entregar o texto, diga a contagem ("4.712 de 5.000 caracteres").
- **Velocidade.** O YouTube da PCMG saiu lento para ele ("passe para velocidade 1.1x"). A edição acelera antes de
  transcrever, para as palavras ficarem nos tempos novos:
  `ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=PTS/1.1,fps=25[v];[0:a]atempo=1.1[a]" -map "[v]" -map "[a]" out.mp4`.
- Baixar o vídeo pronto é grátis: ele aparece em `GET /v3/videos` (título padrão "Vídeo de Avatar").
- O sistema faz isso sozinho no Compor ("Versão para o HeyGen": a lista vem pelo "Formato" do vídeo).

**Na fala, sem ano do concurso e sem nome de autoridade** (o dono, 09/10/2026): "não coloquei o nome do
governador, nem coloquei o ano do concurso, porque os candidatos fazem muita confusão entre o ano de
lançamento do edital e o ano de realização da prova, isso pode nos atrapalhar." Diga o órgão e o cargo ("o
último concurso da Polícia Civil de Minas", "o governador"). Fica só o ano que é o nome pelo qual o candidato
conhece o concurso ("PMERJ 2014"). Isso vale para a fala; a legenda e a descrição podem trazer a fonte com data.

## Regras de pauta (valem para toda edição)

Saíram da medição dos posts do escritório e dos concorrentes; o porquê está em `roteiro.md`.

- **Sempre até 60 segundos, com o cartão final** (decisão de 05/10/2026: "corte para encaixar sempre os
  reels nos 60s"). O `build_timeline.py` aperta as pausas sozinho; se ainda passar, para com o código 3 e
  diz quanto tirar. Aí, liste em `remover` (config.json) a frase de explicação que sai, nunca o gancho, a
  ponte judicial nem a chamada, e avise o Casil do que foi cortado.
- **As cinco conferências de toda edição** (30/11/2026, o dono achou a 1ª edição do reel ConcursosRJ "muito ruim" e
  pediu: "isso tem que entrar no nosso prompt também, para que você passe a fazer essas correções"). Valem aqui e no
  Redes (o motor roda a mesma cópia da skill):
  1. **Nunca cortar no meio de uma frase.** `remover` só leva FRASES INTEIRAS, e a frase de abertura (o gancho) nunca
     sai, nem em parte ("Cortou a minha primeira frase no meio": tinha saído "fica nesse vídeo porque eu tenho um
     recado importantíssimo pra você"). O `build_timeline.py` garante: trecho que pega meia frase cresce até a frase
     inteira, e o que pega a primeira frase é ignorado (`regras.expandir_remover`, imprime o que mudou). Se não couber
     nos 60 s, sai outra frase de explicação inteira, ou o cartão final entra por cima da última frase.
  2. **Cada logo ou brasão de órgão só quando ele fala daquele órgão.** Conferir na prévia e no MP4 final cada
     `insert` e cada infográfico contra a palavra dita no instante ("Se referiu ao concurso da PMERJ usando o logotipo
     da Polícia Civil": o `comp_reel.html` punha em todo insert a imagem do primeiro; corrigido). O build imprime a
     fala de cada insert e avisa brasão que não bate com a fala (`regras.conferir_inserts`, pelo nome
     `badge_<sigla>.png`).
  3. **Regravações saem: só a tentativa boa fica.** Quando ele erra, fica quieto e recomeça a frase, o Whisper com
     `vad_filter` esconde a 1ª tentativa e o silêncio dentro de uma palavra esticada (no ConcursosRJ, "2014" com 6,7 s).
     O `transcribe.py` e o build avisam palavra com mais de 1 s e buraco de mais de 1,5 s dentro de frase, e o
     `transcribe.py` retranscreve esse trecho SEM `vad_filter`. Achou a frase duas vezes: corrija `words.json` e
     `sents.json` com os tempos da tentativa boa e ponha a tentativa errada com o silêncio em `regravacoes`.
  4. **Nada de olhar para o lado.** Depois de cada frase ele baixa os olhos para o roteiro; esses quadros saem e o
     plano termina logo no fim da palavra ("um frame comigo olhando para o lado [...] tem que ser removido esse
     finalzinho"). Rode o `olhar.py` (mede o olhar quadro a quadro) antes do build, que corta das pausas os trechos
     com o olhar fora do normal, sem nunca cortar fala (`regras.aparar_olhar`). Depois confira cada emenda na folha do
     `emendas.py` (quadro com o olhar fora sai com moldura vermelha).
  5. **A abertura (0 a 3 s) é conferida quadro a quadro**: nenhuma forma solta, letra cortada ou texto saindo da
     tela. `render_reel.js timeline.json abertura` grava os 72 quadros e acusa texto fora da tela e bloco pintado (o
     "bloco amarelo" no "P" de "PRESTOU", variação `letra`, foi corrigido no `comp_reel.html`: o degradê do bloco da
     palavra pintava as letras empilhadas na borda esquerda). Olhe os quadros antes do render completo.
- **Gancho nos 3 primeiros segundos: a dor do candidato com o fato e a lacuna** ("Foi considerado inapto
  no psicotécnico? Antes de aceitar esse resultado, confira 3 pontos."). O candidato vem antes da
  instituição (`atencao.md`, §0 a §2). Se a fala não abre assim, o primeiro texto grande dourado faz esse
  papel, com a dor ou o número no título ("INAPTO?", "9 QUESTÕES / ILEGAIS").
- **Ponte judicial quando houver fundamento**: limite da via administrativa → a ilegalidade não some → o
  Judiciário pode controlar a legalidade → análise individual. Só com as frases aprovadas de `atencao.md`
  §5; nunca "só a Justiça resolve" nem promessa de resultado.
- **As falas dele ficam como ele gravou** (30/11/2026, o dono: "Mantenha minhas falas independentemente da
  OAB"). Não corte do áudio nem apague da legenda frase dele por causa do Provimento 205 (gratuidade, resultado
  do escritório). Corte para caber nos 60 s continua valendo, pelas regras de cima; se faltar espaço no fim, o
  cartão final entra por cima da última frase, com o áudio inteiro. O cuidado com a OAB vale para o que nós
  escrevemos: textos grandes, infográficos, legenda do post e anúncio.
- **Aviso de data não é pauta.** Se o vídeo só anuncia um prazo ou resultado ("amanhã sai…"), sugerir
  reescrever o gancho para o que o candidato perde ou pode recuperar (exemplos em `roteiro.md`); os
  posts assim tiveram zero interações.
- **Decisão judicial: de quem é?** (08/10/2026, `atencao.md`, decisões 5 a 8) De cliente nosso, destaque muito grande para
  a vitória judicial do escritório, sem identificar o cliente. De terceiro, notícia com muita esperança para quem não
  ajuizou ("pode estar na mesma situação"), sem promessa. E **nunca** dizer que liminar ou decisão pode cair: tom
  sempre animador, que convence a contratar.
- **Sem gravação, o clone do HeyGen grava**, sempre de frente para a câmera. Reels: "Terno Bege" (`5938d6e63b6d487b842d3832a5bf5eed`,
  terno bege, mármore) é o padrão; também servem "Terno Bege -- 8" (camisa e gravata) e "-- 6" (blazer). YouTube: o
  fundo do escritório (`references/youtube.md`). O sentado olhando para o lado (`f20c93aa…`, "-- 9") é só para entrevista,
  e o "-- 7" tem legenda gravada no vídeo ("pode aderir ao TAC"): fora.
- **Cortes de contexto (08/10/2026).** De 2 a 4 cortes de 2 a 3 s com vídeo ou foto da corporação (tropa em formatura,
  policiais em serviço de longe, viaturas, farda e boina em detalhe), sem rosto identificável, nunca no gancho nem na
  chamada. Só licença PD, CC0 ou CC BY, com o crédito no rodapé (`references/youtube.md`, "Direitos de imagem").
  `scripts/broll.py` encaixa os cortes na fala ANTES da edição; a legenda e os infográficos vêm por cima.
- **Nome do concurso como o candidato fala** (08/10/2026): "PMERJ 2014", nunca "CFSd 2014". A sigla do curso só
  aparece no documento oficial, quando ele estiver na tela.
- **Pronúncia das siglas no clone** (09/10/2026: "A gente não pronuncia P-M-E-R-J. [...] grave isso para todos os
  concursos daqui para frente. Que sejam análogos." e "Pronúncia é 'pemérje'"). A voz do HeyGen soletra sigla em
  maiúsculas; as do Rio em ERJ se leem como uma palavra só, com o acento no "ÉR" e o "je" no fim: PMERJ = "Pemérje",
  PCERJ = "Pecérje", CBMERJ = "Cebemérje"; se o começo já tem vogal, a sigla inteira é palavra (ALERJ = "Alérje",
  UERJ = "Uérje"). As outras (PCMG, PMSP, TJRJ, PPRJ) seguem soletradas. No sistema, `app/services/pronuncia.py`
  (silvapinto-comercial) faz isso sozinho na fala que vai ao HeyGen; num clone pedido à mão, escreva a sigla já
  assim na fala. Só a fala muda: legenda, título e copy continuam com a sigla escrita, e a edição devolve
  "Pemérje"/"Pemérgi" para "PMERJ" na legenda (`corrigir_siglas_faladas`). Sigla nova que fuja da regra: teste na
  voz do clone antes e registre em `FALADAS`. No vídeo narrado (moldes), a fala do roteiro fica com a sigla escrita e
  a voz do ElevenLabs diz a forma aprovada pelo dicionário de pronúncia da conta ("Silva Pinto — siglas",
  `moldes/pronuncia.json`), com `roteiro.pronuncia` para as outras siglas (`references/moldes.md`, "Pronúncia das
  siglas").
- **Prova na tela.** Decisão, edital, gabarito ou trecho de sentença entram como `insert`; a questão do
  caderno entra como cena `prova` em tela cheia (marca-texto, círculo, seta e carimbo na palavra dita, ver
  estilo.md §12). Se ele citar um documento que não veio junto, pedir o arquivo. Nunca questão inventada
  num vídeo publicado: a folha-modelo é só para teste.
- **Título fixo em todo reel** (`titulo` no `config.json`): o assunto ou o grupo afetado, visível do
  início ao encerramento. Com ele, um texto grande de gancho basta na abertura.
- **Copy primeiro.** Se ele mandar a legenda do post, o roteiro do vídeo sai dela (título com virada vira
  o `titulo`, os números viram textos e infográficos). Se o assunto for técnico demais para 60 s,
  propor o formato "Explico na legenda": vídeo de 15 a 30 s com `titulo.chamada` e a copy inteira na
  legenda. Ver `roteiro.md`, seção 0, e `formatos.md`.
- **Estilo sorteado por padrão.** A abertura (texto grande ou brasão central) e a legenda (dourada ou
  caixa dourada) são sorteadas a cada vídeo; o build imprime o que saiu. Se o Casil pedir uma variante
  ("abre com o brasão", "legenda com caixa"), fixar em `estilo` no `config.json` (ver `pipeline.md`). A
  faixa de decisão não é sorteada: entra sempre que o vídeo anuncia uma decisão.
- **O visual sai do assunto quando ele não escolhe** (29/11/2026, o Casil: "Faça como sugeriu. Tanto aqui quanto
  no Redes"). Sem pedido de estilo, escolha assim e diga na entrega qual foi e por quê:
  - **notícia quente** (resultado, convocação, nomeação, prazo, decisão ou liminar que saiu, gabarito, edital novo):
    **dinâmico**;
  - **concurso ou carreira específicos, sem notícia** (o órgão é o assunto e imagem da carreira ajuda): **misto**
    (`references/misto.md`); com o formato deitado, formal, porque o misto sai em pé;
  - **explicação ou orientação** (tese, direito do candidato, como funciona a ação): **formal**.
  O pedido dele vence a regra ("faz no formal", "quero o misto"). No Redes é a opção "Pelo assunto" do Visual do
  vídeo (padrão), com a mesma regra no motor (`visual_pelo_assunto` em motor-conteudo).
- **Dois visuais: formal (padrão) e dinâmico** (`estilo.visual`, estilo.md §11): o dinâmico tem texto
  por trás da pessoa na abertura, legenda que pula com marca-texto, adesivos, palavras que caem, clarões e efeitos
  sonoros, com a câmera do formal (24/11/2026: os cortes por frase e os zooms foram rejeitados, "interrompendo muito
  a minha fala"; ver estilo.md §11 e §13). Usar quando o Casil pedir ("mais dinâmico", "menos formal")
  ou quando o Redes mandar; rodar o `recortar.py` antes do build.
- **Nada sobre o rosto.** O build acha o rosto e tira o título de cima da cabeça e a legenda de cima do
  queixo (imprime o que mudou). Conferir na prévia: a etiqueta "Explico na legenda" na testa foi
  reclamação do Casil (02/10/2026), e a etiqueta "ELIMINADO NO CONCURSO?" na cabeça dele, de novo, no
  reel de teste de 29/10/2026. No estilo misto, `render.js conferir` acusa isso sozinho. Selfie de perto (queixo abaixo de 1140 px): o zoom parte do queixo e o
  vídeo sobe até o rosto terminar em 1140 px, com a cabeça abaixo de 120 px; legenda, textos grandes e
  cenas ficam embaixo dele ("os elementos estão sempre sobrepondo meu rosto", 13/10/2026). `"subir"` no
  config.json fixa quantos px.
- **Concurso específico = brasão + dados + imagens da instituição** (29/10/2026: "quando falarmos de um
  concurso específico, termos infográficos, brasão da instituição, e b-rolls relacionados com aquela
  instituição e a carreira"). Vale para qualquer estilo; no misto, ver `misto.md`.
- **Logo grande no primeiro segundo** quando a abertura é com brasão: ele entra grande no centro da
  metade inferior e só depois voa para o canto.
- **A metade inferior sempre ocupada.** Os infográficos sincronizados com a fala são o diferencial do
  escritório (nenhum concorrente usa). Planejar uma cena para cada trecho de argumento, inclusive a
  `faixa` de decisão quando houver decisão, e não deixar a parte de baixo vazia por mais de 2 s fora da
  abertura, dos textos grandes e do encerramento (o build avisa).
- **Em pé por padrão.** Deitado só quando o Casil pedir (o teleprompter do Redes tem a opção): mesmos
  elementos, com o rosto no centro, a legenda embaixo e textos grandes, infográficos e o brasão da
  abertura no painel da direita.
- **Um CTA principal por vídeo, escolhido pelo objetivo** (`atencao.md` §8): alcance ("manda para quem fez a
  prova com você"), autoridade ("salva"), lead ("comenta PSICOTÉCNICO e eu te envio os 3 pontos por escrito",
  só com material que exista) ou tráfego pago. Nunca dois no mesmo fechamento. O cartão final com o WhatsApp
  fica sempre, como assinatura (decisão de 05/10/2026).
- **Logo do escritório é sempre a arte oficial** (`assets/brand/logo_lockup.png`: brasão SP + SILVA PINTO na
  letra da marca + ADVOCACIA), no canto e no cartão final. Nunca o nome digitado em outra fonte.
- **Brasão do órgão em tudo**: canto, abertura e capa (decisão de 05/10/2026), sem fazer a peça parecer
  comunicação oficial.
- **Entregar pronto para publicar**: o reel do IASES foi ao ar sem a edição. Na entrega, lembrar que
  é o `reel_web.mp4` que deve subir, com a primeira linha da legenda igual ao gancho.
- **Todo vídeo pronto vai para a biblioteca "Vídeos do escritório"**
  (https://claude.ai/artifact/1LizvJYdUDX6gPT6KyzW99, decisão de 10/10/2026). A máquina da sessão é
  apagada quando fica parada, o chat só manda arquivo até 30 MB e o app do Android não salva vídeo
  grande vindo do chat: assim se perderam os originais de 04 e 06/10. Ao entregar:
  - ler a página (Artifact, `action: "read"` com a URL);
  - pôr o cartão do vídeo no topo da grade (o mais novo primeiro), com capa e legenda;
  - publicar na mesma URL, com o vídeo em `v/` e a capa em `c/` por `files` (os que já estão lá
    ficam);
  - mandar o link.

  Vídeo de até 15 MB entra inteiro. Acima disso, vai numa página própria, com o vídeo em partes de
  14 MiB juntadas no navegador, e o cartão da biblioteca aponta para ela. Modelo: o kit do YouTube
  da PCMG, https://claude.ai/artifact/PAXzb8SZq7YxSBRYYov1N8.

## Fluxo

1. **Obter o vídeo.** Drive: `curl` em duas etapas (ver pipeline.md). Google Photos: seguir o link
   curto, pegar a URL `lh3.googleusercontent.com/pw/...` do HTML e baixar com o sufixo `=dv`.
   Conferir com ffprobe se é filmagem bruta (ideal) ou uma exportação já editada com legendas e
   brasão gravados (aí entram `delogo`, `crop`, `frame_replace`, ver pipeline.md).
   **Obter a logo do órgão do concurso** (ele quer sempre a logo da instituição que oferece as
   vagas: PMERJ, IASES, TJRJ...). Buscar no site oficial do órgão um PNG com fundo transparente;
   recortar para símbolo + sigla, e se a grafia for escura acrescentar um brilho branco suave atrás
   (receita em pipeline.md). Ela entra como `badge` (canto superior direito) e como `insert` na
   primeira vez que ele cita o órgão. Se não achar, pedir o arquivo antes de renderizar.
2. **Transcrever e extrair quadros** com `scripts/transcribe.py` e `scripts/extract_frames.py`.
   Olhar uma folha de contatos dos quadros: onde está o rosto, o que aparece embaixo (é onde ficam
   os infográficos), se há gestos. Ler as suspeitas de regravação que o `transcribe.py` imprime e tirar a
   tentativa errada (`regravacoes`). Rodar o `olhar.py` (o olhar quadro a quadro, para o build cortar o olhar
   para o lado das pausas).
3. **Roteirizar a edição** lendo a transcrição: escolher 3 ou 4 frases para texto grande (gancho da
   abertura em duas partes e os maiores momentos), um infográfico por trecho de argumento (números
   viram `counter` ou `sum`, passos viram `list`, prazos viram `timeline`, frases de efeito viram
   `text`, fechamento vira `cta`), e as palavras fortes que recebem zoom-hit. Escrever o `config.json`
   com âncoras por palavra, usando `examples/pmerj/config.json` como modelo. Filmagem bruta pode usar
   `"framings": [1.0, 1.2, 1.0, 1.4, ...]`; se o rosto já ocupa boa parte do quadro (selfie no
   carro, celular perto), ficar em 1.0/1.1/1.2 para não cair no "só a cabeça" que ele rejeitou.
4. **Montar e conferir prévias** com `build_timeline.py` e `render_reel.js ... preview`. Verificar:
   acentos inteiros nos textos dourados, halo da legenda colado no texto, infográfico sem cobrir o
   rosto, brasão pequeno, nada opaco. E as cinco conferências: frase de abertura inteira, cada insert e
   cada infográfico contra a palavra dita (prévia no meio de cada insert), nenhuma regravação, a folha do
   `emendas.py` sem olhar para o lado e a abertura quadro a quadro (`render_reel.js ... abertura`).
5. **Render completo em segundo plano**, depois `assemble.py`. Extrair folha de contatos do MP4 e
   conferir de novo antes de entregar: os quadros de 0 a 3 s um a um, o quadro de cada insert e de cada
   emenda.
6. **Entregar** o `reel_web.mp4` pela biblioteca (regra acima) e mandar o link. Pelo chat, só a
   prévia que caiba em 30 MB. Dizer o que ficou como paliativo e o que a filmagem resolveria.
7. **Enviar ao Redes** (27/11/2026, o dono: "o editor de vídeo já enviar o vídeo pronto para o Redes, sem
   que eu precise baixar o vídeo e fazer o upload lá"). Com o reel aprovado, mande o MP4 final ao sistema:

   ```sh
   curl -sS -X POST https://silvapinto-comercial.onrender.com/api/redes/video-pronto \
     -H "X-Redes-Video-Token: chave-injetada" \
     -F "arquivo=@reel_web.mp4;type=video/mp4" \
     --form-string "titulo=<o assunto do vídeo>" \
     --form-string "concurso=<ex.: PMES 2026>" \
     --form-string "legenda=<a legenda, se já estiver pronta>" \
     --form-string "anuncio_titulo=<o título do anúncio, pela transcrição>" \
     --form-string "anuncio_texto=<o texto principal do anúncio, pela transcrição>" \
     --form-string "destino=os dois"
   ```

   O valor do cabeçalho é um marcador: o segredo de rede do ambiente põe a chave de verdade. **Nunca escreva
   a chave** no comando, em arquivo ou na conversa. **`destino` é sempre `os dois`** (o dono, 27/11/2026: o
   mesmo vídeo vai ao tráfego pago e às postagens do feed, como reel; ele descarta o que não quiser, em
   cada lugar). O `titulo` não repete o concurso (o Redes já junta os dois: "PCERJ 2021 — …" só quando o
   título não começa por ele).

   **A copy do anúncio sai da TRANSCRIÇÃO** (27/11/2026, o dono, sobre o anúncio do PCERJ 2021 que falava
   de "17 questões" num vídeo sobre 3 convocações: "o título e o texto nao tem nada a ver com isso"):
   `anuncio_titulo` (até 125 letras) e `anuncio_texto` (até 600, em 2 ou 3 parágrafos curtos) dizem **só o
   que o dono disse no vídeo**, com os números e os fatos dele, e nenhum outro. As regras da Meta e do
   manual de tráfego valem: nada de promessa de resultado ("garantido", "você vai passar", "com
   certeza"), nada de chamar para contratar nem de "WhatsApp"/"fale com" (quem chama é o botão do
   anúncio), e nada que aponte atributo pessoal de quem lê (cor, raça, deficiência, saúde; na
   heteroidentificação, PcD, saúde e psicológica, nada de "você"). A urgência pode entrar, se o dono a
   disse. `anuncio_descricao` (até 125) é opcional. Sem os campos, o sistema usa o título e a legenda do
   vídeo; com a copy recusada pela conferência, também.
   Respostas: **200** entrou (passe ao dono o `editor` e os `avisos` do JSON; quem revisa e publica é ele,
   no Editor); **401** a chave não chegou ou mudou (o dono confere o segredo de rede do ambiente: host
   `silvapinto-comercial.onrender.com`, cabeçalho `X-Redes-Video-Token`, sem prefixo); **413** acima de
   500 MB; **415** não é MP4; **503** a entrada está desligada (o dono gera a chave em
   `/marketing/redes/video-pronto/chave`). Nada é publicado por este envio.

## Texto dos overlays

Português do Brasil, tom do escritório (ver `post-blog-silvapinto`): "pode ser possível", "em
muitos casos", nunca promessa de resultado. Títulos em caixa alta curtos (2 linhas de até 12
caracteres cada em Bebas 190 px; até 16 em `size: "small"`). Kickers em minúsculas, 2 a 5 palavras.
Dados fixos: WhatsApp `wa.me/5521993996262`, OAB/RJ 189.781, aviso do Provimento 205/2021 no
encerramento (já embutido em `comp_reel.html`).

## Quando o pedido é outro

- "Me dá uma pauta / um roteiro / o que eu gravo": responder na ordem de `atencao.md` (dor → fato →
  lacuna → explicação → limite administrativo → ponte judicial → um CTA), com as falas prontas, o tempo
  de cada bloco (o Reels inteiro em até 60 s), o título, a sugestão de capa (emoção, metáfora, carreira,
  brasão) e o filtro editorial (§12) conferido. Modelo: `examples/guia_atencao/pacote_psicotecnico_pmerj2014.md`.

- "Faz um vídeo narrado / um anúncio sem gravação / com a minha voz": `references/moldes.md` (roteiro.json com as
  cenas e as falas, prévia, depois o vídeo com `--audio` para não pagar a voz de novo).
- "Analisa o estilo desse vídeo": `scripts/analyze_ref.py` (ver pipeline.md) e atualizar
  `references/estilo.md` com os números medidos.
- "Muda só X no reel": editar o `config.json` do projeto, rodar `build_timeline.py` e renderizar só o
  intervalo afetado com `render_reel.js ... frames "t0,t1"`, depois `assemble.py`.
- Logo empilhada oficial em arquivo: substituir o bloco `.logo` em `comp_reel.html` por uma `<img>`.
