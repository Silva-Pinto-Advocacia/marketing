#!/usr/bin/env python3
"""Vídeo narrado (anúncio sem gravação) a partir de um roteiro.json e de um molde da biblioteca.

    python3 fazer_narrado.py roteiro.json --saida DIR [--molde auto|<id>] [--formatos 9x16,4x5] [--previa]
                             [--audio resp.json | --audio raw.mp3 --alinhamento align.json]
                             [--tempos "0.5,3,9"] [--paginas 3] [--semente N]

Passos: escolhe o molde (sorteio por padrão, ver references/moldes.md) -> narração no ElevenLabs com
timestamps por caractere (voz CASIL, versão E: aquecimento cortado + previous_text; dicionário de pronúncia das
siglas da conta, moldes/pronuncia.json; a chave entra pelo proxy, nunca no código) -> conferência: transcreve, compara com o texto e
regrava só a frase errada (conferencia.py; o vídeo não é montado se ela não passar) -> corta silêncios acima de 0,35 s
-> masterização da voz (passa-altas, presença, de-esser, compressor; "voz": {"masterizacao": false} desliga)
-> palavras com tempo e cena -> eventos de som tirados da página -> efeitos e mixagem ->
render no Chromium (quadros divididos entre abas); com a masterização, a mixagem sai em -16 LUFS e pico real
<= -1,5 dBTP -> MP4 H.264 High yuv420p + AAC 48 kHz, +faststart ->
folha de contatos. Com --previa, só PNGs e a folha (sem o render completo).
Com --audio, reaproveita uma narração já gerada (não chama o ElevenLabs).
"""
import argparse
import base64
import datetime as dt
import json
import os
import random
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SKILL = AQUI.parent.parent
MOLDES = SKILL / 'moldes'
sys.path.insert(0, str(AQUI))
import conferencia  # noqa: E402
import som  # noqa: E402

HIST_PADRAO = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'reel-silvapinto' / 'moldes_historico.json'
VOZ_PADRAO = {'voice_id': 'NfCMnQZOo8WgX2GhT66A', 'model_id': 'eleven_multilingual_v2', 'speed': 1.1,
              'stability': 0.4, 'similarity_boost': 0.75, 'style': 0.0}
# Estabilidade 0,40 e similaridade 0,75 desde 22/12/2026 (antes 0,50 e 0,80): o dono ouviu seis versões e ficou com a 6,
# "de resto ficou perfeita... Esse será nosso padrão". O erro dela ("minha equipe") virou a conferencia.py.
# Versão E (o dono, 12/12/2026, depois do teste A/B: "Gostei mais da E"). Sem isso "as primeiras frases ficam bem
# ruins. A pronúncia é incorreta, um pouco travada... ao longo do texto ele melhora na pronúncia e também na
# entonação". Duas coisas, configuráveis por roteiro em "voz" (false desliga):
#  - aquecimento: uma frase dita ANTES do texto, para a voz já entrar "aquecida"; depois o áudio é cortado ~0,05 s
#    antes do 1º caractere do texto de verdade e os timestamps são deslocados (legendas e âncoras seguem certas);
#  - texto_anterior: o previous_text do ElevenLabs (não é falado, só condiciona a entonação).
AQUECIMENTO_PADRAO = 'Olá, tudo bem? Hoje eu tenho uma notícia importante para quem fez concurso. '
TEXTO_ANTERIOR_PADRAO = 'Pessoal, presta atenção, porque isso é sério e muita gente está perdendo a vaga sem saber.'
FOLGA_AQUECIMENTO = 0.05  # o corte fica este tanto antes do 1º caractere do texto
# Dicionário de pronúncia da conta ElevenLabs ("Silva Pinto — siglas"; o dono aprovou em 12/12/2026): regras "alias"
# para as siglas com pronúncia já aprovada. Vai em toda narração (pronunciation_dictionary_locators); o texto e o
# alinhamento continuam com a sigla escrita. "voz": {"dicionario": false} desliga (aí as regras viram troca no texto).
DICIONARIO = MOLDES / 'pronuncia.json'
# Masterização da voz antes da mixagem (o dono aprovou em 12/12/2026): passa-altas 80 Hz, um pouco menos de 250 Hz
# (embolado), presença +2 dB em 3,5 kHz, de-esser e compressão leve (2,5:1). Nenhum filtro muda o número de amostras:
# o tempo das palavras não muda. "voz": {"masterizacao": false} desliga (volta a cadeia de antes).
MASTER_VOZ = ('highpass=f=80:poles=2,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3500:t=q:w=0.9:g=2,'
              'deesser=i=0.35:m=0.5:f=0.5:s=o,'
              'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:knee=4:makeup=2dB')


