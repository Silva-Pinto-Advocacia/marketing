#!/usr/bin/env python3
"""Mede, quadro a quadro, para onde ele olha (olhar.json), para o build cortar o olhar para o lado.

Usage: python3 olhar.py <project_dir> [modelo.task]

Regra de 30/11/2026 (o dono, sobre o reel ConcursosRJ): "e mantido um frame comigo olhando para o lado, onde eu estou
olhando para o texto. Isso fica feio, tem que ser removido esse finalzinho depois da minha fala em que eu olho para o
lado." Na pausa depois de cada frase ele baixa os olhos para o roteiro; a cabeca quase nao gira, so os olhos. Por isso
a medida e o olhar (as blendshapes eyeLookIn/eyeLookOut do FaceLandmarker do MediaPipe), nao a posicao do rosto.

Grava olhar.json: {"fps": 24, "h": [...], "v": [...]} com um valor por quadro de src_frames (h: olhar horizontal,
-1 a 1; v: para baixo positivo; null sem rosto). O build_timeline.py le o arquivo e tira das pausas os quadros em que
o olhar sai do normal dele (regras.aparar_olhar). Sem MediaPipe ou sem o modelo, avisa e sai sem erro: o build segue
sem a medida (e a conferencia das emendas na previa fica so no olho).

Dependencias: pip install mediapipe opencv-python-headless; no Linux sem tela, apt-get install libegl1 libgles2.
O modelo (3,7 MB) e baixado uma vez para ~/.cache/reel-silvapinto/.
"""
import json, os, sys, time, urllib.request

proj = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
cfg = json.load(open(os.path.join(proj, "config.json")))
frames = os.path.join(proj, cfg.get("frames", "src_frames"))
URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
modelo = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/.cache/reel-silvapinto/face_landmarker.task")
try:
    import cv2, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    if not os.path.exists(modelo):
        os.makedirs(os.path.dirname(modelo), exist_ok=True)
        urllib.request.urlretrieve(URL, modelo)
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=modelo), output_face_blendshapes=True, num_faces=1,
        running_mode=vision.RunningMode.IMAGE))
except Exception as e:   # sem mediapipe, sem libEGL ou sem rede: o build segue sem a medida
    print(f"olhar: medida indisponivel ({type(e).__name__}: {e}); o olhar para o lado fica para a conferencia das emendas")
    sys.exit(0)
n = len([f for f in os.listdir(frames) if f.endswith(".jpg")])
H, V = [], []; t0 = time.time()
for i in range(1, n + 1):
    im = cv2.imread(os.path.join(frames, f"f{i:05d}.jpg"))
    if im is None: H.append(None); V.append(None); continue
    h, w = im.shape[:2]; im = cv2.resize(im, (w // 2, h // 2))
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
    if not r.face_blendshapes: H.append(None); V.append(None); continue
    b = {c.category_name: c.score for c in r.face_blendshapes[0]}
    # olho esquerdo olhando para fora = olho direito olhando para dentro = olhar para um lado
    H.append(round((b["eyeLookOutLeft"] - b["eyeLookInLeft"] + b["eyeLookInRight"] - b["eyeLookOutRight"]) / 2, 3))
    V.append(round((b["eyeLookDownLeft"] + b["eyeLookDownRight"] - b["eyeLookUpLeft"] - b["eyeLookUpRight"]) / 2, 3))
det.close()
json.dump({"fps": 24, "h": H, "v": V}, open(os.path.join(proj, "olhar.json"), "w"))
print(f"olhar: {n} quadros em {time.time() - t0:.0f}s ({sum(x is None for x in H)} sem rosto)")
