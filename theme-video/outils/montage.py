# Exemple complet : vidéo « Mercato » (27/12/2026). Pour une nouvelle vidéo, changer FB, FIN, SC, MOTS, SUB, FORT et les scènes.
import subprocess,sys,json,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H,FPS=1080,1920,30; FB=27.9; FIN=30.4; N=int(FIN*FPS)
SANS='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf';SEMI='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf';SERIF='InstrumentSerif-italic.ttf'
NUIT=(5,13,34);BLEU=(11,108,255);CIEL=(125,185,255);BLANC=(255,255,255);VERT=(34,197,94);_f={}
def F(p,s):
    s=int(s);return _f.setdefault((p,s),ImageFont.truetype(p,s))
cl=lambda x:max(0.,min(1.,x))
def ease(x):return 1-(1-cl(x))**3
def smooth(x):x=cl(x);return x*x*(3-2*x)
def back(x):x=cl(x);c=1.7;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def vis(t,a,b,o=.1):return 0 if t<a or t>=b else min(ease((t-a)/.16),cl((b-t)/o))
SC=[(.88,2.0,'portes'),(8.55,10.6333,'carrousel'),(12.05,13.35,'dubai'),(14.5,15.5,'roumanie'),(16.7,17.95,'agents'),(21.2,22.98,'annonce'),(26.1,FB,'calendrier')]
MOTS=[(.4,.88,'Mercato','sans'),(2.7,3.8333,'opportunité','serif'),(6.1,7.5333,'zéro rêve','serif'),(7.6,8.55,'agents','serif'),(18.15,19.4666,'clubs','serif'),(19.55,20.4,'toi aussi','serif'),(23.1,24.2,'abonne-toi','serif')]
SUB=[(.02,.42,'','Les gars'),(.44,.88,'le','Mercato'),(.9,1.62,'va ouvrir','ses portes'),(1.64,2.12,'','et toi'),(2.14,2.68,'tu ne veux','toujours pas'),(2.7,3.8333,'saisir ton','opportunité'),
(4.15,4.55,'',"Aujourd'hui"),(4.57,5.02,'comme je','l\'ai dit'),(5.04,5.98,'dans toutes','mes vidéos'),(6.02,6.58,'on ne','vend'),(6.6,7.5333,'de rêve','à personne'),
(7.85,8.58,'De nombreux','agents'),(8.6,9.2,'commencent','déjà'),(9.22,9.95,'à mettre leur','annonce'),(9.97,10.8,'comme vous pouvez','le voir'),
(10.95,11.93,'Certains recherchent','des joueurs'),(11.95,12.56,'pour aller','jouer'),(12.58,13.33,'à','Dubaï'),(13.38,14.16,'Certains recherchent','des joueurs'),(14.18,14.74,'pour aller','jouer'),(14.76,15.5,'en','Roumanie'),
(15.62,16.4,'De nombreux','agents'),(16.42,17.17,'commencent à','être'),(17.19,17.95,'sur la','plateforme'),(18.02,18.65,'De nombreux','clubs'),(18.67,19.4666,'commencent à','arriver'),
(19.55,19.9,'Si','toi aussi'),(19.92,20.8,'tu veux pouvoir','postuler'),(20.82,21.85,'dans certaines','opportunités'),(21.87,22.98,"qu'il y a déjà",'sur le site'),
(23.1,23.44,'','abonne-toi'),(23.46,23.92,'à mon','compte'),(23.94,24.62,'et','écris-moi'),(24.64,25.35,'en DM','FOOTPRO'),(25.37,26.12,"et je t'envoie",'un lien'),(26.14,27.03,'totalement','gratuit'),(27.05,FB,'pendant','un mois')]
g=np.linspace(0,1,H)[:,None,None];FOND=Image.fromarray(np.repeat(np.array(NUIT)*(1-g*.5)+np.array((14,38,92))*g*.5,W,1).astype('uint8')).convert('RGBA')
def bas(a,b,m):
    q=np.zeros((H,W,4),np.uint8);q[...,:3]=NUIT;q[...,3]=(smo(np.clip((np.linspace(0,1,H)-a)/b,0,1))*m)[:,None];return Image.fromarray(q,'RGBA')
