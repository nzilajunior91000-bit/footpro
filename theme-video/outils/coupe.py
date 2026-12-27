# silences raccourcis ; la coupe image est placée, dans le silence, là où les deux poses se ressemblent le plus
import json,subprocess,numpy as np
import sys;F=sys.argv[1]  # vidéo d'origine
# G : silences à réduire (début, fin, durée à garder) ; S : images où un collage existe déjà dans la vidéo
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',F,'-vf','scale=90:160,format=gray','-f','rawvideo','-']),np.uint8).reshape(-1,160,90).astype(float)
G=[(1.53,1.78,.09),(2.16,2.31,.08),(4.03,4.30,.14),(7.90,8.15,.12),(10.29,10.59,.09),(11.39,11.97,.13),(12.99,13.17,.08),(13.71,13.95,.07),(16.72,16.99,.12),(20.83,21.18,.13),(24.55,25.18,.12),(29.20,29.81,.09)]
deb,fin=0,round(30.6*30)
S=[51,125,240,351,508,634,742,881]
cuts=[]
for a,b,r in G:
    n=round((b-a-r)*30)
    if n<1:continue
    best=None
    for d in (n-1,n,n+1):
        if d<1 or (b-a)-d/30<.05:continue
        for s in range(round(a*30)-4,round(b*30)-d+5):
            if s+d>=len(v):continue
            c=abs(v[s-1]-v[s+d-1]).mean()+abs(v[s]-v[s+d]).mean()+abs(d-n)*.4
            if any(s<=k<=s+d for k in S):c=0+abs(d-n) if any(s<=k<=s+d for k in S) else c
            if best is None or c<best[0]:best=(c,s,d)
    c,s,d=best
    # son : on retire exactement la même durée, au milieu du silence
    m=(a+b)/2-d/60;m=max(a+.02,min(b-.02-d/30,m)) if b-a-d/30>.04 else a+.01
    cuts.append((s,d,round(m,4)));print(f'{a}-{b} image {s/30:.2f} retire {d/30:.2f}s ecart {c/2:.1f}')
vid=[];p=deb
for s,d,_ in cuts:vid.append((p,s));p=s+d
vid.append((p,fin))
son=[];p=deb/30
for s,d,m in cuts:son.append((p,m));p=m+d/30
son.append((p,fin/30))
print(sum(b-a for a,b in vid)/30,sum(b-a for a,b in son))
mots=json.load(open('mots.json'));R=[]
def t2(t):
    o=0
    for a,b in son:
        if t<a:return o
        if t<=b:return o+t-a
        o+=b-a
    return o
R=[(round(t2(a),2),round(t2(b),2),w) for a,b,w in mots];print(' '.join(f'{w.strip()}[{a}]' for a,b,w in R));json.dump(R,open('mots2.json','w'))
json.dump({'v':vid,'a':son,'f':F},open('coupes.json','w'))
o=0;print('coupes image',[round((o:=o+b-a)/30,2) for a,b in vid])
print('plans',[round(sum(max(0,min(b,k)-a) for a,b in vid)/30,2) for k in S])