def dicionario():
    """{sigla: alias} e o localizador do dicionário (moldes/pronuncia.json), ou ({}, None) se não houver."""
    try:
        d = json.loads(DICIONARIO.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {}, None
    loc = {'pronunciation_dictionary_id': d['pronunciation_dictionary_id'], 'version_id': d['version_id']}
    return {r['sigla']: r['alias'] for r in d['regras']}, loc


def log(*a):
    print('[narrado]', *a, flush=True)


# ---------------------------------------------------------------- moldes e sorteio
def carregar_moldes():
    ms = {}
    for f in sorted(MOLDES.glob('*/molde.json')):
        m = json.loads(f.read_text(encoding='utf-8'))
        m['_dir'] = f.parent
        ms[m['id']] = m
    return ms


def orgao_de(roteiro):
    """orgao pode ser {sigla, nome, brasao} ou só a sigla ("PMERJ", que também escolhe o tema de cor)."""
    o = roteiro.get('orgao') or {}
    return {'sigla': o} if isinstance(o, str) else o


def problemas(molde, roteiro):
    """O que impede este molde de montar este roteiro (lista vazia = serve)."""
    p = []
    tipos = [c.get('tipo') for c in roteiro['cenas']]
    # o molde cobre os seus tipos de cena e os tipos genéricos que ele aceita (mapa "aceita": genérico -> tipo próprio)
    falta = sorted(set(tipos) - set(molde['tipos_de_cena']) - set(molde.get('aceita', {})))
    if falta:
        p.append('tipos de cena que o molde não tem: ' + ', '.join(falta))
    ex = molde.get('exige', {})
    if ex.get('ultima_cena') and tipos and tipos[-1] != ex['ultima_cena']:
        p.append(f"a última cena tem de ser {ex['ultima_cena']} (logo, WhatsApp e aviso da OAB)")
    if ex.get('brasao_do_orgao') and not orgao_de(roteiro).get('brasao'):
        p.append('falta orgao.brasao (o brasão do órgão do concurso)')
    return p


def ler_historico(caminho):
    try:
        return json.loads(Path(caminho).read_text(encoding='utf-8'))
    except Exception:
        return []


def escolher_molde(pedido, roteiro, historico, semente=None):
    ms = carregar_moldes()
    if pedido != 'auto':
        if pedido not in ms:
            sys.exit(f'molde "{pedido}" não existe. Há: {", ".join(ms)}')
        p = problemas(ms[pedido], roteiro)
        if p:
            sys.exit(f'o molde {pedido} não serve para este roteiro: ' + '; '.join(p))
        return ms[pedido], 'escolhido'
    aptos = [m for m in ms.values() if not problemas(m, roteiro)]
    if not aptos:
        motivos = '\n'.join(f'  {i}: ' + '; '.join(problemas(m, roteiro)) for i, m in ms.items())
        sys.exit('nenhum molde cobre os tipos de cena deste roteiro:\n' + motivos)
    ultimo = historico[-1]['molde'] if historico else None
    pool = [m for m in aptos if m['id'] != ultimo] or aptos  # não repete o último, se houver outro
    rnd = random.Random(semente) if semente is not None else random.SystemRandom()
    m = rnd.choice(pool)
    return m, f'sorteio entre {len(pool)} de {len(aptos)} apto(s)' + (f', evitando {ultimo}' if len(pool) < len(aptos) else '')


# ---------------------------------------------------------------- narração
def falas(roteiro):
    return [c['fala'].strip() for c in roteiro['cenas']]


_nucleo = lambda w: re.sub(r'^[^\wÀ-ú]+|[^\wÀ-ú]+$', '', w)

# Pronúncia das siglas (SKILL.md, "Pronúncia das siglas"; a mesma regra do app/services/pronuncia.py do
# silvapinto-comercial). As siglas do Rio em ERJ se leem como uma palavra, acento no "ÉR": PMERJ = "Pemérje",
# PCERJ = "Pecérje", CBMERJ = "Cebemérje"; com vogal no começo, a sigla inteira é palavra (ALERJ = "Alérje").
_LETRAS = {'B': 'be', 'C': 'ce', 'D': 'de', 'F': 'efe', 'G': 'ge', 'H': 'aga', 'J': 'jota', 'K': 'ca', 'L': 'ele',
           'M': 'eme', 'N': 'ene', 'P': 'pe', 'Q': 'que', 'R': 'erre', 'S': 'esse', 'T': 'te', 'V': 've', 'W': 'dablio',
           'X': 'xis', 'Y': 'ipsilon', 'Z': 'ze'}
_SIGLA_ERJ = re.compile(r'([A-Z]{1,5})ERJ')


def sigla_erj(w):
    """A forma falada de uma sigla em ERJ ("PMERJ" -> "Pemérje"), ou None se a palavra não é uma delas."""
    m = _SIGLA_ERJ.fullmatch(w)
    if not m:
        return None
    c = m.group(1)
    if any(x in 'AEIOU' for x in c):
        return c[0] + c[1:].lower() + 'érje'
    return (''.join(_LETRAS[x] for x in c[:-1]) + c[-1].lower() + 'érje').capitalize()


def pronuncia(roteiro, usar_dicionario=True):
    """As trocas feitas NO TEXTO que vai ao ElevenLabs: a fala, a legenda e as âncoras ficam com a sigla ESCRITA
    ("TRF1", "PMERJ"). As siglas do dicionário da conta (moldes/pronuncia.json) não entram aqui: o próprio ElevenLabs
    as troca. Entram a regra das siglas em ERJ (acima) para as que não estão no dicionário, e roteiro.pronuncia
    ({"TRF1": "tê-érre-éfe um"}), que acrescenta ou troca por roteiro: a chave é uma palavra da fala, comparada sem a
    pontuação em volta (a mesma sigla como valor desliga a troca). Sem o dicionário (usar_dicionario False), as regras
    dele também viram troca no texto, como antes."""
    dic, _ = dicionario()
    pr = {}
    for f in falas(roteiro):
        for w in f.split():
            n = _nucleo(w)
            if n in dic:
                if not usar_dicionario:
                    pr[n] = dic[n]
            elif sigla_erj(n):
                pr[n] = sigla_erj(n)
    pr.update(roteiro.get('pronuncia') or {})
    return {k: v.split() for k, v in pr.items() if v and v != k}


def formas_faladas(roteiro):
    """Toda forma falada conhecida de cada sigla (troca do roteiro, dicionário, regra ERJ), para devolver as palavras
    faladas à sigla escrita em qualquer narração: a de hoje (sigla no alinhamento) ou uma antiga (forma falada no texto)."""
    dic, _ = dicionario()
    fs = {}
    for f in falas(roteiro):
        for w in f.split():
            n = _nucleo(w)
            for v in ((roteiro.get('pronuncia') or {}).get(n), dic.get(n), sigla_erj(n)):
                if v and v != n and v.split() not in fs.setdefault(n, []):
                    fs[n].append(v.split())
    return fs


def texto_falado(roteiro, usar_dicionario=True):
    """As falas com cada sigla trocada pela forma falada (a pontuação em volta fica)."""
    pr = pronuncia(roteiro, usar_dicionario)
    out = []
    ws = ' '.join(falas(roteiro)).split()
    ip = indice_pausa(roteiro)
    for i, w in enumerate(ws):
        n = _nucleo(w)
        out.append(w.replace(n, ' '.join(pr[n]), 1) if n in pr else w)
        if i == ip:
            out.append(f'<break time="{pausa_chave(roteiro):.1f}s" />')
    return ' '.join(out)


# Anúncio pago: a palavra-chave é uma frase curta e separada ("CBM Maranhão. Vai ver...?"), com uma pausa clara antes
# da provocação (o dono, 10/12/2026: na mesma frase "está dando uma fonética muito ruim"). A voz recebe um
# <break> depois do ponto, e o corte de silêncios mantém essa pausa (roteiro.pausa_palavra_chave, padrão 0,5 s; 0 tira).
_TAG = re.compile(r'<[^<>]*>')


def pausa_chave(roteiro):
    return float(roteiro.get('pausa_palavra_chave', 0.5) or 0)


def indice_pausa(roteiro):
    """Índice (nas palavras escritas das falas) da palavra que fecha a frase da palavra-chave, ou None."""
    pago = roteiro.get('anuncio_pago', bool(roteiro.get('palavra_chave')))
    ch = (roteiro.get('palavra_chave') or '').split()
    if not (pago and ch and pausa_chave(roteiro) > 0):
        return None
    ws = falas(roteiro)[0].split() if falas(roteiro) else []
    i = len(ch) - 1
    if len(ws) > i + 1 and re.search(r'[.!?:]$', ws[i]):
        return i
    return None


def sem_tags(al):
    """Tira do alinhamento do ElevenLabs os caracteres das tags (<break .../>) e o espaço que as segue."""
    c, s, e = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    txt = ''.join(c)
    fora = set()
    for m in _TAG.finditer(txt):
        b = m.end()
        while b < len(txt) and txt[b] == ' ':
            b += 1
        fora.update(range(m.start(), b))
    if not fora:
        return al
    keep = [i for i in range(len(c)) if i not in fora]
    return {**al, 'characters': [c[i] for i in keep], 'character_start_times_seconds': [s[i] for i in keep],
            'character_end_times_seconds': [e[i] for i in keep]}


def checar_anuncio_pago(roteiro):
    """Anúncio pago (roteiro.anuncio_pago, ou roteiro.palavra_chave sem "anuncio_pago": false): a palavra-chave
    (concurso ou etapa) é a PRIMEIRA palavra falada (references/moldes.md, "Anúncio pago")."""
    pago = roteiro.get('anuncio_pago', bool(roteiro.get('palavra_chave')))
    if not pago:
        return False
    ch = (roteiro.get('palavra_chave') or '').split()
    fs = falas(roteiro)
    if ch and fs:
        norm = lambda x: re.sub(r'[^\wÀ-ú]', '', x.lower())
        primeira = fs[0].split()[0] if fs[0].split() else ''
        if norm(primeira) != norm(ch[0]):
            sys.exit(f'anúncio pago: a primeira palavra falada tem de ser a palavra-chave "{roteiro["palavra_chave"]}" '
                     f'(a fala começa com "{primeira}"). Ex.: "{roteiro["palavra_chave"]}: vai aceitar...?"')
    return True


def _ssl_ctx():
    for c in (os.environ.get('SSL_CERT_FILE'), os.environ.get('REQUESTS_CA_BUNDLE'), '/root/.ccr/ca-bundle.crt'):
        if c and os.path.exists(c):
            return ssl.create_default_context(cafile=c)
    return ssl.create_default_context()


def voz_de(roteiro, molde):
    """Ajustes da voz: padrão <- molde.voz <- roteiro.voz. "voz": false no roteiro desliga aquecimento e texto anterior;
    "aquecimento": false / "texto_anterior": false desliga só um deles. "dicionario": false tira o dicionário de pronúncia
    da conta e "masterizacao": true liga a masterização da voz, desligada por padrão desde 12/12/2026 (o dono prefere a versão E original)."""
    rv = roteiro.get('voz', {})
    if rv is False:
        rv = {'aquecimento': False, 'texto_anterior': False}
    voz = {**VOZ_PADRAO, 'aquecimento': AQUECIMENTO_PADRAO, 'texto_anterior': TEXTO_ANTERIOR_PADRAO,
           'dicionario': True, 'conferir': True, 'masterizacao': False,   # desligada por padrão (dono, 12/12/2026: "É original" — a E pura)
           **molde.get('voz', {}), **(rv or {})}
    voz['aquecimento'] = (voz['aquecimento'] or '').strip()
    voz['texto_anterior'] = (voz['texto_anterior'] or '').strip()
    return voz


def _sem_aquecimento(al, n, corte):
    """Tira os n primeiros caracteres (o aquecimento) do alinhamento e desloca os tempos em -corte."""
    out = dict(al)
    out['characters'] = al['characters'][n:]
    for k in ('character_start_times_seconds', 'character_end_times_seconds'):
        out[k] = [round(max(0.0, x - corte), 3) for x in al[k][n:]]
    return out


def cortar_aquecimento(resp, aquec, texto, adir):
    """Corta do áudio e do alinhamento o aquecimento: o som começa FOLGA_AQUECIMENTO s antes do 1º caractere do texto.
    Devolve a resposta no mesmo formato do ElevenLabs (audio_base64 + alignment), já sem o aquecimento."""
    al = resp['alignment']
    chars = ''.join(al['characters'])
    n = len(aquec) + 1  # o aquecimento e o espaço que o liga ao texto
    if not chars[n:].startswith(texto[:20]):
        n = chars.find(texto[:20], len(aquec) // 2)
        if n < 0:
            sys.exit('aquecimento: não achei o começo do texto no alinhamento do ElevenLabs')
    corte = max(0.0, al['character_start_times_seconds'][n] - FOLGA_AQUECIMENTO)
    bruto, cortado = adir / 'raw_bruto.mp3', adir / 'raw_cortado.mp3'
    bruto.write_bytes(base64.b64decode(resp['audio_base64']))
    # -ss depois do -i: corte exato na amostra (não no quadro do MP3)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(bruto), '-ss', f'{corte:.3f}', '-c:a', 'libmp3lame', '-b:a', '192k',
                    str(cortado)], check=True)
    novo = {**resp, 'audio_base64': base64.b64encode(cortado.read_bytes()).decode(),
            'alignment': _sem_aquecimento(al, n, corte), 'aquecimento_cortado': {'texto': aquec, 'segundos': round(corte, 3)}}
    na = resp.get('normalized_alignment')
    if na:
        nc = ''.join(na['characters'])
        m = nc.find(texto[:20], len(aquec) // 2)
        novo['normalized_alignment'] = _sem_aquecimento(na, m, corte) if m >= 0 else None
    cortado.unlink()
    log(f'aquecimento cortado: {corte:.2f} s ({len(aquec)} caracteres) antes de "{texto[:30]}..."')
    return novo


def narrar(roteiro, molde, adir):
    """ElevenLabs com timestamps. A chave NÃO fica aqui: o proxy de rede injeta o xi-api-key verdadeiro.
    resp.json sai JÁ SEM o aquecimento (o --audio com ele não corta de novo); a resposta inteira fica em resp_bruto.json."""
    voz = voz_de(roteiro, molde)
    texto = texto_falado(roteiro, voz['dicionario'])
    resp = chamar_voz(texto, voz, voz['aquecimento'], voz['texto_anterior'], '', adir)
    if voz['conferir']:
        resp = conferir_narracao(resp, roteiro, voz, adir)
    (adir / 'resp.json').write_text(json.dumps(resp), encoding='utf-8')
    return resp


def chamar_voz(texto, voz, aquec, anterior, seguinte, adir):
    """Uma chamada ao ElevenLabs, já sem o aquecimento. adir fica com req.json e resp_bruto.json."""
    corpo = {'text': (aquec + ' ' + texto) if aquec else texto, 'model_id': voz['model_id'],
             'voice_settings': {'stability': voz['stability'], 'similarity_boost': voz['similarity_boost'], 'speed': voz['speed'],
                                'style': voz['style']}}
    if anterior:
        corpo['previous_text'] = anterior
    if seguinte:
        corpo['next_text'] = seguinte
    _, loc = dicionario()
    if voz['dicionario'] and loc:
        corpo['pronunciation_dictionary_locators'] = [loc]
    (adir / 'req.json').write_text(json.dumps(corpo, ensure_ascii=False), encoding='utf-8')
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voz['voice_id']}/with-timestamps"
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), method='POST',
                                 headers={'Content-Type': 'application/json', 'Accept': 'application/json',
                                          'xi-api-key': 'proxy-injected'})
    log(f'ElevenLabs: {len(corpo["text"])} caracteres ({len(texto)} do texto + {len(corpo["text"]) - len(texto)} de aquecimento), '
        f'voz {voz["voice_id"]}, {voz["model_id"]}, velocidade {voz["speed"]}, '
        f'texto anterior {"sim" if anterior else "não"}, '
        f'dicionário {"sim" if corpo.get("pronunciation_dictionary_locators") else "não"}')
    with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=300) as r:
        resp = json.loads(r.read())
    if aquec:
        (adir / 'resp_bruto.json').write_text(json.dumps(resp), encoding='utf-8')
        resp = cortar_aquecimento(resp, aquec, texto, adir)
    return resp