smo=lambda x:x*x*(3-2*x)
BAS=bas(.60,.16,244);BASV=bas(.66,.16,125)
_e=Image.open('emb.png').convert('RGBA').crop((17,17,175,175)).resize((632,632),Image.LANCZOS);_r=Image.new('L',(632,632),0);ImageDraw.Draw(_r).ellipse((6,6,625,625),fill=255);_e.putalpha(_r.filter(ImageFilter.GaussianBlur(1.5)));emb=_e
def txt(im,xy,s,f,c,k=1,anchor='ls',ombre=0):
    if k<=0 or not s:return
    bb=f.getbbox(s,anchor=anchor);m=30;x0=int(xy[0]+bb[0])-m;y0=int(xy[1]+bb[1])-m;w=int(bb[2]-bb[0])+2*m+2;h=int(bb[3]-bb[1])+2*m+6
    l=Image.new('RGBA',(w,h),(c if not ombre else NUIT)+(0,));d=ImageDraw.Draw(l);p=(xy[0]-x0,xy[1]-y0)
    if ombre:
        d.text((p[0],p[1]+4),s,font=f,fill=NUIT+(ombre,),anchor=anchor);l=l.filter(ImageFilter.GaussianBlur(9))
        z=Image.new('RGBA',(w,h),c+(0,));ImageDraw.Draw(z).text(p,s,font=f,fill=c+(255,),anchor=anchor);l.alpha_composite(z)
    else:d.text(p,s,font=f,fill=c+(255,),anchor=anchor)
    if k<1:l.putalpha(l.getchannel('A').point(lambda v:int(v*k)))
    im.paste(l,(x0,y0),l) if im.mode=='RGB' else poser(im,l,x0,y0)
def poser(im,l,x,y):
    x,y=int(x),int(y);a=max(0,-x);b=max(0,-y);c=min(l.width,im.width-x);d=min(l.height,im.height-y)
    if c>a and d>b:im.alpha_composite(l.crop((a,b,c,d)),(x+a,y+b))
def arr(im,r):
    m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255);im=im.convert('RGBA');im.putalpha(m.resize(im.size,Image.LANCZOS));return im
def ombre(im,l,x,y,k=1):
    s=Image.new('RGBA',(l.width+80,l.height+80),NUIT+(0,));q=Image.new('L',s.size,0);q.paste(l.getchannel('A').point(lambda v:int(v*.4*k)),(40,52));s.putalpha(q.filter(ImageFilter.GaussianBlur(18)));poser(im,s,x-40,y-40);poser(im,l,x,y)
def rr(w,h,r,c):
    S=2;p=Image.new('RGBA',(int(w)*S,int(h)*S),c[:3]+(0,));ImageDraw.Draw(p).rounded_rectangle((0,0,p.width-1,p.height-1),r*S,fill=c);return p.resize((int(w),int(h)),Image.LANCZOS)
def sauter(im,l,cx,cy,k,om=1):
    if k<.06:return
    if abs(k-1)>.004:l=l.resize((max(1,int(l.width*k)),max(1,int(l.height*k))),Image.LANCZOS)
    ombre(im,l,cx-l.width/2,cy-l.height/2,om)
# sous-titres centrés : petite ligne droite, grand mot en italique qui monte
def sous(im,t):
    for a,b,p,q in SUB:
        k=vis(t,a,b,.06)
        if k<=0:continue
        fp=q=='FOOTPRO';s=124 if fp else 164;f=F(SANS if fp else SERIF,s)
        while f.getlength(q)>880:s-=4;f=F(SERIF,s)
        dy=int((1-ease((t-a)/.2))*22);txt(im,(W/2,1452+dy),p,F(SEMI,52),BLANC,k,'ms',190)
        u=(t-a-.05)/.24;k2=vis(t,a+.05,b,.06);dy=int((1-ease(u))*60)
        if fp:
            x=W/2-f.getlength(q)/2;txt(im,(x,1582+dy),'FOOT',f,BLANC,k2,ombre=190);txt(im,(x+f.getlength('FOOT'),1582+dy),'PRO',f,(60,150,255),k2,ombre=190)
        else:
            sc=any(a0<=t<b0 for a0,b0,_ in SC);txt(im,(W/2,1590+dy),q,f,CIEL if sc else BLANC,k2,'ms',200 if sc else 255)
