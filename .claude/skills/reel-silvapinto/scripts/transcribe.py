#!/usr/bin/env python3
"""Transcribe the source video with word timestamps (faster-whisper, CPU).

Usage: python3 transcribe.py <project_dir> [model=medium]
Writes words.json ([{"w","s","e"}]) and sents.json ([{"s","e","t"}]) into the project dir. Palavra com mais de 1 s
ou buraco de mais de 1,5 s dentro da frase (indicio de regravacao escondida pelo vad_filter) e retranscrita sem o
filtro e impressa, para achar a tentativa errada ("regravacoes" no config.json).
The medium model takes ~1 min per minute of audio on 4 CPU cores; "small" is 3x faster and fine for drafts.
"""
import json, os, subprocess, sys, shutil

proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
model_name = sys.argv[2] if len(sys.argv) > 2 else "medium"
cfg = json.load(open(os.path.join(proj, "config.json")))
video = os.path.join(proj, cfg["video"])
wav = os.path.join(proj, "audio16k.wav")
ff = shutil.which("ffmpeg")
if not ff:
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)

from faster_whisper import WhisperModel
m = WhisperModel(model_name, device="cpu", compute_type="int8")
segs, _ = m.transcribe(wav, language=cfg.get("language", "pt"), word_timestamps=True, vad_filter=True, beam_size=5)
words, sents = [], []
for s in segs:
    sents.append({"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip()})
    for w in s.words:
        words.append({"w": w.word.strip(), "s": round(float(w.start), 2), "e": round(float(w.end), 2)})
json.dump(words, open(os.path.join(proj, "words.json"), "w"), ensure_ascii=False)
json.dump(sents, open(os.path.join(proj, "sents.json"), "w"), ensure_ascii=False, indent=1)
print(f"{len(words)} words, {len(sents)} sentences")
for s in sents: print(f"[{s['s']:6.2f}-{s['e']:6.2f}] {s['t']}")

# (30/11/2026) regravacoes: o vad_filter esconde a tentativa errada de uma frase que ele gravou de novo (no reel
# ConcursosRJ, "2014" ficou com 6,7 s e a 1a tentativa sumiu dentro dela). Cada palavra com mais de 1 s e cada buraco
# de mais de 1,5 s dentro da frase e retranscrito SEM vad_filter: se aparecer a frase duas vezes, a tentativa errada e
# o silencio vao para "regravacoes" no config.json e words.json/sents.json ganham os tempos da tentativa boa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regras
susp = regras.suspeitas_de_regravacao(words)
if susp:
    import wave, numpy as np
    wf = wave.open(wav); sr = wf.getframerate()
    x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    for a, b, motivo in susp:
        a0 = max(0.0, a - 4.0); b0 = min(len(x) / sr, b + 1.5)
        ss, _ = m.transcribe(x[int(a0 * sr):int(b0 * sr)], language=cfg.get("language", "pt"), word_timestamps=True,
                             vad_filter=False, beam_size=5, condition_on_previous_text=False)
        print(f"suspeita de regravacao em {a:.1f}-{b:.1f}s ({motivo}); sem vad_filter, {a0:.1f}-{b0:.1f}s:")
        for s in ss:
            print(f"   [{s.start + a0:6.2f}-{s.end + a0:6.2f}] {s.text.strip()}")
