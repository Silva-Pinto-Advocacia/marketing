"""Desenho de som dos moldes narrados: whoosh em cada troca de cena, impacto (forte ou leve) em cada
número/carimbo que bate e tiques no calendário e na contagem regressiva. Os tempos vêm da própria
página do molde (window.EVENTS), então o som acompanha qualquer roteiro.

Com eventos['perfil'] == 'plantao' (molde plantao_noticia_v1) o desenho é o de telejornal, todo sintetizado aqui
(nenhuma vinheta de emissora): vinheta de abertura (riser + batida grave + três notas de sino), whoosh curto e suave
nas trocas, batidas secas nos números, blip leve, tecla de máquina de escrever na manchete digitada, clique de
placa (split-flap) e um acorde curto no cartão final.

Com eventos['perfil'] == 'virada' (molde virada_candidato_v1) o desenho é de cinema, todo sintetizado aqui (nenhuma
música protegida): drone grave contínuo que vai de um acorde menor (frio) a um maior (quente) seguindo a curva
eventos['clima'], riser antes de cada troca de cena, impactos graves com cauda (fortes) ou batidas surdas (leves),
tique de relógio na régua de dias, sino suave nas etapas que acendem, um swell quente na virada (eventos['virada'])
e um acorde maior no cartão final.

Uso como módulo: gerar_sfx(eventos, 'sfx.wav'); mixar('narr.wav', 'sfx.wav', 'mix.wav').
"""
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000