TETE={'zéro rêve':(520,340,430),'toi aussi':(520,340,430)}
def tetex(t):return 540.
def derriere(im,t):
    for a,b,m,st in MOTS:
        k=vis(t,a,b,.07)
        if k<=0:continue
        p=SANS if st=='sans' else SERIF;s=430
        while F(p,s).getlength(m)>1000:s-=4
        u=ease((t-a)/.35);yb=(505 if st=='sans' else 520)+int((1-u)*110)
        if m=='FOOTPRO':
            f=F(p,s);x=W/2-f.getlength(m)/2;txt(im,(x,yb),'FOOT',f,NUIT,k);txt(im,(x+f.getlength('FOOT'),yb),'PRO',f,BLEU,k)
        elif m in TETE:
            hx=TX(t);A,B=m.split();s=420
            while F(p,s).getlength(A)>hx-150 or F(p,s).getlength(B)>1080-hx-150:s-=4
            txt(im,(hx-125,yb+150),A,F(p,s),BLEU,k,'rs');txt(im,(hx+125,yb+150),B,F(p,s),BLEU,k)
        else:txt(im,(W/2,yb),m,F(p,s),BLEU,k,'ms')
TXP=json.load(open('tete.json')) if os.path.exists('tete.json') else {}
def TX(t):return TXP.get(str(int(t*30)),540.)
def vide():return Image.new('RGBA',(W,H),(0,0,0,0))
def bouton(o,t,a,ap_t,avant,apres,larg,y=1190):
    ap=t>=ap_t;k=back((t-a)/.26);k*=1-.08*math.sin(math.pi*cl((t-ap_t+.08)/.16));c=rr(larg,130,62,(255,255,255,255) if ap and apres else BLEU+(255,))
    ImageDraw.Draw(c).text((larg/2,65),apres if ap and apres else avant,font=F(SEMI,54),fill=NUIT if ap and apres else BLANC,anchor='mm');sauter(o,c,W/2,y,k)
