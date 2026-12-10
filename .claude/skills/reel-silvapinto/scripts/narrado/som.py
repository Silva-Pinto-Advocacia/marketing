"""Desenho de som dos moldes narrados: whoosh em cada troca de cena, impacto (forte ou leve) em cada
número/carimbo que bate e tiques no calendário e na contagem regressiva. Os tempos vêm da própria
página do molde (window.EVENTS), então o som acompanha qualquer roteiro.

Com eventos['perfil'] == 'plantao' (molde plantao_noticia_v1) o desenho é o de telejornal, todo sintetizado aqui
(nenhuma vinheta de emissora): vinheta de abertura (riser + batida grave + três notas de sino), whoosh curto e suave
nas trocas, batidas secas nos números, blip leve, tecla de máquina de escrever na manchete digitada, clique de
placa (split-flap) e um acorde curto no cartão final.

Uso como módulo: gerar_sfx(eventos, 'sfx.wav'); mixar('narr.wav', 'sfx.wav', 'mix.wav').
"""
import subprocess
import wave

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


def mixar(narr, sfx, saida):
    """Narração (já em -16 LUFS) + efeitos, com limitador para não estourar."""
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(narr), '-i', str(sfx), '-filter_complex',
                    '[0:a][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:level=false[a]',
                    '-map', '[a]', '-ar', '48000', '-ac', '2', str(saida)], check=True)