def conferir_narracao(resp, roteiro, voz, adir):
    """Transcreve, compara com o texto e regrava só a frase que saiu errada (conferencia.py). resp['conferencia'] e
    conferencia.json guardam o resultado: limpa, consertada, reprovada ou nao_conferida."""
    siglas = conferencia.mapa_siglas({**{k: [v] for k, v in dicionario()[0].items()},
                                      **{k: [' '.join(f) for f in fs] for k, fs in formas_faladas(roteiro).items()}})

    def gerar(texto, antes, depois, pasta):
        limpo = ' '.join(conferencia.TAG.sub(' ', antes).split())
        fs = re.split(r'(?<=[.!?])\s+', limpo) if limpo else []
        aquec = fs[-1] if fs else voz['aquecimento']  # a frase anterior "aquece" a voz e é cortada
        ant = ' '.join(fs[:-1])[-300:] or voz['texto_anterior']
        return chamar_voz(texto, voz, aquec, ant, ' '.join(conferencia.TAG.sub(' ', depois).split())[:200], pasta)

    try:
        resp, rel = conferencia.conferir_e_consertar(resp, gerar, siglas, adir, log)
    except ImportError:
        rel = {'status': 'nao_conferida', 'motivo': 'faster-whisper não instalado (pip install faster-whisper)'}
    resp['conferencia'] = rel['status']
    (adir / 'conferencia.json').write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding='utf-8')
    log(f'conferência da narração: {rel["status"].upper()}')
    return resp


