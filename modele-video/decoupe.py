"""Découpe la personne image par image (pour faire passer le texte derrière elle). Crée masque.mkv.
Usage : python3 decoupe.py config.json   (télécharge le modèle RVM la première fois, 15 Mo)"""
import json, os, subprocess, sys, time, urllib.request
import numpy as np, onnxruntime as ort
CONF = json.load(open(sys.argv[1])); SRC = CONF['video']
ICI = os.path.dirname(os.path.abspath(__file__)); MODELE = os.path.join(ICI, 'rvm.onnx')
if not os.path.exists(MODELE):
    urllib.request.urlretrieve('https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx', MODELE)
W, H = 1080, 1920
s = ort.InferenceSession(MODELE, providers=['CPUExecutionProvider'])
rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; ds = np.array([0.25], np.float32)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'ffv1', CONF.get('masque', 'masque.mkv')], stdin=subprocess.PIPE)
i = 0; t0 = time.time()
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    x = np.frombuffer(b, np.uint8).reshape(H, W, 3).transpose(2, 0, 1)[None].astype(np.float32) / 255
    fgr, pha, *rec = s.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': ds})
    enc.stdin.write((pha[0, 0] * 255).clip(0, 255).astype(np.uint8).tobytes())
    i += 1
    if i % 100 == 0: print(i, 'images', round(time.time() - t0), 's', flush=True)
enc.stdin.close(); enc.wait(); print('masque ok', i)