def _lp(x, a):  # passa-baixa de um polo
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def gerar_sfx(ev, saida):
    if ev.get('perfil') == 'plantao':
        return _sfx_plantao(ev, saida)
    if ev.get('perfil') == 'virada':
        return _sfx_virada(ev, saida)
    if ev.get('perfil') == 'prova':
        return _sfx_prova(ev, saida)
    dur = ev['dur'] + 0.3
    n_total = int(dur * SR)
    out = np.zeros(n_total)
    rng = np.random.default_rng(3)

    def add(sig, t):
        i = int(t * SR); n = min(len(sig), n_total - i)
        if n > 0 and i >= 0:
            out[i:i + n] += sig[:n]

    def whoosh(d=0.55):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        a = np.interp(t, [0, d], [0.03, 0.35])
        y = np.zeros(n); acc = 0.0
        for i in range(n):
            acc += a[i] * (x[i] - acc); y[i] = acc
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (t / d) ** 0.6
        y = y * env
        return y / np.abs(y).max()

    def impact(f=52, d=0.9):
        n = int(d * SR); t = np.arange(n) / SR
        boom = np.sin(2 * np.pi * (f + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 5.5)
        click = _lp(rng.standard_normal(n), 0.5) * np.exp(-t * 60) * 0.6
        y = boom + click
        return y / np.abs(y).max()

    def tick(d=0.08):
        n = int(d * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 70)

    for b in ev['B']:
        add(whoosh() * 0.22, b - 0.38)
    for im in ev['imp']:
        if im['forte']:
            add(impact() * 0.32, im['t'] - 0.01)
    for im in ev['imp']:
        if not im['forte']:
            add(impact(90, 0.5) * 0.16, im['t'] - 0.01)
    for tk in ev.get('ticks', []):
        add(tick() * tk['g'], tk['t'])
    st = np.clip(out, -1, 1)
    pcm = (np.stack([st, st], 1) * 32767).astype('<i2')
    w = wave.open(str(saida), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes()); w.close()


def _grava(out, saida):
    st = np.clip(out, -1, 1)
    pcm = (np.stack([st, st], 1) * 32767).astype('<i2')
    w = wave.open(str(saida), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes()); w.close()


def _sfx_plantao(ev, saida):
    """Som de plantão de notícia (sóbrio, sintetizado: sem jingle de emissora)."""
    n_total = int((ev['dur'] + 0.5) * SR)
    out = np.zeros(n_total)
    rng = np.random.default_rng(11)

    def add(sig, t):
        i = int(t * SR); n = min(len(sig), n_total - i)
        if i < 0:
            sig = sig[-i:]; n = min(len(sig), n_total); i = 0
        if n > 0:
            out[i:i + n] += sig[:n]

    def env(n, a, d):
        t = np.arange(n) / SR
        return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

    def bell(f, d=1.4):  # FM simples: sino/vibrafone
        n = int(d * SR); t = np.arange(n) / SR
        m = np.sin(2 * np.pi * f * 3.5 * t) * 1.2 * np.exp(-t * 6)
        return np.sin(2 * np.pi * f * t + m) * env(n, .003, d / 4)

    def pad(fs, d=1.6):
        n = int(d * SR); t = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) for f in fs)
        return y / len(fs) * np.minimum(1, t / .04) * np.exp(-t * 2.2)

    def boom(f=50, d=.8):
        n = int(d * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * (f + 70 * np.exp(-t * 30)) * t) * np.exp(-t * 6)

    def riser(d=.45):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        y = x
        a = np.interp(t, [0, d], [0.02, 0.45]); z = np.zeros(n); acc = 0.0
        for i in range(n):
            acc += a[i] * (y[i] - acc); z[i] = acc
        z *= (t / d) ** 2
        return z / (np.abs(z).max() + 1e-9)

    def swoosh(d=.32):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        a = np.interp(t, [0, d * .6, d], [0.04, 0.22, 0.06]); z = np.zeros(n); acc = 0.0
        for i in range(n):
            acc += a[i] * (x[i] - acc); z[i] = acc
        z *= np.sin(np.pi * t / d) ** 2
        return z / (np.abs(z).max() + 1e-9)

    def clique(fc, d=.025):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        hp = x - _lp(x, 0.15)
        y = hp * np.exp(-t * 260) + .5 * np.sin(2 * np.pi * fc * t) * np.exp(-t * 180)
        return y / (np.abs(y).max() + 1e-9)

    teclas = [clique(f) for f in (1400, 1700, 2000, 1550)]
    flaps = [clique(f, .03) for f in (900, 1100)]
    sw = swoosh()
    hit = boom(); hit = hit / np.abs(hit).max()
    blip_n = int(.12 * SR); tb = np.arange(blip_n) / SR
    blip = np.sin(2 * np.pi * np.where(tb < .05, 990, 1480) * tb) * np.exp(-tb * 30)

    for s in ev.get('sting', []):
        t0 = s['t']
        if s.get('tipo') == 'abre':
            add(riser() * .10, max(0, t0 - .05))
            add(boom(45, 1.2) * .34, t0 + .12)
            for j, f in enumerate((587.33, 440.0, 880.0)):
                add(bell(f) * .10, t0 + .14 + j * .13)
            add(pad((146.83, 220.0, 293.66), 1.8) * .08, t0 + .14)
        else:
            for j, f in enumerate((440.0, 587.33)):
                add(bell(f, 1.6) * .07, t0 + j * .14)
            add(pad((146.83, 220.0, 293.66, 369.99), 2.2) * .06, t0 + .14)
    for b in ev['B']:
        add(sw * .11, b - .22)
    for im in ev['imp']:
        if im['forte']:
            add(hit * .26, im['t'] - .01)
            add(bell(880, .5) * .04, im['t'])
        else:
            add(blip * .05, im['t'])
    for i, tk in enumerate(ev.get('ticks', [])):
        tp = tk.get('tipo')
        if tp == 'tecla':
            add(teclas[i % 4] * tk['g'] * (0.8 + 0.4 * rng.random()), tk['t'])
        elif tp == 'flap':
            add(flaps[i % 2] * tk['g'], tk['t'])
        else:
            n = int(.08 * SR); t = np.arange(n) / SR
            add(np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 70) * tk['g'], tk['t'])
    _grava(out, saida)


def _fft_lp(x, fc, ordem=4):
    """Passa-baixa por FFT (sem scipy): rolloff suave acima de fc."""
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / fc) ** (2 * ordem)), n)