def travar_se_reprovada(resp, adir, aceitar):
    """O vídeo não é montado com narração reprovada ou não conferida, a não ser com --aceitar-narracao (depois de ouvir)."""
    st = resp.get('conferencia')
    if st in ('limpa', 'consertada') or aceitar:
        return
    det = ''
    try:
        rel = json.loads((adir / 'conferencia.json').read_text(encoding='utf-8'))
        det = rel.get('motivo', '') or '; '.join(f'{q["inicio"]} s: "{q["texto"]}" {q["dif"]}' for q in rel.get('pendentes', []))
    except FileNotFoundError:
        pass
    sys.exit(f'narração {st}: o vídeo não foi montado. {det}\nOuça {adir / "raw.mp3"}; reescreva a frase e gere de novo, ou use '
             '--aceitar-narracao se, de ouvido, estiver certa.')


def carregar_audio(args, roteiro, molde, adir):
    """-> (raw.mp3, alinhamento ElevenLabs {characters, character_start_times_seconds, ...})"""
    if args.audio:
        src = Path(args.audio)
        if src.suffix.lower() == '.json':  # resposta inteira do with-timestamps
            resp = json.loads(src.read_text(encoding='utf-8'))
            if resp.get('conferencia'):  # narração já conferida: vale o resultado dela; as antigas, sem a marca, passam
                travar_se_reprovada(resp, adir, args.aceitar_narracao)
            (adir / 'raw.mp3').write_bytes(base64.b64decode(resp['audio_base64']))
            al = resp['alignment']
        else:
            if not args.alinhamento:
                sys.exit('--audio com arquivo de som precisa de --alinhamento (o JSON de timestamps do ElevenLabs)')
            if src.resolve() != (adir / 'raw.mp3').resolve():
                shutil.copy(src, adir / 'raw.mp3')
            al = json.loads(Path(args.alinhamento).read_text(encoding='utf-8'))
            al = al.get('alignment', al)
        log(f'narração reaproveitada de {src} (sem chamar o ElevenLabs)')
    else:
        resp = narrar(roteiro, molde, adir)
        (adir / 'raw.mp3').write_bytes(base64.b64decode(resp['audio_base64']))
        if voz_de(roteiro, molde)['conferir']:
            travar_se_reprovada(resp, adir, args.aceitar_narracao)
        al = resp['alignment']
    (adir / 'align.json').write_text(json.dumps(al, ensure_ascii=False), encoding='utf-8')
    return adir / 'raw.mp3', al


