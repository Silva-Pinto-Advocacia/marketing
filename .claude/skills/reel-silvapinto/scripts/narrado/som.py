"""Desenho de som dos moldes narrados: whoosh em cada troca de cena, impacto (forte ou leve) em cada
número/carimbo que bate e tiques no calendário e na contagem regressiva. Os tempos vêm da própria
página do molde (window.EVENTS), então o som acompanha qualquer roteiro.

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


def mixar(narr, sfx, saida):
    """Narração (já em -16 LUFS) + efeitos, com limitador para não estourar."""
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(narr), '-i', str(sfx), '-filter_complex',
                    '[0:a][1:a]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89:level=false[a]',
                    '-map', '[a]', '-ar', '48000', '-ac', '2', str(saida)], check=True)
