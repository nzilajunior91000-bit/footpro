# fidélité de l'image filmée (zone sans dessin) et niveau des silences
import json,subprocess,numpy as np
C=json.load(open('coupes.json'))
def fr(f,t):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','gray','-']),np.uint8).reshape(1280,720).astype(float)
def src(i):
    o=0
    for a,b in C['v']:
        if i<o+b-a:return a+i-o
        o+=b-a
for i in (150,340,420,480,630,720):
    a=fr(C['f'],src(i)/30-.005 if src(i) else 0);b=fr('FOOTPRO-video.mp4',i/30-.005);z=(slice(420,660),slice(0,720));e=((a[z]-b[z])**2).mean();print(i,'PSNR',round(10*np.log10(65025/max(e,1e-9)),1))