def _dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def cortar_silencios(raw, al, roteiro, adir, masterizar=True):
    """Tira silêncios > 0,35 s (deixa 0,15 s de cada lado), masteriza a voz (MASTER_VOZ, se masterizar), normaliza em
    -16 LUFS e remapeia as palavras."""
    err = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(raw), '-af', 'silencedetect=noise=-40dB:d=0.35', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    dur = _dur(raw)
    al = sem_tags(al)
    # a pausa depois da frase da palavra-chave (anúncio pago) fica com pausa_palavra_chave s
    tk, pk = None, pausa_chave(roteiro)
    if indice_pausa(roteiro) is not None:  # a frase da palavra-chave é a primeira: termina no primeiro . ! ? ou :
        tk = next((b for ch, b in zip(al['characters'], al['character_end_times_seconds']) if ch in '.!?:'), None)
    cortes = []
    for a, b in zip(st, en):
        if tk is not None and a <= tk + 0.3 and b >= tk:
            if b - a > pk:
                cortes.append((a + pk / 2, b - pk / 2))
        elif b - a > 0.35:
            cortes.append((a + 0.15, b - 0.15))
    segs = []; t = 0.0
    for a, b in cortes:
        segs.append((t, a)); t = b
    segs.append((t, dur))

    def remap(x):
        o = 0.0
        for a, b in segs:
            if x <= b:
                return o + max(0, x - a)
            o += b - a
        return o

    c, s, e = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    words = []; cur = ''; ws = pe = 0.0
    for ch, a, b in zip(c + [' '], s + [0], e + [0]):
        if ch.isspace():
            if cur:
                words.append({'w': cur, 's': round(remap(ws), 3), 'e': round(remap(pe), 3)}); cur = ''
            continue
        if not cur:
            ws = a
        cur += ch; pe = b
    # siglas faladas de outro jeito: as palavras faladas ("tê-érre-éfe", "um") voltam a ser uma palavra escrita ("TRF1").
    # Com o dicionário da conta o alinhamento já vem com a sigla escrita; troca no texto (roteiro.pronuncia) ou narração
    # antiga trazem a forma falada. Vale a que bater com as palavras do alinhamento.
    fs = formas_faladas(roteiro)
    norm = lambda x: re.sub(r'[^\wÀ-ú]', '', x.lower())
    if fs:
        escritas = [w for f in falas(roteiro) for w in f.split()]
        juntas, i = [], 0
        for w in escritas:
            n = _nucleo(w)
            falada = next((f for f in fs.get(n, []) if [norm(x['w']) for x in words[i:i + len(f)]] == [norm(y) for y in f]), None)
            k = len(falada) if falada else 1
            grupo = words[i:i + k]; i += k
            if not grupo:
                break
            juntas.append({'w': w if falada else grupo[0]['w'], 's': grupo[0]['s'], 'e': grupo[-1]['e']})
        words = juntas + words[i:]
    # cada palavra recebe a cena da fala de onde veio
    esperado = [(k, w) for k, f in enumerate(falas(roteiro)) for w in f.split()]
    if len(esperado) != len(words):
        sys.exit(f'a narração tem {len(words)} palavras e as falas do roteiro têm {len(esperado)}: o áudio não é deste roteiro')
    for (k, w), x in zip(esperado, words):
        if norm(w) != norm(x['w']):
            sys.exit(f'palavra diferente na cena {k + 1}: roteiro "{w}", narração "{x["w"]}"')
        x['p'] = k
    (adir / 'words.json').write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding='utf-8')
    parts, labels = [], []
    for k, (a, b) in enumerate(segs):
        parts.append(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, b - a - 0.012):.4f}:d=0.012[s{k}]')
        labels.append(f'[s{k}]')
    fc = ';'.join(parts) + ';' + ''.join(labels) + f'concat=n={len(segs)}:v=0:a=1,aresample=48000,' + \
        (MASTER_VOZ + ',' if masterizar else '') + 'loudnorm=I=-16:TP=-1.5:LRA=11[out]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2',
                    str(adir / 'narr.wav')], check=True)
    log(f'{len(cortes)} silêncios cortados: {dur:.2f} s -> {remap(dur):.2f} s; última palavra termina em {words[-1]["e"]:.2f} s'
        + ('; voz masterizada' if masterizar else '; sem masterização'))
    return adir / 'narr.wav', adir / 'words.json'


