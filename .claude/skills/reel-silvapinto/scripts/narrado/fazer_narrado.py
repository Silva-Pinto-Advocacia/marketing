#!/usr/bin/env python3
"""Vídeo narrado (anúncio sem gravação) a partir de um roteiro.json e de um molde da biblioteca.

    python3 fazer_narrado.py roteiro.json --saida DIR [--molde auto|<id>] [--formatos 9x16,4x5] [--previa]
                             [--audio resp.json | --audio raw.mp3 --alinhamento align.json]
                             [--tempos "0.5,3,9"] [--paginas 3] [--semente N]

Passos: escolhe o molde (sorteio por padrão, ver references/moldes.md) -> narração no ElevenLabs com
timestamps por caractere (voz CASIL; a chave entra pelo proxy, nunca no código) -> corta silêncios
acima de 0,35 s -> palavras com tempo e cena -> eventos de som tirados da página -> efeitos e mixagem ->
render no Chromium (quadros divididos entre abas) -> MP4 H.264 High yuv420p + AAC 48 kHz, +faststart ->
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
import som  # noqa: E402

HIST_PADRAO = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'reel-silvapinto' / 'moldes_historico.json'
VOZ_PADRAO = {'voice_id': 'NfCMnQZOo8WgX2GhT66A', 'model_id': 'eleven_multilingual_v2', 'speed': 1.1,
              'stability': 0.5, 'similarity_boost': 0.8}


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


def _ssl_ctx():
    for c in (os.environ.get('SSL_CERT_FILE'), os.environ.get('REQUESTS_CA_BUNDLE'), '/root/.ccr/ca-bundle.crt'):
        if c and os.path.exists(c):
            return ssl.create_default_context(cafile=c)
    return ssl.create_default_context()


def narrar(roteiro, molde, adir):
    """ElevenLabs com timestamps. A chave NÃO fica aqui: o proxy de rede injeta o xi-api-key verdadeiro."""
    voz = {**VOZ_PADRAO, **molde.get('voz', {}), **roteiro.get('voz', {})}
    texto = ' '.join(falas(roteiro))
    corpo = {'text': texto, 'model_id': voz['model_id'],
             'voice_settings': {'stability': voz['stability'], 'similarity_boost': voz['similarity_boost'], 'speed': voz['speed']}}
    (adir / 'req.json').write_text(json.dumps(corpo, ensure_ascii=False), encoding='utf-8')
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voz['voice_id']}/with-timestamps"
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), method='POST',
                                 headers={'Content-Type': 'application/json', 'Accept': 'application/json',
                                          'xi-api-key': 'proxy-injected'})
    log(f'ElevenLabs: {len(texto)} caracteres, voz {voz["voice_id"]}, {voz["model_id"]}, velocidade {voz["speed"]}')
    with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=300) as r:
        resp = json.loads(r.read())
    (adir / 'resp.json').write_text(json.dumps(resp), encoding='utf-8')
    return resp


def carregar_audio(args, roteiro, molde, adir):
    """-> (raw.mp3, alinhamento ElevenLabs {characters, character_start_times_seconds, ...})"""
    if args.audio:
        src = Path(args.audio)
        if src.suffix.lower() == '.json':  # resposta inteira do with-timestamps
            resp = json.loads(src.read_text(encoding='utf-8'))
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
        al = resp['alignment']
    (adir / 'align.json').write_text(json.dumps(al, ensure_ascii=False), encoding='utf-8')
    return adir / 'raw.mp3', al


def _dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def cortar_silencios(raw, al, roteiro, adir):
    """Tira silêncios > 0,35 s (deixa 0,15 s de cada lado), normaliza em -16 LUFS e remapeia as palavras."""
    err = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(raw), '-af', 'silencedetect=noise=-40dB:d=0.35', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    dur = _dur(raw)
    cortes = [(a + 0.15, b - 0.15) for a, b in zip(st, en) if b - a > 0.35]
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
    # cada palavra recebe a cena da fala de onde veio
    esperado = [(k, w) for k, f in enumerate(falas(roteiro)) for w in f.split()]
    if len(esperado) != len(words):
        sys.exit(f'a narração tem {len(words)} palavras e as falas do roteiro têm {len(esperado)}: o áudio não é deste roteiro')
    norm = lambda x: re.sub(r'[^\wÀ-ú]', '', x.lower())
    for (k, w), x in zip(esperado, words):
        if norm(w) != norm(x['w']):
            sys.exit(f'palavra diferente na cena {k + 1}: roteiro "{w}", narração "{x["w"]}"')
        x['p'] = k
    (adir / 'words.json').write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding='utf-8')
    parts, labels = [], []
    for k, (a, b) in enumerate(segs):
        parts.append(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, b - a - 0.012):.4f}:d=0.012[s{k}]')
        labels.append(f'[s{k}]')
    fc = ';'.join(parts) + ';' + ''.join(labels) + f'concat=n={len(segs)}:v=0:a=1,aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11[out]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2',
                    str(adir / 'narr.wav')], check=True)
    log(f'{len(cortes)} silêncios cortados: {dur:.2f} s -> {remap(dur):.2f} s; última palavra termina em {words[-1]["e"]:.2f} s')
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
    ap.add_argument('--tempos', help='tempos da prévia/folha, separados por vírgula (padrão: 3 por cena)')
    ap.add_argument('--paginas', type=int, default=3, help='abas do Chromium renderizando em paralelo (padrão 3)')
    ap.add_argument('--semente', type=int, help='fixa o sorteio do molde')
    ap.add_argument('--historico', default=str(HIST_PADRAO), help=f'histórico do sorteio (padrão {HIST_PADRAO})')
    args = ap.parse_args()

    t_ini = time.time()
    roteiro_path = Path(args.roteiro).resolve()
    roteiro = json.loads(roteiro_path.read_text(encoding='utf-8'))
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

    raw, al = carregar_audio(args, roteiro, molde, adir)
    narr, words = cortar_silencios(raw, al, roteiro, adir)
    w0, h0 = next(iter(fmts.values()))
    ev = json.loads(node_render(molde, roteiro_path, words, w0, h0, 'eventos'))
    (adir / 'events.json').write_text(json.dumps(ev), encoding='utf-8')
    som.gerar_sfx(ev, adir / 'sfx.wav')
    som.mixar(narr, adir / 'sfx.wav', adir / 'mix.wav')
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
