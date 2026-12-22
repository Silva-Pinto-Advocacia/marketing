"""Conferência automática da narração (o dono, 22/12/2026: "Tem como prevenir esses erros? Eles têm sido frequentes" e
"Faça isso. Esse será nosso padrão. E coloque no prompt as conferências e correções prévias").

antes_de_narrar(roteiro) -> avisos sobre trechos que já deram problema (moldes/cuidados_fala.json), antes de gastar crédito.
conferir(audio, alinhamento, ...) -> frases em que a transcrição não bate com o texto. A frase só é reprovada se falhar duas
vezes: na transcrição do áudio inteiro e na do trecho sozinho (o Whisper também erra).
consertar(...) -> gera de novo SÓ a frase reprovada (até 3 tomadas, com a vizinhança como contexto), escolhe a primeira
que passa e emenda na pausa, corrigindo os tempos de todas as palavras seguintes.
A transcrição pega palavra errada, trocada ou engolida. NÃO pega entonação nem sotaque: ouvir continua necessário.
"""
import base64
import difflib
import json
import re
import subprocess
import unicodedata
from pathlib import Path

CUIDADOS = Path(__file__).resolve().parent.parent.parent / 'moldes' / 'cuidados_fala.json'
TAG = re.compile(r'<[^<>]*>')
KS, KE = 'character_start_times_seconds', 'character_end_times_seconds'
FOLGA = 0.05


# ---------------------------------------------------------------- antes de narrar
def antes_de_narrar(roteiro):
    try:
        regras = json.loads(CUIDADOS.read_text(encoding='utf-8'))['regras']
    except FileNotFoundError:
        regras = []
    out = []
    for i, c in enumerate(roteiro['cenas'], 1):
        for r in regras:
            m = re.search(r['padrao'], c['fala'])
            if m:
                out.append(f'cena {i}, "{m.group(0).strip()}": {r["motivo"]} -> {r["troca"]}')
    return out


# ---------------------------------------------------------------- comparação
_UN = ('zero um dois tres quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete '
       'dezoito dezenove').split()
_DZ = '. . vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
_CT = '. cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()


