#!/usr/bin/env python3
"""Folha de conferencia das emendas: os 2 ultimos quadros antes de cada corte e os 2 primeiros depois.

Usage: python3 emendas.py <project_dir>      (depois do build_timeline.py; grava emendas.jpg no projeto)

Regra de 30/11/2026 (o dono: "e mantido um frame comigo olhando para o lado [...] tem que ser removido esse
finalzinho depois da minha fala"): toda emenda e conferida antes do render completo. Na folha, cada linha e uma emenda
(tempo de saida e os instantes do original); quadro com o olhar fora do normal (olhar.json) sai com moldura vermelha.
Olhar para o lado no fim de uma frase se resolve no build (olhar.py + regras.aparar_olhar); se ainda aparecer,
"olhar_limiar" menor no config.json.
"""
import json, os, sys
from PIL import Image, ImageDraw

proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
tl = json.load(open(os.path.join(proj, "timeline.json")))
fps = tl["fps"]; pre = os.path.join(proj, tl["framePrefix"])
olh = json.load(open(os.path.join(proj, "olhar.json"))) if os.path.exists(os.path.join(proj, "olhar.json")) else None
if olh:
    v = sorted(x for x in olh["h"] if x is not None); med = v[len(v) // 2]
TW, TH = 180, 320
linhas = tl.get("emendas") or []
folha = Image.new("RGB", (TW * 4 + 220, max(1, len(linhas)) * (TH + 8)), (20, 20, 22)); d = ImageDraw.Draw(folha)
ruins = 0
for k, em in enumerate(linhas):
    y = k * (TH + 8)
    d.text((8, y + 8), f"saida {em['out']:.2f}s\nfim {em['fim']:.2f}\nini {em['ini']:.2f}", fill=(240, 210, 140))
    idx = [int(em["fim"] * fps) - 1, int(em["fim"] * fps), int(em["ini"] * fps) + 1, int(em["ini"] * fps) + 2]
    for j, i in enumerate(idx):
        f = f"{pre}{max(1, i):05d}.jpg"
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGB"); im.thumbnail((TW, TH)); x = 220 + j * TW
        folha.paste(im, (x, y))
        h = olh["h"][max(1, i) - 1] if olh and max(1, i) - 1 < len(olh["h"]) else None
        if h is not None and abs(h - med) > 0.3:
            ruins += 1; d.rectangle([x, y, x + im.width - 1, y + im.height - 1], outline=(230, 40, 40), width=6)
out = os.path.join(proj, "emendas.jpg"); folha.save(out, quality=85)
print(f"emendas: {len(linhas)} cortes em {out}" + (f"; {ruins} quadros com o olhar para o lado (moldura vermelha)" if ruins else ""))