def _sfx_virada(ev, saida):
    """Som de cinema para o molde virada_candidato_v1 (sintetizado; drone discreto para não brigar com a voz)."""
    dur = ev['dur']
    n_total = int((dur + 0.8) * SR)
    out = np.zeros(n_total)
    rng = np.random.default_rng(23)
    tt = np.arange(n_total) / SR

    def add(sig, t):
        i = int(t * SR)
        if i < 0:
            sig = sig[-i:]; i = 0
        n = min(len(sig), n_total - i)
        if n > 0:
            out[i:i + n] += sig[:n]

    # drone: acorde menor (lá-dó-mi) no frio, maior (lá-dó#-mi) no quente, cruzando pela curva de clima
    cl = ev.get('clima') or [{'t': 0, 'v': 0.5}]
    c = np.clip(np.interp(tt, [p['t'] for p in cl], [p['v'] for p in cl]), 0, 1)
    def acorde(fs, amp):
        y = np.zeros(n_total)
        for j, f in enumerate(fs):
            for det in (-0.6, 0.6):
                y += np.sin(2 * np.pi * (f + det) * tt + j * 1.3) * amp / (1 + j * 0.35)
        return y
    frio = acorde((55.0, 65.41, 82.41, 110.0), 1.0)
    quente = acorde((55.0, 69.30, 82.41, 110.0, 138.59, 164.81), 0.8)
    trem = 0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * tt)
    ar = _fft_lp(rng.standard_normal(n_total), 380) * 0.9
    brilho = _fft_lp(rng.standard_normal(n_total), 2600) - _fft_lp(rng.standard_normal(n_total), 900)
    drone = (frio * (1 - c) + quente * c) * 0.0105 * trem + ar * 0.010 + brilho * 0.004 * c
    fade = np.minimum(1, tt / 0.35) * np.clip((dur + 0.6 - tt) / 1.4, 0, 1)
    out += drone * fade

    def riser(d=0.9):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        a = np.interp(t, [0, d], [0.01, 0.22]); y = np.zeros(n); acc = 0.0
        for i in range(n):
            acc += a[i] * (x[i] - acc); y[i] = acc
        sw = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [170, 520])) / SR)
        env = (t / d) ** 2.2
        y = y / (np.abs(y).max() + 1e-9) + 0.35 * sw
        return y * env / 1.35

    def cauda(d=2.2, fc=700):
        n = int(d * SR); t = np.arange(n) / SR
        return _fft_lp(rng.standard_normal(n), fc) * np.exp(-t * 2.6)

    def boom(f=42, d=1.6):
        n = int(d * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (f * t + 55 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 3.2)
        y += _lp(rng.standard_normal(n), 0.3) * np.exp(-t * 45) * 0.5
        return y / np.abs(y).max()

    def surdo(f=72, d=0.45):
        n = int(d * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 11)
        return y / np.abs(y).max()

    def sino(fs=(880.0, 1318.5), d=1.3):
        n = int(d * SR); t = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * t) / (j + 1) for j, f in enumerate(fs))
        return y * np.minimum(1, t / 0.004) * np.exp(-t * 3.4)

    def relogio(d=0.05):
        n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
        y = (x - _lp(x, 0.2)) * np.exp(-t * 320) + 0.5 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 160)
        return y / (np.abs(y).max() + 1e-9)

    def pad(fs, d, ataque):
        n = int(d * SR); t = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t + 0.5) for f in fs) / len(fs)
        return y * np.minimum(1, t / ataque) * np.exp(-np.maximum(0, t - ataque) * 1.1)

    rs = riser(); bm = boom(); tail = cauda(); sd = surdo(); rl = relogio()
    for b in ev['B']:
        add(rs * 0.055, b - 0.9)
    for im in ev['imp']:
        if im['forte']:
            add(bm * 0.27, im['t'] - 0.01); add(tail * 0.035, im['t'])
        else:
            add(sd * 0.11, im['t'] - 0.01); add(cauda(0.9, 500) * 0.015, im['t'])
    for tk in ev.get('ticks', []):
        tp = tk.get('tipo')
        if tp == 'marco':
            add(sino() * tk['g'] * 0.9, tk['t'])
        elif tp == 'conta':
            n = int(.04 * SR); t = np.arange(n) / SR
            add(np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 110) * tk['g'], tk['t'])
        else:
            add(rl * tk['g'] * 1.1, tk['t'])
    for tv in ev.get('virada', []):
        sw = pad((220.0, 277.18, 329.63, 440.0), 3.6, 1.1)
        add(sw * 0.075, tv - 1.0)
        add(sino((1760.0, 2637.0), 1.8) * 0.02, tv)
    for s in ev.get('sting', []):
        if s.get('tipo') == 'abre':
            add(boom(36, 2.0) * 0.2, max(0.0, s['t'] + 0.02)); add(cauda(2.6, 400) * 0.03, s['t'] + 0.02)
        else:
            add(pad((110.0, 220.0, 277.18, 329.63, 493.88), 3.4, 0.35) * 0.08, s['t'])
    _grava(out, saida)