def visage(t):
    d=None
    if any(a<=t<b for a,b,*_ in MOTS):d=vide();derriere(d,t)
    o=vide()
    if 20.42<=t<21.2:bouton(o,t,20.44,20.9,'Postuler','Candidature envoyée',680)
    if 23.12<=t<24.2:bouton(o,t,23.14,23.6,"S'abonner",'Abonné(e)',480)
    if 24.25<=t<25.45:
        k=back((t-24.27)/.3);c=rr(800,300,44,(255,255,255,255));d2=ImageDraw.Draw(c);c.alpha_composite(emb.resize((84,84),Image.LANCZOS),(36,30));d2.text((142,72),'FOOTPRO',font=F(SEMI,42),fill=NUIT,anchor='lm');d2.line((0,140,800,140),fill=(226,232,242),width=3)
        n=int(cl((t-24.62)/.36)*7+.01);q='FOOTPRO'[:n]
        if t<25.05:
            c.alpha_composite(rr(728,96,48,(238,242,249,255)),(36,172));d2.text((76,220),q or 'Message…',font=F(SEMI,42),fill=NUIT if q else (140,152,175),anchor='lm')
            if q:x=80+F(SEMI,42).getlength(q);d2.line((x,198,x,242),fill=BLEU,width=4)
        else:
            u=back((t-25.05)/.2);b=rr(290,96,48,BLEU+(255,));ImageDraw.Draw(b).text((145,48),'FOOTPRO',font=F(SEMI,44),fill=BLANC,anchor='mm');b=b.resize((max(1,int(290*u)),max(1,int(96*u))),Image.LANCZOS);c.alpha_composite(b,(max(0,764-b.width),220-b.height//2))
        sauter(o,c,W/2,1165,k)
    if 25.5<=t<26.1:
        k=back((t-25.52)/.26);c=rr(760,150,44,(255,255,255,255));c.alpha_composite(emb.resize((96,96),Image.LANCZOS),(30,27));d2=ImageDraw.Draw(c);d2.text((152,54),'Ton lien FOOTPRO',font=F(SEMI,44),fill=NUIT,anchor='lm');d2.text((152,104),'footpro.site',font=F(SEMI,38),fill=BLEU,anchor='lm');sauter(o,c,W/2,1190,k)
    return d,o
_c={}
def entree(o,u):
    e=1-ease(u/.26)
    if e<=.003:return o
    q=Image.new('RGBA',(W,H),NUIT+(255,));q.paste(o,(0,int(e*520)));return q

MO=np.load('monde.npy')
LI=[(1072,1448),(1835,2128),(2174,2466),(2512,2806),(2853,3145)]
def calques(t):
    """(derrière la personne, devant) ; None derrière = rien ; devant opaque = plein écran"""
    if t>=FB:return None,fin(t),1
    n=next((n for a,b,n in SC if a<=t<b),None);d,o=(None,G[n](t)) if n else visage(t);sous(o,t)
    ImageDraw.Draw(o).rectangle((0,0,int(W*t/FB),9),fill=(60,150,255,255));return d,o,bool(n)
w0,h0=720,1280
def compose(t,fr,mask):
    d,o,plein=calques(t)
    if plein:return np.asarray(o.convert('RGB').resize((w0,h0),Image.LANCZOS),np.uint16)*257
    if d is not None:
        if mask is not None:d.putalpha(ImageChops.multiply(d.getchannel('A'),Image.fromarray(255-mask)))
        d.alpha_composite(o);o=d
    A=np.asarray(o.convert('RGBa').resize((w0,h0),Image.LANCZOS),np.float32);al=A[...,3:]/255;z=fr.copy();m=al[...,0]>0
    z[m]=(fr[m]*(1-al[m])+A[...,:3][m]*257+.5).clip(0,65535).astype(np.uint16);return z
# ===== nouveau design : mur clair, papier, punaises, feutre bleu =====
ENCRE=(17,24,44);PAP=(250,247,241);FE=(20,92,235)
rg=np.random.default_rng(7)
def bruit(h,w,s):
    a=Image.fromarray(rg.standard_normal((max(2,int(h/s)+3),max(2,int(w/s)+3))).astype(np.float32),'F').resize((w,h),Image.BICUBIC);a=np.asarray(a);return a/a.std()
def _mur():
    p='mur.png'
    if not os.path.exists(p):
        h,w=H,W;b=bruit(h,w,260)*2.6+bruit(h,w,90)*1.6+bruit(h,w,28)*.9
        r=bruit(h,w,14)*.5+bruit(h,w,5)*.35+bruit(h,w,40)*1.1;gy,gx=np.gradient(r);b=b+np.clip((gx+gy)*9,-7,7)+bruit(h,w,1.2)*1.3
        q=np.array((221,214,205),np.float32)[None,None]+b[...,None]*np.array((1,.99,.96));Image.fromarray(q.clip(0,255).astype('uint8')).save(p)
    return Image.open(p).convert('RGBA')
MUR=_mur()
def _lum():
    w,h=1500,2340;l=Image.new('L',(w,h),0);d=ImageDraw.Draw(l)
    for i in range(3):
        for j in range(4):
            x=150+i*430;y=-160+j*600;f=lambda a,b:(a+.10*b-60,b+.34*a)
            d.polygon([f(x,y),f(x+385,y),f(x+385,y+545),f(x,y+545)],fill=255)
    a=np.asarray(l.filter(ImageFilter.GaussianBlur(26)),np.float32)/255
    return .80+.235*a
LUM=_lum()
def eclairer(o,t):
    dx=150+18*t%120;x=int(dx);y=min(LUM.shape[0]-H,int(120+6*t));l=LUM[y:y+H,x:x+W]
    a=np.asarray(o.convert('RGB'),np.float32);t3=np.array((1.0,.995,.985),np.float32)
    k=l[...,None]*(t3 if 0 else 1);k=np.concatenate([k,k*1.0-.004,k*1.0+(1-k)*.05],-1);return Image.fromarray((a*k).clip(0,255).astype('uint8')).convert('RGBA')
def cam(o,u,d,z=.045,cy=.4):
    q=1+z*smooth(u/d);w,h=W/q,H/q;return o.resize((W,H),Image.BICUBIC,box=(W/2-w/2,H*cy-h*cy,W/2+w/2,H*cy+h*(1-cy)))
def papier(im,rug=2.2):
    """image -> feuille imprimée : grain, teinte chaude, bord légèrement irrégulier"""
    im=im.convert('RGB');w,h=im.size;a=np.asarray(im,np.float32)*np.array((.985,.972,.945),np.float32);a=a*(1+.012*bruit(h,w,1.3)[...,None]+.010*bruit(h,w,60)[...,None]);a=a+(18*(1-a/255))
    y,x=np.mgrid[0:h,0:w].astype(np.float32);e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));n=bruit(h,w,9)*.6+bruit(h,w,30)*.6
    m=np.clip(e-rug-n*rug*.55,0,1);a=a+(np.clip(1-(e-rug)/4,0,1)*10)[...,None]
    q=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA');q.putalpha(Image.fromarray((m*255).astype('uint8')));return q
