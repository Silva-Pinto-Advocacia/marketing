"""Conferencias da fala e da imagem que o build_timeline.py aplica sozinho (regras de 30/11/2026, reel ConcursosRJ).

O dono achou a 1a edicao "muito ruim" e apontou cinco erros; quatro viraram codigo aqui:
- "Cortou a minha primeira frase no meio": `expandir_remover` so tira FRASES INTEIRAS e nunca a primeira (o gancho).
- "Gravei 2 vezes a mesma frase [...] voce manteve os segundos de silencio": o Whisper com vad_filter esconde a
  tentativa errada dentro de uma palavra esticada. `suspeitas_de_regravacao` acha palavra com mais de 1 s e buraco de
  mais de 1,5 s dentro da frase; a tentativa errada e o silencio saem por `regravacoes` no config.json.
- "Um frame comigo olhando para o lado [...] olhando para o texto": `trechos_de_olhar` + `aparar_olhar` tiram das
  pausas os quadros em que ele desvia o olhar (medido pelo olhar.py), terminando o plano logo no fim da palavra.
- "Se referiu ao concurso da PMERJ usando o logotipo da Policia Civil": `conferir_inserts` compara o brasao de cada
  insert com a palavra dita naquele instante.
Funcoes puras (sem arquivo, sem ffmpeg), com teste em motor-conteudo/tests/test_reel_regras.py.
"""
import re
import unicodedata

FIM_DE_FRASE = re.compile(r"[.!?…]+[\"')\]]*$")


def _n(x):
    x = unicodedata.normalize("NFD", str(x or "").lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in x if unicodedata.category(c) != "Mn"))


def frases(words):
    """As frases da fala como pares (i0, i1) de indices de palavras, inclusive, pela pontuacao do Whisper (. ! ?)."""
    out, i0 = [], 0
    for i, w in enumerate(words):
        if FIM_DE_FRASE.search(w["w"].strip()) or i == len(words) - 1:
            out.append((i0, i)); i0 = i + 1
    return out


def expandir_remover(trechos, words):
    """`remover` so com frases inteiras: cada trecho cresce ate o inicio e o fim das frases que ele toca, e o que pegar
    a primeira frase (o gancho) nao sai. Devolve (trechos em segundos do video original, avisos)."""
    fr, out, avisos = frases(words), [], []
    for t in trechos or []:
        a, b = float(t[0]), float(t[1])
        idx = [i for i, w in enumerate(words) if a - 0.05 <= w["s"] and w["e"] <= b + 0.05]
        if not idx:
            avisos.append(f"remover {a:.2f}-{b:.2f}s: nenhuma palavra dentro, ignorado"); continue
        j0 = next(f[0] for f in fr if f[0] <= idx[0] <= f[1])
        j1 = next(f[1] for f in fr if f[0] <= idx[-1] <= f[1])
        if j0 == 0:
            avisos.append(f"remover {a:.2f}-{b:.2f}s pega a frase de abertura (o gancho), que nunca sai: ignorado"); continue
        if (j0, j1) != (idx[0], idx[-1]):
            avisos.append(f"remover {a:.2f}-{b:.2f}s cortava frase no meio: vira {words[j0]['s']:.2f}-{words[j1]['e']:.2f}s "
                          f"(\"{' '.join(w['w'] for w in words[j0:j1 + 1])[:90]}\")")
        out.append([words[j0]["s"], words[j1]["e"]])
    return out, avisos


def tirar_trechos(words, trechos):
    """As palavras que ficam fora dos trechos ([[ini, fim], ...] em segundos)."""
    return [w for w in words if not any(a - 0.05 <= w["s"] and w["e"] <= b + 0.05 for a, b in trechos)]


def suspeitas_de_regravacao(words, dur_max=1.0, buraco_max=1.5):
    """Indicios de uma tentativa errada escondida pelo vad_filter: palavra com mais de `dur_max` s ou buraco de mais
    de `buraco_max` s DENTRO da frase (a palavra anterior nao fecha frase). Devolve [(ini, fim, motivo)]."""
    out = []
    for i, w in enumerate(words):
        if w["e"] - w["s"] > dur_max:
            out.append((w["s"], w["e"], f"\"{w['w']}\" dura {w['e'] - w['s']:.1f}s"))
        if i and w["s"] - words[i - 1]["e"] > buraco_max and not FIM_DE_FRASE.search(words[i - 1]["w"].strip()):
            out.append((words[i - 1]["e"], w["s"], f"buraco de {w['s'] - words[i - 1]['e']:.1f}s entre \"{words[i - 1]['w']}\" e \"{w['w']}\""))
    return out