def por_extenso(n):
    if n < 20:
        return _UN[n]
    if n < 100:
        return _DZ[n // 10] + (' e ' + _UN[n % 10] if n % 10 else '')
    if n == 100:
        return 'cem'
    if n < 1000:
        return _CT[n // 100] + (' e ' + por_extenso(n % 100) if n % 100 else '')
    if n < 1000000:
        m, r = divmod(n, 1000)
        liga = ' e ' if r and (r < 100 or r % 100 == 0) else ' '
        return ('mil' if m == 1 else por_extenso(m) + ' mil') + (liga + por_extenso(r) if r else '')
    return str(n)


def _sem_acento(s):
    return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(ch) != 'Mn')


def normalizar(s, siglas=None):
    """Texto -> palavras comparáveis: sem tag, acento e pontuação, número por extenso, sigla falada = sigla escrita."""
    s = _sem_acento(TAG.sub(' ', s))
    s = re.sub(r'(?<=\d)\.(?=\d{3}\b)', '', s)
    s = s.replace('%', ' por cento ').replace('º', '').replace('ª', '')
    s = re.sub(r'(\d+)/(\d+)', r'\1 de \2', s)
    s = re.sub(r'\d+', lambda m: ' ' + por_extenso(int(m.group(0))) + ' ', s)
    s = ' ' + ' '.join(re.sub(r'[^a-z\s]', ' ', s).split()) + ' '
    for falada, escrita in sorted((siglas or {}).items(), key=lambda x: -len(x[0])):
        s = s.replace(f' {falada} ', f' {escrita} ')
    return s.replace(' catorze ', ' quatorze ').split()


def mapa_siglas(formas):
    """{sigla: [formas faladas]} -> {forma falada normalizada: sigla normalizada}."""
    out = {}
    for sigla, fs in formas.items():
        alvo = ' '.join(normalizar(sigla))
        for f in fs:
            out[' '.join(normalizar(f))] = alvo
    return out


def diferencas(esperado, ouvido, siglas=None):
    """Trechos que não batem. Tolera só a grafia do Whisper: a mesma sequência de letras ("a gente"/"agente") ou UMA palavra
    muito parecida (papiloscopista/papeloscopista); sigla fica mais frouxa, porque ele a escreve de vários jeitos."""
    a, b = normalizar(esperado, siglas), normalizar(ouvido, siglas)
    conhecidas = set((siglas or {}).values())
    ruins = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        x, y = a[i1:i2], b[j1:j2]
        if len(x) + len(y) == 1 and (x + y)[0] in ('a', 'e', 'o'):
            continue  # vogal solta a mais ou a menos: elisão da fala ou grafia do Whisper
        jx, jy = ''.join(x), ''.join(y)
        r = difflib.SequenceMatcher(None, jx, jy, autojunk=False).ratio()
        if jx == jy or (len(x) == len(y) == 1 and len(jx) >= 6 and r >= 0.85) or (y and conhecidas & set(' '.join(x).split()) and r >= 0.4):
            continue
        ruins.append((' '.join(x) or '(nada)', ' '.join(y) or '(nada)'))
    return ruins


# ---------------------------------------------------------------- frases do alinhamento
def frases(chars):
    """[(início, fim)] em caracteres. Frase com menos de 4 palavras anda junto com a seguinte (sozinha, a voz trava)."""
    limpo = TAG.sub(lambda m: ' ' * len(m.group(0)), chars)
    cortes = [m.end() for m in re.finditer(r'[.!?…]+(?=\s|$)', limpo)]
    if not cortes or limpo[cortes[-1]:].strip():
        cortes.append(len(chars))
    out, ini = [], 0
    for k, fim in enumerate(cortes):
        if len(limpo[ini:fim].split()) < 4 and k < len(cortes) - 1:
            continue
        while ini < fim and chars[ini].isspace():
            ini += 1
        out.append((ini, fim)); ini = fim
    if ini < len(chars.rstrip()) and out:
        out[-1] = (out[-1][0], len(chars.rstrip()))
    return out


_modelo = None


def _whisper():
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel('small', compute_type='int8')
    return _modelo


def transcrever(audio):
    return ' '.join(s.text.strip() for s in _whisper().transcribe(str(audio), language='pt')[0])


def _ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


def _recorte(audio, ini, fim, saida):
    _ff('-i', audio, '-ss', f'{max(0, ini):.3f}', '-to', f'{fim:.3f}', '-ac', 1, '-ar', 16000, saida)


def _limites(al, i, f):
    """Segundos em que a frase [i, f) começa e termina no áudio (sem contar as tags)."""
    s, e = al[KS], al[KE]
    fim = f - 1
    while fim > i and al['characters'][fim] in ' .,!?…:;':
        fim -= 1
    return s[i], e[fim]


def conferir(audio, al, siglas, adir):
    """-> (frases reprovadas [{i, f, texto, inicio, dif}], transcrição). Lista vazia = narração limpa."""
    chars = ''.join(al['characters'])
    trans = transcrever(audio)
    if not diferencas(chars, trans, siglas):
        return [], trans
    ruins = []
    fs = frases(chars)
    for k, (i, f) in enumerate(fs):
        t0, t1 = _limites(al, i, f)
        prox = al[KS][fs[k + 1][0]] if k + 1 < len(fs) else t1 + 0.6
        clip = Path(adir) / 'conf_trecho.wav'
        _recorte(audio, t0 - 0.05, min(t1 + 0.35, prox), clip)
        d = diferencas(chars[i:f], transcrever(clip), siglas)
        # reprovada só se o erro também está na transcrição do áudio inteiro
        if d and ' '.join(normalizar(chars[i:f], siglas)) not in ' '.join(normalizar(trans, siglas)):
            ruins.append({'i': i, 'f': f, 'texto': TAG.sub('', chars[i:f]).strip(), 'inicio': round(t0, 1), 'dif': d})
    return ruins, trans


# ---------------------------------------------------------------- conserto
def _volume(arq):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(arq), '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    try:
        return float(err.split('I:')[-1].split()[0])
    except (IndexError, ValueError):
        return None


def emendar(resp, i, f, novo, adir):
    """Troca os caracteres [i, f) da narração pelo áudio e pelos tempos de `novo` (mesmo texto), mantendo a pausa seguinte."""
    adir = Path(adir)
    al, an = resp['alignment'], novo['alignment']
    n = f - i
    velho, tomada = adir / 'emenda_velho.mp3', adir / 'emenda_novo.mp3'
    velho.write_bytes(base64.b64decode(resp['audio_base64'])); tomada.write_bytes(base64.b64decode(novo['audio_base64']))
    ini, fim = _limites(al, i, f)
    a = max(0.0, ini - FOLGA)
    tem_depois = f < len(''.join(al['characters']).rstrip())
    j = f
    while tem_depois and al['characters'][j].isspace():
        j += 1
    b = al[KS][j] - FOLGA if tem_depois else None
    ni, nf = _limites(an, 0, n)
    na = max(0.0, ni - FOLGA)
    dur = (nf - na) + (max(0.05, b - fim) if tem_depois else 0.4)
    va, vb = _volume(velho), _volume(tomada)
    g = max(-4.0, min(4.0, va - vb)) if va is not None and vb is not None and vb > -60 else 0.0
    fmt = 'aformat=sample_rates=44100:channel_layouts=mono'
    partes, filtros = [], []
    if a > 0.02:
        filtros.append(f'[0:a]atrim=0:{a:.3f},asetpts=N/SR/TB,{fmt}[p0]'); partes.append('[p0]')
    filtros.append(f'[1:a]atrim={na:.3f}:{nf + 0.12 if tem_depois else na + dur:.3f},asetpts=N/SR/TB,{fmt},volume={g:.2f}dB,'
                   f'afade=t=in:d=0.015,apad=whole_dur={dur:.3f},atrim=0:{dur:.3f}[p1]'); partes.append('[p1]')
    if tem_depois:
        filtros.append(f'[0:a]atrim=start={b:.3f},asetpts=N/SR/TB,{fmt}[p2]'); partes.append('[p2]')
    saida = adir / 'emenda.mp3'
    _ff('-i', velho, '-i', tomada, '-filter_complex', ';'.join(filtros) + ';' + ''.join(partes) + f'concat=n={len(partes)}:v=0:a=1[o]',
        '-map', '[o]', '-c:a', 'libmp3lame', '-b:a', '192k', saida)
    a = a if a > 0.02 else 0.0
    passo = (a + dur - b) if tem_depois else 0.0
    out = {'characters': al['characters'][:i] + an['characters'][:n] + al['characters'][f:]}
    for k in (KS, KE):
        out[k] = ([min(x, a) if k == KE else x for x in al[k][:i]] + [round(x - na + a, 3) for x in an[k][:n]]
                  + [round(x + passo, 3) if x >= (b or 0) else round(a + dur, 3) for x in al[k][f:]])
    r = {**resp, 'audio_base64': base64.b64encode(saida.read_bytes()).decode(), 'alignment': out, 'normalized_alignment': None}
    for x in (velho, tomada, saida):
        x.unlink()
    return r


def conferir_e_consertar(resp, gerar, siglas, adir, log=print, tomadas=3):
    """gerar(texto, antes, depois, pasta) -> resposta do ElevenLabs só com `texto`. -> (resp, relatório)."""
    adir = Path(adir)
    audio = adir / 'conf.mp3'
    audio.write_bytes(base64.b64decode(resp['audio_base64']))
    ruins, trans = conferir(audio, resp['alignment'], siglas, adir)
    rel = {'transcricao_inicial': trans, 'reprovadas': [], 'status': 'limpa'}
    for q in reversed(ruins):  # de trás para a frente: os índices de caractere das anteriores não mudam
        log(f'conferência: {q["inicio"]} s, "{q["texto"][:60]}": ' + '; '.join(f'era "{x}", saiu "{y}"' for x, y in q['dif']))
        chars = ''.join(resp['alignment']['characters'])
        ok = False
        for t in range(1, tomadas + 1):
            pasta = adir / f'conserto_{q["i"]}_{t}'; pasta.mkdir(exist_ok=True)
            novo = gerar(chars[q['i']:q['f']], chars[:q['i']], chars[q['f']:], pasta)
            tom = pasta / 'tomada.mp3'; tom.write_bytes(base64.b64decode(novo['audio_base64']))
            d = diferencas(q['texto'], transcrever(tom), siglas)
            if not d and len(novo['alignment']['characters']) >= q['f'] - q['i']:
                resp = emendar(resp, q['i'], q['f'], novo, adir); ok = True
                log(f'conferência: frase consertada na tomada {t}')
                break
        rel['reprovadas'].append({**{k: q[k] for k in ('texto', 'inicio', 'dif')}, 'consertada': ok, 'tomadas': t})
    if ruins:
        audio.write_bytes(base64.b64decode(resp['audio_base64']))
        final, trans = conferir(audio, resp['alignment'], siglas, adir)
        rel['transcricao_final'] = trans
        rel['pendentes'] = [{k: q[k] for k in ('texto', 'inicio', 'dif')} for q in final]
        rel['status'] = 'reprovada' if final else 'consertada'
    return resp, rel