def _sfx_prova(ev, saida):
    """Som de prova em papel (molde prova_gabarito_v1), todo sintetizado: folha que desliza, página que vira ou folha
    que cai na troca de cena (ev['papel']), caneta riscando (ticks 'caneta', com duração d), lápis nas bolhas ('lapis'),
    folhinha do calendário ('folha'), carimbo seco nos impactos fortes, toque leve de post-it nos fracos e duas notas
    suaves de madeira no cartão final (ev['final'])."""
    n_total = int((ev['dur'] + 0.6) * SR)
    out = np.zeros(n_total)
    rng = np.random.default_rng(23)

    def add(sig, t):
        i = int(t * SR)
        if i < 0:
            sig = sig[-i:]; i = 0
        n = min(len(sig), n_total - i)
        if n > 0:
            out[i:i + n] += sig[:n]

    def norm(y):
        return y / (np.abs(y).max() + 1e-9)

    def hp(x, a):
        return x - _lp(x, a)

    def ruido(d):
        return rng.standard_normal(int(d * SR))

    def farfalho(d=.42, brilho=.35, grao=90):
        """papel: ruído claro com envelope de "grãos" (amassado) que sobe e desce"""
        n = int(d * SR); t = np.arange(n) / SR
        x = hp(ruido(d), brilho)
        g = np.clip(rng.standard_normal(int(d * grao) + 2), 0, None)
        gr = np.interp(t, np.linspace(0, d, len(g)), g) ** 1.5
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.2
        return norm(x * (0.35 + gr) * env)

    def baque(f=62, d=.35, dec=18):
        n = int(d * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * (f + 40 * np.exp(-t * 40)) * t) * np.exp(-t * dec)

    def carimbo():
        d = .5; n = int(d * SR); t = np.arange(n) / SR
        knock = _lp(ruido(d), 0.12) * np.exp(-t * 55)
        slap = np.zeros(n); f = farfalho(.1, .5); slap[:len(f)] = f * np.exp(-np.arange(len(f)) / SR * 30)
        return norm(baque(70, d, 14) + norm(knock) * .7 + slap * .35)

    def toque():
        d = .12; n = int(d * SR); t = np.arange(n) / SR
        return norm(_lp(ruido(d), 0.25) * np.exp(-t * 70) + .4 * baque(140, d, 45))

    def caneta(d):
        d = max(.08, min(d, 1.6)); n = int(d * SR); t = np.arange(n) / SR
        x = hp(_lp(ruido(d), 0.55), 0.18)
        ritmo = 0.45 + 0.55 * np.abs(np.sin(2 * np.pi * (9 + 4 * rng.random()) * t + rng.random() * 3))
        env = np.minimum(1, t / .02) * np.minimum(1, (d - t) / .04)
        return norm(x * ritmo * env)

    def madeira(f, d=.9):
        n = int(d * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 18)) * np.exp(-t * 5.5)

    desliza = farfalho(.5, .3)
    vira = farfalho(.55, .4, 140)
    cai = farfalho(.22, .4)
    lapis = [caneta(.06) for _ in range(3)]
    folha = [farfalho(.09, .45, 200) for _ in range(2)]
    stamp = carimbo(); tq = toque()
    penc = {}

    for j, p in enumerate(ev.get('papel') or [{'t': b, 'tipo': 'desliza'} for b in ev['B']]):
        tp, t0 = p.get('tipo'), p['t']
        if tp == 'pagina':
            add(vira * .13, t0 - .25); add(baque(90, .2, 30) * .06, t0 + .2)
        elif tp == 'cai':
            add(cai * .10, t0 - .05); add(baque(80, .25, 25) * .10, t0 + .1)
        else:
            add(desliza * .11, t0 - .3)
    for im in ev['imp']:
        if im['forte']:
            add(stamp * .34, im['t'] - .005)
        else:
            add(tq * .10, im['t'])
    for i, tk in enumerate(ev.get('ticks', [])):
        tp = tk.get('tipo')
        if tp == 'caneta':
            d = round(tk.get('d', .3), 2)
            if d not in penc:
                penc[d] = caneta(d)
            add(penc[d] * tk['g'] * 1.1, tk['t'])
        elif tp == 'lapis':
            add(lapis[i % 3] * tk['g'] * 1.3, tk['t'])
        elif tp == 'folha':
            add(folha[i % 2] * tk['g'] * 1.4, tk['t'])
        else:
            n = int(.08 * SR); t = np.arange(n) / SR
            add(np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 70) * tk['g'], tk['t'])
    if ev.get('final') is not None:
        for j, f in enumerate((523.25, 783.99)):
            add(madeira(f) * .06, ev['final'] + j * .16)
    _grava(out, saida)