def trechos_de_olhar(olhar, limiar=0.3, min_quadros=2):
    """Os trechos (segundos do video original) em que o olhar sai do normal dele: |h - mediana| > limiar por pelo
    menos `min_quadros` quadros seguidos. `olhar` e o olhar.json ({"fps", "h": [...]})."""
    h, fps = olhar.get("h") or [], olhar.get("fps", 24)
    vals = sorted(x for x in h if x is not None)
    if len(vals) < 10:
        return []
    med = vals[len(vals) // 2]
    fora = [x is not None and abs(x - med) > limiar for x in h]
    out, i = [], 0
    while i < len(fora):
        if fora[i]:
            j = i
            while j < len(fora) and fora[j]: j += 1
            if j - i >= min_quadros: out.append((i / fps, j / fps))
            i = j
        else:
            i += 1
    return out


def aparar_olhar(segs, words, olhares, silencio=None, minimo=0.08):
    """Tira dos trechos da EDL ([[ini, fim], ...] em segundos do original) os momentos em que ele olha para o lado
    fora da fala. A fala nunca e cortada; o fim de uma palavra que o Whisper esticou sobre o olhar para o lado so sai
    se `silencio(t0, t1)` disser que ali ja nao ha voz (sem a funcao, vale o fim da palavra). Devolve os trechos novos."""
    fala = []
    for w in words:
        s, e = w["s"], w["e"]
        for a, b in olhares:
            if s + 0.15 < a < e and silencio and silencio(a, e): e = a
        fala.append((s, e))
    cortes = []
    for a, b in olhares:
        partes = [(a, b)]
        for s, e in fala:
            nov = []
            for x, y in partes:
                if e <= x or s >= y: nov.append((x, y)); continue
                if x < s: nov.append((x, s))
                if e < y: nov.append((e, y))
            partes = nov
        cortes += [(x, y) for x, y in partes if y - x >= minimo]
    out = []
    for s0, s1 in segs:
        pedacos = [[s0, s1]]
        for a, b in cortes:
            nov = []
            for x, y in pedacos:
                if b <= x or a >= y: nov.append([x, y]); continue
                if a > x: nov.append([x, a])
                if b < y: nov.append([b, y])
            pedacos = nov
        out += [p for p in pedacos if p[1] - p[0] >= minimo]
    return out


# siglas do brasao (pelo nome do arquivo: badge_pcerj.png) e o que ele fala quando cita o orgao
ORGAOS = {
    "pcerj": ["policia civil", "pcerj", "pecerje"], "pmerj": ["pmerj", "policia militar", "pemerje", "pemerge"],
    "cbmerj": ["bombeiro", "cbmerj"], "degase": ["degase"], "tjrj": ["tribunal de justica", "tjrj"],
    "pcmg": ["policia civil", "pcmg"], "pmes": ["pmes", "policia militar"], "iases": ["iases"],
    "rj": ["rio de janeiro", "estado do rio", "estado"], "seap": ["seap", "policia penal"], "ppgrj": ["policia penal"],
}


def conferir_inserts(inserts, words, janela=1.5):
    """Cada brasao so aparece quando ele fala daquele orgao: o nome do arquivo do insert (badge_<sigla>.png) contra as
    palavras ditas de `janela` s antes a `janela` s depois do instante. Devolve os avisos (lista vazia = tudo certo).
    `inserts` e `words` na mesma linha do tempo."""
    avisos = []
    for ins in inserts:
        nome = _n(re.sub(r"\.[a-z0-9]+$", "", str(ins["img"]).replace("\\", "/").split("/")[-1].lower()))
        sigla = re.sub(r"^(badge|brasao|logo)\s*", "", nome.replace("_", " ").replace("-", " ")).strip().split(" ")[0]
        alvo = ORGAOS.get(sigla, [sigla])
        perto = " ".join(_n(w["w"]) for w in words if w["e"] >= ins["t"] - janela and w["s"] <= ins["t"] + janela)
        if not any(a in f" {perto} " or a in perto for a in alvo):
            avisos.append(f"insert {sigla.upper()} em {ins['t']:.2f}s, mas a fala ali e \"{perto}\": brasao do orgao errado?")
    return avisos