# ---------------------------------------------------------------- render
def node_render(molde, roteiro_path, words, w, h, modo, **kw):
    cmd = ['node', str(AQUI / 'render.js'), '--molde', molde['id'], '--roteiro', str(roteiro_path), '--palavras', str(words),
           '--w', str(w), '--h', str(h), '--modo', modo]
    for k, v in kw.items():
        if v is not None:
            cmd += ['--' + k, str(v)]
    r = subprocess.run(cmd, capture_output=(modo == 'eventos'), text=True)
    if r.returncode:
        sys.exit(f'render falhou ({modo}): {(r.stderr or "").strip()}')
    return r.stdout


def tempos_previa(ev):
    """3 quadros por cena (20%, 55% e 88% dela)."""
    bs = [0.0] + ev['B'] + [ev['dur']]
    ts = []
    for a, b in zip(bs, bs[1:]):
        ts += [round(a + (b - a) * f, 2) for f in (0.2, 0.55, 0.88)]
    return ts


def folha(pngs, saida, tw=360, cols=6):
    from PIL import Image
    ims = [Image.open(p).convert('RGB') for p in pngs]
    th = int(tw * ims[0].height / ims[0].width); rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (cols * tw, rows * th))
    for i, im in enumerate(ims):
        sh.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    sh.save(saida)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('roteiro')
    ap.add_argument('--molde', default='auto', help='auto (sorteio) ou o id de um molde')
    ap.add_argument('--formatos', default='9x16,4x5')
    ap.add_argument('--saida', required=True)
    ap.add_argument('--previa', action='store_true', help='só PNGs e folha de contatos, sem o render completo')
    ap.add_argument('--audio', help='reaproveitar narração: resp.json do with-timestamps, ou raw.mp3 com --alinhamento')
    ap.add_argument('--alinhamento', help='JSON de timestamps do ElevenLabs (alignment) para o --audio em mp3/wav')
    ap.add_argument('--aceitar-narracao', action='store_true', help='monta mesmo com a conferência reprovada (só depois de ouvir)')
    ap.add_argument('--tempos', help='tempos da prévia/folha, separados por vírgula (padrão: 3 por cena)')
    ap.add_argument('--paginas', type=int, default=3, help='abas do Chromium renderizando em paralelo (padrão 3)')
    ap.add_argument('--semente', type=int, help='fixa o sorteio do molde')
    ap.add_argument('--historico', default=str(HIST_PADRAO), help=f'histórico do sorteio (padrão {HIST_PADRAO})')
    args = ap.parse_args()

    t_ini = time.time()
    roteiro_path = Path(args.roteiro).resolve()
    roteiro = json.loads(roteiro_path.read_text(encoding='utf-8'))
    if checar_anuncio_pago(roteiro):
        log(f'anúncio pago: palavra-chave "{roteiro.get("palavra_chave", "")}" na 1ª palavra e na tela no quadro 0'
            + ('' if roteiro.get('palavra_chave') else ' (sem palavra_chave no roteiro: não conferida)'))
    out = Path(args.saida).resolve(); out.mkdir(parents=True, exist_ok=True)
    adir = out / 'audio'; adir.mkdir(exist_ok=True)
    br = orgao_de(roteiro).get('brasao')
    if br and not (roteiro_path.parent / br).exists():
        sys.exit(f'brasão não encontrado: {roteiro_path.parent / br} (o caminho é relativo ao roteiro.json)')

    hist = ler_historico(args.historico)
    molde, como = escolher_molde(args.molde, roteiro, hist, args.semente)
    log(f'molde: {molde["id"]} ({como})')
    fmts = {}
    for f in args.formatos.split(','):
        f = f.strip()
        if f not in molde['formatos']:
            sys.exit(f'o molde {molde["id"]} não tem o formato {f} (tem {", ".join(molde["formatos"])})')
        fmts[f] = molde['formatos'][f]

    voz = voz_de(roteiro, molde)
    dic, loc = dicionario()
    usa_dic = bool(voz['dicionario'] and loc)
    pr = pronuncia(roteiro, usa_dic)
    no_dic = sorted(({_nucleo(w) for f in falas(roteiro) for w in f.split()} & set(dic)) - set(pr)) if usa_dic else []
    if no_dic:
        log('pronúncia pelo dicionário da conta: ' + ', '.join(f'{k} = "{dic[k]}"' for k in no_dic))
    if pr:
        log('pronúncia no texto da voz: ' + ', '.join(f'{k} = "{" ".join(v)}"' for k, v in pr.items()))
    if not args.audio:
        for a in conferencia.antes_de_narrar(roteiro):
            log('CUIDADO, ' + a)
    raw, al = carregar_audio(args, roteiro, molde, adir)
    narr, words = cortar_silencios(raw, al, roteiro, adir, voz['masterizacao'])
    w0, h0 = next(iter(fmts.values()))
    ev = json.loads(node_render(molde, roteiro_path, words, w0, h0, 'eventos'))
    (adir / 'events.json').write_text(json.dumps(ev), encoding='utf-8')
    som.gerar_sfx(ev, adir / 'sfx.wav')
    medida = som.mixar(narr, adir / 'sfx.wav', adir / 'mix.wav', normalizar=voz['masterizacao'])
    log(f'mixagem: {medida["I"]:.1f} LUFS integrado, pico real {medida["TP"]:.1f} dBTP')
    log(f'tema de cor: {ev.get("tema", "original do molde")}')
    log(f'som: {len(ev["B"])} trocas de cena, {len(ev["imp"])} impactos, {len(ev["ticks"])} tiques; duração {ev["dur"]:.2f} s')

    tempos = [float(x) for x in args.tempos.split(',')] if args.tempos else tempos_previa(ev)
    nome = roteiro.get('id') or roteiro_path.stem
    medidas = {}
    for f, (w, h) in fmts.items():
        t0 = time.time()
        pdir = out / f'previa_{f}'
        if args.previa:
            node_render(molde, roteiro_path, words, w, h, 'previa', tempos=','.join(map(str, tempos)), saida=pdir)
            folha(sorted(pdir.glob('t*.png')), out / f'{nome}_{f}_folha.png')
        else:
            mudo = out / f'.{nome}_{f}_mudo.mp4'
            node_render(molde, roteiro_path, words, w, h, 'video', saida=mudo, paginas=args.paginas)
            final = out / f'{nome}_{f}.mp4'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(mudo), '-i', str(adir / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(final)], check=True)
            mudo.unlink()
            pdir.mkdir(exist_ok=True)
            for t in tempos:
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', str(final), '-frames:v', '1',
                                str(pdir / f't{t:06.2f}.png')], check=True)
            folha(sorted(pdir.glob('t*.png')), out / f'{nome}_{f}_folha.png')
            log(f'{final.name}: {_dur(final):.2f} s, {final.stat().st_size / 1e6:.1f} MB')
        medidas[f] = round(time.time() - t0, 1)
        log(f'{f}: {"prévia" if args.previa else "render + mixagem"} em {medidas[f]} s -> {out / f"{nome}_{f}_folha.png"}')

    reg = {'quando': dt.datetime.now().isoformat(timespec='seconds'), 'molde': molde['id'], 'como': como, 'tema': ev.get('tema'),
           'roteiro': str(roteiro_path), 'saida': str(out), 'previa': args.previa, 'segundos': medidas}
    (out / 'molde_usado.json').write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding='utf-8')
    if not args.previa:  # só o vídeo entregue conta para o "não repetir o último"
        hp = Path(args.historico); hp.parent.mkdir(parents=True, exist_ok=True)
        hp.write_text(json.dumps((hist + [reg])[-50:], ensure_ascii=False, indent=1), encoding='utf-8')
    log(f'pronto em {time.time() - t_ini:.1f} s')


if __name__ == '__main__':
    main()