def medir(f):
    """Loudness integrado (LUFS) e pico real (dBTP) de um arquivo de som (EBU R128, filtro ebur128 do ffmpeg)."""
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    resumo = err[err.rfind('Summary:'):]
    i = float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', resumo).group(1))
    tp = float(re.search(r'True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS', resumo).group(1))
    return {'I': i, 'TP': tp}


ALVO_LUFS, TETO_TP = -16.0, -1.5


def mixar(narr, sfx, saida, normalizar=False):
    """Narração (já em -16 LUFS) + efeitos, com limitador para não estourar. Com normalizar (a masterização), a mistura
    é levada a ALVO_LUFS com pico real <= TETO_TP: ganho medido e limitador com a latência compensada (alimiter
    latency=1), então nenhuma amostra sai do lugar. Devolve a medida final {I, TP}."""
    if not normalizar:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(narr), '-i', str(sfx), '-filter_complex',
                        '[0:a][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:level=false[a]',
                        '-map', '[a]', '-ar', '48000', '-ac', '2', str(saida)], check=True)
        return medir(saida)
    bruto = Path(saida).with_name(Path(saida).stem + '_soma.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(narr), '-i', str(sfx), '-filter_complex',
                    '[0:a][1:a]amix=inputs=2:normalize=0:duration=longest[a]', '-map', '[a]', '-ar', '48000', '-ac', '2',
                    '-c:a', 'pcm_f32le', str(bruto)], check=True)
    ganho, teto = ALVO_LUFS - medir(bruto)['I'], TETO_TP - 0.7
    for _ in range(4):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(bruto), '-af',
                        f'volume={ganho:.2f}dB,alimiter=limit={10 ** (teto / 20):.4f}:attack=5:release=60:level=false:latency=1',
                        '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(saida)], check=True)
        m = medir(saida)
        if m['TP'] <= TETO_TP and abs(m['I'] - ALVO_LUFS) <= 0.5:
            break
        if m['TP'] > TETO_TP:
            teto -= m['TP'] - TETO_TP + 0.2
        ganho += ALVO_LUFS - m['I']
    bruto.unlink()
    return m