def punaise(r=25,c=FE):
    S=3;n=int(r*4);p=Image.new('RGBA',(n*S,n*S),(20,16,12,0));d=ImageDraw.Draw(p);k=n*S/2;R=r*S
    d.ellipse((k-R*.75+R*.65,k-R*.55+R*.95,k+R*.95+R*.65,k+R*.95+R*.95),fill=(20,16,12,150));p=p.filter(ImageFilter.GaussianBlur(R*.22))
    yy,xx=np.mgrid[0:n*S,0:n*S];q=np.sqrt((xx-k)**2+(yy-k)**2);li=np.clip(1-np.sqrt((xx-k+R*.35)**2+(yy-k+R*.4)**2)/(R*1.55),0,1)
    a=np.zeros((n*S,n*S,4),np.float32);a[...,:3]=np.array(c)*(.42+.85*li[...,None]);s=np.clip(1-np.sqrt((xx-k+R*.38)**2+(yy-k+R*.42)**2)/(R*.34),0,1)[...,None];a[...,:3]+=(255-a[...,:3])*s*.9;a[...,3]=np.clip(R-q+.5,0,1)*255
    p.alpha_composite(Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'));return p.resize((n,n),Image.LANCZOS)
PUN=punaise()
def objet(p,ang=0,pun=1,om=1,px=0):
    """feuille tournée + ombre portée (lumière en haut à gauche) + punaise ; centre conservé"""
    m=90;q=Image.new('RGBA',(p.width+2*m,p.height+2*m),(0,0,0,0));q.paste(p,(m,m));q=q.rotate(ang,Image.BICUBIC,expand=True);al=q.getchannel('A')
    s=np.zeros((q.height,q.width),np.float32)
    for dx,dy,b,k in ((5,6,5,.34),(17,24,20,.30)):s=1-(1-s)*(1-k*om*np.asarray(ImageChops.offset(al,dx,dy).filter(ImageFilter.GaussianBlur(b)),np.float32)/255)
    o=np.zeros((q.height,q.width,4),np.uint8);o[...,:3]=(38,31,26);o[...,3]=(s*255).astype('uint8');o=Image.fromarray(o,'RGBA');o.alpha_composite(q)
    if pun:
        a=math.radians(ang);v=-(p.height/2-34);o.alpha_composite(PUN,(int(q.width/2+v*math.sin(a)+px*math.cos(a)-PUN.width/2),int(q.height/2+v*math.cos(a)-px*math.sin(a)-PUN.height/2)))
    return o
def pose(o,s,cx,cy,u,d=.24):
    """la feuille arrive vers le mur : plus grande puis plaquée, petit rebond"""
    if u<=0:return
    k=cl(u/d);e=1+.30*(1-k)**3-.018*math.sin(math.pi*cl((u-d)/.14));a=cl(u/.09)
    if e!=1:s=s.resize((int(s.width*e),int(s.height*e)),Image.BILINEAR)
    if a<1:s=s.copy();s.putalpha(s.getchannel('A').point(lambda v:int(v*a)))
    poser(o,s,cx-s.width/2,cy-s.height/2)
def ca(n,f):
    global rg
    if n not in _c:
        import zlib;rg=np.random.default_rng(zlib.crc32(n.encode()));_c[n]=f()
    return _c[n]
def cap(n,b,w):
    q=Image.open(f'c_{n}.png').convert('RGB').crop(b);return q.resize((w,int(q.height*w/q.width)),Image.LANCZOS)
def feuille(w,h,c=PAP):return Image.new('RGB',(w,h),c)
def feutre(o,pts,p,c=FE,l=13):
    """trait de feutre qui se dessine"""
    n=int(len(pts)*cl(p))
    if n<2:return
    S=2;xs=[q[0] for q in pts];ys=[q[1] for q in pts];x0,y0=min(xs)-20,min(ys)-20;w,h=int(max(xs)-x0+20),int(max(ys)-y0+20);z=Image.new('RGBA',(w*S,h*S),c+(0,));d=ImageDraw.Draw(z);v=[((x-x0)*S,(y-y0)*S) for x,y in pts[:n]]
    for i,(x,y) in enumerate(v):
        r=l*S/2*(.86+.14*math.sin(i*.21))
        d.ellipse((x-r,y-r,x+r,y+r),fill=c+(235,))
    poser(o,z.resize((w,h),Image.LANCZOS),x0,y0)
def lisse(P,n=26):
    o=[]
    for (a,b),(c,d) in zip(P,P[1:]):o+=[(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
    return o
# 1. calendrier : décembre tombe, janvier apparaît
def page(mois,an,bas_,coul):
    p=feuille(760,900);d=ImageDraw.Draw(p);d.rectangle((0,0,760,230),fill=coul);d.text((380,130),mois,font=F(SANS,104),fill=(255,255,255),anchor='mm')
    d.text((380,500),an,font=F(SANS,268),fill=ENCRE,anchor='mm');d.text((380,762),bas_,font=F(SERIF,96),fill=ENCRE,anchor='mm')
    for x in range(60,760,80):d.ellipse((x-11,20,x+11,42),fill=(120,112,104))
    return p
def portes(t):
    u=t-.88;o=MUR.copy();poser(o,s:=ca('jan',lambda:objet(papier(page('JANVIER','2027','le mercato ouvre',FE)),-1.6)),540-s.width/2,740-s.height/2)
    v=max(0,u-.16)
    if v<.75:
        s=ca('dec',lambda:objet(papier(page('DÉCEMBRE','2026','mercato fermé',(96,101,116))),-1.6,1))
        if v>0:s=s.rotate(-46*v-60*v*v,Image.BILINEAR,expand=True)
        poser(o,s,540+260*v-s.width/2,740+240*v+3300*v*v-s.height/2)
    return eclairer(cam(o,u,1.12,.06),t)
# 2. les vraies annonces punaisées au mur
PL=[('annonce1',285,335,-3.2,500),('annonce2',800,365,2.6,500),('annonce3',275,960,2.2,500),('annonce4',806,985,-2.4,500),('annonce5',540,690,-1.2,640)]
def carrousel(t):
    u=t-8.55;o=MUR.copy()
    for (n,x,y,a,w),q in zip(PL,(-.2,.16,.42,.68,1.1)):
        if u>q:pose(o,ca('a'+n,lambda:objet(papier(cap(n,(46,366,1035,1520),w)),a)),x,y,u-q)
    return eclairer(cam(o,u,2.1,.05,.36),t)
# 3-4. carte papier, épingle, fil et vraie annonce
def carte(lo,la,z=13.5,w=960,h=800):
    S=2;p=Image.new('RGB',(w*S,h*S),(232,238,244));d=ImageDraw.Draw(p)
    for k in range(-60,61,10):
        x=(w/2+(k-(lo%10))*z)*S;y=(h*.56+(k+(la%10))*z*1.12)*S;d.line((x,0,x,h*S),fill=(214,223,233),width=3);d.line((0,y,w*S,y),fill=(214,223,233),width=3)
    m=Image.new('L',p.size,0);e=ImageDraw.Draw(m)
    for a,b in MO:
        x=(w/2+(a-lo)*z)*S;y=(h*.56-(b-la)*z*1.12)*S
        if -60<x<w*S+60 and -60<y<h*S+60:r=z*S*1.05;rx=r/max(.35,math.cos(math.radians(b)));e.ellipse((x-rx,y-r,x+rx,y+r),fill=255)
    m=m.filter(ImageFilter.GaussianBlur(z*S*.42)).point(lambda v:max(0,min(255,(v-118)*9)));p.paste((255,255,255),(0,0),m.filter(ImageFilter.MaxFilter(9)));p.paste((158,178,206),(0,0),m);p=p.resize((w,h),Image.LANCZOS)
    a=np.asarray(p,np.float32).copy()
    for i in range(1,4):x=w*i//4;a[:,x-26:x]*=np.linspace(1,.90 if i%2 else 1.05,26)[None,:,None];a[:,x:x+26]*=np.linspace(1.05 if i%2 else .90,1,26)[None,:,None]
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def epingle(r=46,c=FE):
    S=3;w,h=r*2+20,int(r*3)+20;p=Image.new('RGBA',(w*S,h*S),c+(0,));d=ImageDraw.Draw(p);x=w/2*S;y=(r+8)*S;R=r*S;b=(h-6)*S
    d.polygon([(x-R*.93,y+R*.38),(x+R*.93,y+R*.38),(x,b)],fill=c+(255,));d.ellipse((x-R,y-R,x+R,y+R),fill=c+(255,));d.ellipse((x-R*.42,y-R*.42,x+R*.42,y+R*.42),fill=(255,255,255,255));return p.resize((w,h),Image.LANCZOS)
def lieu(t,t0,cle,lo,la,nom,dr,b,yb):
    u=t-t0;o=MUR.copy();pose(o,ca('m'+cle,lambda:objet(papier(carte(lo,la)),-1.4)),540,520,u+.2)
    px,py=540,568;k=cl((u-.12)/.2)
    if k>0:
        def tag():
            f=F(SANS,80);w=int(f.getlength(nom))+230;p=feuille(w,136);d=ImageDraw.Draw(p);p.paste(Image.open(dr+'.png').convert('RGB').resize((108,72),Image.LANCZOS),(36,32));d.text((172,68),nom,font=f,fill=ENCRE,anchor='lm');return objet(papier(p),2,0)
        if u>.3:pose(o,ca('t'+cle,tag),540,300,u-.3,.2)
        e=ca('ep',epingle);y=py-e.height+8-int((1-k*k)*500)+(int(-16*math.sin(math.pi*cl((u-.32)/.13))) if u>.32 else 0)
        r=30*k;z=Image.new('RGBA',(200,90),(30,24,20,0));ImageDraw.Draw(z).ellipse((100-r*1.5,45-r*.5,100+r*1.5,45+r*.5),fill=(30,24,20,int(130*k)));poser(o,z.filter(ImageFilter.GaussianBlur(8)),px-88,py-42);poser(o,e,px-e.width/2,y)
    if u>.46:
        pose(o,ca('f'+cle,lambda:objet(papier(cap(cle,b,800)),1.3,1,1,335)),540,yb,u-.46,.2)
    return eclairer(cam(o,u,1.3,.05,.32),t)
def dubai(t):return lieu(t,12.05,'dubai',55.3,25.2,'Dubaï','ae',(60,835,1021,1345),1110)
def roumanie(t):return lieu(t,14.5,'roumanie',25,45.9,'Roumanie','ro',(60,835,1021,1395),1085)
# 5. les vrais agents, en fiches
def agents(t):
    u=t-16.7;o=MUR.copy();A=(-1.6,1.3,-1.0,1.7,-1.3);X=(515,570,520,565,530);y=60
    for j,(a,b) in enumerate(LI):
        s=ca(f'g{j}',lambda:objet(papier(cap('agents',(45,a+4,1036,b-4),800)),A[j],1,1,345));h=int((b-a)*800/991)
        if u>j*.11-.1:pose(o,s,X[j],y+h/2,u-j*.11+.1,.2)
        y+=h+14
    return eclairer(cam(o,u,1.25,.035,.36),t)
# 6. l'annonce imprimée, bouton entouré au feutre
def annonce(t):
    u=t-21.2;o=MUR.copy();pose(o,ca('an1',lambda:objet(papier(cap('dubai',(46,366,1035,1830),820)),-1.5)),530,700,u+.16)
    if u>.62:pose(o,ca('an2',lambda:objet(papier(cap('dubai',(50,3425,1031,3975),900)),1.2,1,1,395)),548,1085,u-.62)
    if u>.95:
        P=[(548+455*(1+.04*k)*math.cos(q),1092+84*(1+.10*k)*math.sin(q)) for q,k in ((-2.3+2*math.pi*1.09*i/900,i/900) for i in range(901))];feutre(o,P,(u-.95)/.42)
    return eclairer(cam(o,u,1.78,.05,.5),t)
# 7. un mois coché au feutre + étiquette 0 €
def cal():
    w,h=880,1010;p=feuille(w,h);d=ImageDraw.Draw(p);d.rectangle((0,0,w,220),fill=FE);d.text((w/2,128),'1 mois gratuit',font=F(SANS,98),fill=(255,255,255),anchor='mm')
    for x in range(60,w,80):d.ellipse((x-11,18,x+11,40),fill=(120,112,104))
    for j in range(30):
        x=40+(j%6)*134;y=258+(j//6)*142;d.rectangle((x,y,x+130,y+138),outline=(203,199,192),width=3);d.text((x+16,y+12),str(j+1),font=F(SEMI,34),fill=(112,112,120))
    return p
def etiq():
    S=2;w,h=430,230;m=Image.new('L',(w*S,h*S),0);d=ImageDraw.Draw(m);d.polygon([(70*S,0),(w*S,0),(w*S,h*S),(70*S,h*S),(0,170*S),(0,60*S)],fill=255);d.ellipse((34*S,97*S,70*S,133*S),fill=0);m=m.resize((w,h),Image.LANCZOS)
    p=feuille(w,h,FE);ImageDraw.Draw(p).text((250,113),'0 €',font=F(SANS,150),fill=(255,255,255),anchor='mm');p=papier(p,.5);p.putalpha(ImageChops.multiply(p.getchannel('A'),m));return objet(p,-9,0)
def calendrier(t):
    u=t-26.1;o=MUR.copy()
    if 'cal' not in _c:_c['cal']=objet(papier(cal()),0)
    pose(o,_c['cal'],540,700,u+.2);n=cl((u-.12)/.95)*30;x0,y0=540-440,700-505
    if u>.04:
        for j in range(int(math.ceil(n))):
            x=x0+40+(j%6)*134;y=y0+258+(j//6)*142;r=((j*37)%11-5);k=cl(n-j);feutre(o,lisse([(x+34,y+78+r*.6),(x+60,y+108),(x+108,y+42+r)],12),k,l=12)
    if u>1.18:pose(o,ca('et',etiq),790,1185,u-1.18,.18)
    return eclairer(cam(o,u,1.8,.04,.36),t)
def fin(t):
    u=t-FB;o=MUR.copy()
    def rond():
        q=emb.resize((330,330),Image.LANCZOS);return objet(q,0,0)
    pose(o,ca('emb',rond),540,690,u+.02,.26);f=F(SANS,164);x=W/2-f.getlength('FOOTPRO')/2;k=ease((u-.16)/.25);dy=int((1-k)*40)
    txt(o,(x,1080+dy),'FOOT',f,ENCRE,k);txt(o,(x+f.getlength('FOOT'),1080+dy),'PRO',f,FE,k);k=ease((u-.42)/.3);txt(o,(W/2,1210),'footpro.site',F(SERIF,112),ENCRE,k,'ms')
    return eclairer(cam(o,u,2.5,.05,.45),t)
# sous-titres : encre sur le mur, blanc sur la vidéo ; bleu pour le mot qui compte
FORT={'ses portes','annonce','Dubaï','Roumanie','plateforme','sur le site','gratuit','un mois'}
def sous(im,t):
    sc=any(a0<=t<b0 for a0,b0,_ in SC)
    for a,b,p,q in SUB:
        k=vis(t,a,b,.06)
        if k<=0:continue
        fp=q=='FOOTPRO';s=124 if fp else 168;f=F(SANS if fp else SERIF,s)
        while f.getlength(q)>900:s-=4;f=F(SERIF,s)
        dy=int((1-ease((t-a)/.2))*22);txt(im,(W/2,1452+dy),p,F(SEMI,54),ENCRE if sc else BLANC,k,'ms',0 if sc else 190)
        k2=vis(t,a+.05,b,.06);dy=int((1-ease((t-a-.05)/.24))*60)
        if fp:x=W/2-f.getlength(q)/2;txt(im,(x,1582+dy),'FOOT',f,BLANC,k2,ombre=190);txt(im,(x+f.getlength('FOOT'),1582+dy),'PRO',f,(60,150,255),k2,ombre=190)
        else:txt(im,(W/2,1592+dy),q,f,(FE if q in FORT else ENCRE) if sc else BLANC,k2,'ms',0 if sc else 255)
G=dict(portes=portes,carrousel=carrousel,dubai=dubai,roumanie=roumanie,agents=agents,annonce=annonce,calendrier=calendrier)
if __name__=='__main__':
    ap=sys.argv[1]=='ap'
    if ap:I=[round(float(x)*FPS) for x in sys.argv[2:]]
    else:k,n=int(sys.argv[1]),int(sys.argv[2]);I=range(N*k//n,N*(k+1)//n)
    nb=round(FB*FPS);lec=subprocess.Popen(['ffmpeg','-v','error','-ss',str(max(0,I[0]/30-.01)),'-i','base.mkv','-f','rawvideo','-pix_fmt','rgb48le','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    if not ap:sor=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s','720x1280','-r','30','-i','-','-c:v','ffv1','-level','3','-pix_fmt','gbrp12le',f'seg/{k}.mkv'],stdin=subprocess.PIPE)
    fr=None
    for i in range(I[0],I[-1]+1):
        if i<nb:fr=np.frombuffer(lec.stdout.read(w0*h0*6),'<u2').reshape(h0,w0,3)
        if i not in I:continue
        mp=f'mask/{i:04d}.png';z=compose(i/FPS+1e-6,fr,np.asarray(Image.open(mp)) if os.path.exists(mp) else None)
        if ap:Image.fromarray((z>>8).astype('uint8')).save(f'ap_{i:04d}.jpg',quality=92)
        else:sor.stdin.write(z.tobytes())
    lec.kill()
    if not ap:sor.stdin.close();sor.wait()
