# Animations réutilisables : à insérer dans montage.py avant « if __name__ ». Exemple complet du 27/12/2026 (« une seule plateforme »).
CLAIR=set()
def img(d,i):
    n=len(os.listdir('vid/'+d));return Image.open(f'vid/{d}/{max(1,min(n,i+1)):03d}.jpg').convert('RGB')
def photo(o,d,i,x,y,ang,u,leg='',ech=1.,b=28,vide_=None):
    v=vide_ or img(d,i);v=v.resize((int(v.width*ech),int(v.height*ech)),Image.LANCZOS) if ech!=1 else v;w,h=v.size;bas_=int(150*ech) if leg else b
    def cadre():
        p=feuille(w+2*b,h+b+bas_,(252,250,246))
        if leg:ImageDraw.Draw(p).text((p.width/2,h+b+bas_*.48),leg,font=F(SERIF,int(112*ech)),fill=FE if leg=='toi ?' else ENCRE,anchor='mm')
        return objet(papier(p,1.2),ang)
    s=ca(f'ph{d}{leg}{ech}',cadre).copy();m=90;q=Image.new('RGBA',(w+2*b+2*m,h+b+bas_+2*m),(0,0,0,0));q.paste(v,(m+b,m+b));q=q.rotate(ang,Image.BICUBIC,expand=True)
    pin=ca('pinmask',lambda:0);a=math.radians(ang);k=-((h+b+bas_)/2-34);s.alpha_composite(q);s.alpha_composite(PUN,(int(q.width/2+k*math.sin(a)-PUN.width/2),int(q.height/2+k*math.cos(a)-PUN.height/2)));pose(o,s,x,y,u)
def ovale(x,y,a,b,s=0):return [(x+a*(1+.03*k)*math.cos(q),y+b*(1+.07*k)*math.sin(q)) for q,k in ((-2.4+s+2*math.pi*1.08*i/900,i/900) for i in range(901))]
def silh():
    p=Image.new('RGB',(680*2,1020*2),(226,232,241));d=ImageDraw.Draw(p);c=(150,170,200);d.ellipse((470,480,890,960),fill=c);d.rounded_rectangle((250,1080,1110,2300),380,fill=c);return p.resize((680,1020),Image.LANCZOS)
# ===== vidéo « tout le réseau sur une plateforme » =====
FB=48.2667;FIN=50.7667;N=round(FIN*FPS)
SC=[(.7,2.3667,'dechire'),(2.3667,4.1,'potes'),(4.1,6.1,'pellicule'),(7.1,9.7,'reseau'),(9.7,15.1,'compteurs'),(16.7,20.6667,'puzzle'),(21.7,26.3,'rouleau'),(27.4,28.8667,'tactique'),(29.8,34.1667,'tactique2'),(35.0333,38.4,'affiche'),(38.4,42.8,'dossier')]
CLAIR={'dechire'}
MOTS=[(6.15,7.1,'je me suis créé','serif'),(16.0,16.7,'réunir','serif'),(20.75,21.7,'joueur','serif'),(26.35,27.4,'agent','serif'),(34.25,35.0333,'club','serif'),(43.4,44.3,'toi aussi','serif'),(44.32,45.3,'la team','serif')]
SUB=[(.02,.68,'','les gars'),(.72,1.36,"j'ai pu jouer",'dans des'),(1.38,2.32,'clubs','fantastiques'),(2.38,3.3,"j'ai pu jouer",'avec plein'),(3.32,4.08,'plein de','joueurs'),(4.12,4.78,"j'ai pu",'faire'),(4.8,5.58,'plein de','stades'),(5.6,6.12,'dans','ma vie'),
(6.17,7.07,'et je me suis','créé'),(7.09,8.15,'le plus gros','réseau'),(8.17,9.0,"qu'un footballeur",'puisse'),(9.02,9.68,'se','créer'),
(9.74,10.56,'une','centaine'),(10.58,11.4,'de numéros',"d'agents"),(11.44,12.08,'une','centaine'),(12.1,13.2,'de directeurs','sportifs'),(13.24,14.1,'et une','centaine'),(14.12,15.08,'de numéros de','coachs'),
(15.17,15.74,'donc',"aujourd'hui"),(15.76,16.34,"j'ai",'décidé'),(16.36,16.7,'de','réunir'),(16.72,17.85,'des directeurs','sportifs'),(17.88,18.48,'des','coachs'),(18.5,19.1,'des','agents'),(19.12,19.6,'des','joueurs'),(19.62,20.64,'sur la même','plateforme'),
(20.76,21.65,'en tant que','joueur'),(21.69,22.75,'une page','opportunités'),(22.79,23.75,'te sera','dédiée'),(23.77,24.48,'pour que tu','trouves'),(24.5,25.68,"n'importe quelle",'opportunité'),(25.7,26.2,'dans','le monde'),
(26.3,26.98,"en tant qu'",'agent'),(27.0,27.96,'tu peux faire','la recherche'),(27.98,28.86,'de','joueur'),(28.9,29.13,'',"c'est-à-dire"),(29.15,29.84,'si tu','cherches'),(29.86,30.58,'un latéral','gauche'),(30.6,31.38,'tu peux','simplement'),(31.4,31.92,'faire une','demande'),(31.94,32.66,'de latéral','gauche'),(32.7,33.43,'il y a un latéral','gauche'),(33.45,34.16,'qui va','apparaître'),
(34.28,35.0,'en tant que','club'),(35.04,35.4,'tu peux','poser'),(35.42,36.06,'tes','annonces'),(36.08,37.08,'pour que les joueurs','puissent'),(37.1,37.48,'','postuler'),(37.5,38.36,'postuler','directement'),
(38.45,39.25,'et tu auras','un accès complet'),(39.27,40.3,'à la fiche du','joueur'),(40.36,41.1,'sa','vidéo'),(41.14,41.68,'ses','stats'),(41.72,42.24,'son','parcours'),(42.26,42.95,'en temps','réel'),
(43.18,43.9,'donc si','toi aussi'),(43.92,44.62,'tu veux rejoindre','la team'),(44.64,45.32,'','FOOTPRO'),(45.38,45.82,'','envoie-moi'),(45.84,46.6,'un DM','FOOTPRO'),(46.72,47.58,"et n'oublie",'surtout pas'),(47.6,FB,'de',"t'abonner")]
FORT={'fantastiques','joueurs','stades','réseau',"d'agents",'sportifs','coachs','agents','plateforme','opportunités','le monde','gauche','apparaître','annonces','directement','vidéo','stats','parcours','réel'}
YM=915
def derriere(im,t):
    for a,b,m,st in MOTS:
        k=vis(t,a,b,.07)
        if k<=0:continue
        s=430
        while F(SERIF,s).getlength(m)>950:s-=4
        txt(im,(W/2,(YM if s>300 else YM-45)+int((1-ease((t-a)/.35))*110)),m,F(SERIF,s),FE,k,'ms')
def visage(t):
    d=None
    if any(a<=t<b for a,b,*_ in MOTS):d=vide();derriere(d,t)
    o=vide();Y=560
    if 45.36<=t<46.85:
        k=back((t-45.38)/.28);c=rr(800,300,44,(255,255,255,255));d2=ImageDraw.Draw(c);c.alpha_composite(emb.resize((84,84),Image.LANCZOS),(36,30));d2.text((142,72),'FOOTPRO',font=F(SEMI,42),fill=NUIT,anchor='lm');d2.line((0,140,800,140),fill=(226,232,242),width=3)
        q='FOOTPRO'[:int(cl((t-45.85)/.42)*7+.01)]
        if t<46.4:
            c.alpha_composite(rr(728,96,48,(238,242,249,255)),(36,172));d2.text((76,220),q or 'Message…',font=F(SEMI,42),fill=NUIT if q else (140,152,175),anchor='lm')
            if q:x=80+F(SEMI,42).getlength(q);d2.line((x,198,x,242),fill=FE,width=4)
        else:
            u=back((t-46.4)/.2);b=rr(290,96,48,FE+(255,));ImageDraw.Draw(b).text((145,48),'FOOTPRO',font=F(SEMI,44),fill=BLANC,anchor='mm');b=b.resize((max(1,int(290*u)),max(1,int(96*u))),Image.LANCZOS);c.alpha_composite(b,(max(0,764-b.width),220-b.height//2))
        sauter(o,c,W/2,Y,k)
    if 46.95<=t<FB:bouton(o,t,46.97,47.72,"S'abonner",'Abonné(e)',480,Y)
    return d,o
def sprite(o,s,x,y,a=0,k=1,al=1):
    if a:s=s.rotate(a,Image.BILINEAR,expand=True)
    if k!=1:s=s.resize((max(1,int(s.width*k)),max(1,int(s.height*k))),Image.BILINEAR)
    if al<1:s=s.copy();s.putalpha(s.getchannel('A').point(lambda v:int(v*al)))
    poser(o,s,x-s.width/2,y-s.height/2)
# 1. le mur se déchire et découvre le stade
def _dech():
    y=np.arange(H);r=np.random.default_rng(3);n=lambda s:np.interp(y,np.arange(0,H+s,s),r.standard_normal(len(np.arange(0,H+s,s))))
    e=540+n(260)*42+n(70)*20+n(18)*7+n(5)*2.5;b=18+np.abs(n(60)*9+n(14)*7+n(4)*3);x=np.arange(W)[None,:];M=np.asarray(eclairer(MUR.copy(),1).convert('RGB'),np.float32)
    out=[]
    for c in (0,1):
        d=(e[:,None]-x) if c==0 else (x-e[:,None]);al=np.clip(d+b[:,None],0,1);bl=np.clip(1-d,0,1)[...,None];a=M*(1-bl)+np.array((250,248,243))*bl*(.93+.07*np.clip((d+b[:,None])/20,0,1))[...,None]
        q=np.zeros((H,W+160,4),np.uint8);q[:,80:80+W,:3]=a.clip(0,255);q[:,80:80+W,3]=al*255;q=Image.fromarray(q,'RGBA');s=np.zeros_like(np.asarray(q));s[...,3]=(np.asarray(q.getchannel('A').filter(ImageFilter.GaussianBlur(24)),np.float32)*.6).astype('uint8');s=Image.fromarray(s,'RGBA');s.alpha_composite(q);out.append(s)
    return out
def dechire(t):
    u=t-.7;i=int(u*30);o=img('nap',i).convert('RGBA').resize((W,H)) ;o=cam(o,u,1.7,.06);o.alpha_composite(BAS_L)
    L,R=ca('de',_dech);p=smooth((u-.06)/.55);d=int(660*p)+ (6 if u>.03 else 0)
    if d<W:
        for s,g in ((L,-1),(R,1)):
            q=s.rotate(g*2.5*p,Image.BILINEAR,center=(s.width/2,H)) if p>0 else s;poser(o,q,-80+g*d,0)
    return o
BAS_L=bas(.62,.2,120)
# 2. photos distribuées comme des cartes
def potes(t):
    u=t-2.3667;o=MUR.copy();i=int(u*30)
    for (d,x,y,a),q in zip((('j1',300,420,-7),('j3',790,440,6),('j4',290,1000,5),('j2',775,985,-5)),(-.04,.3,.62,.95)):
        v=u-q
        if v<=0:continue
        k=ease(v/.3);s=ca('pc'+d,lambda:objet(papier(feuille(480+48,640+48,(252,250,246)),1.4),0,0)).copy();s.paste(img(d,int(v*30)),(90+24,90+24));sprite(o,s,540+(x-540)*k,2300+(y-2300)*k,a+(1-k)*70,.98)
    return eclairer(cam(o,u,1.73,.05,.36),t)
# 3. deux pellicules qui défilent
def _film():
    n=5;h=n*700;p=Image.new('RGB',(600,h),(22,24,30));d=ImageDraw.Draw(p)
    for y in range(20,h,58):
        for x in (14,554):d.rounded_rectangle((x,y,x+32,y+34),7,fill=(214,208,200))
    for j in range(n):d.rectangle((58,j*700+28,542,j*700+672),fill=(0,0,0))
    return p
def pellicule(t):
    u=t-4.1;f=ca('fi',_film);L=Image.new('RGBA',(1500,2300),(0,0,0,0));i=int(u*30);dep=ease(u/2.6)*1500+u*160
    for x,vs,sg in ((130,('t1','t3','t5','t2','t4'),1),(770,('t4','t2','t6','t3','t1'),-1)):
        q=f.copy()
        for j,v in enumerate(vs):q.paste(img(v,i),(60,j*700+30))
        y0=(-150-dep) if sg>0 else (-2450+dep);y0=y0%3500-3500
        for y in (y0,y0+3500):
            if y<2300 and y>-3500:
                s=Image.new('RGBA',(640,2300),(0,0,0,0));L.paste(q,(x,int(y)))
    z=Image.new('RGBA',L.size,(30,24,20,0));z.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*.5)));z=ImageChops.offset(z,16,22);z.alpha_composite(L);z=z.rotate(-6,Image.BILINEAR)
    g=np.ones((2300,1),np.float32);yy=np.arange(2300)-190;g[:,0]=np.clip((1395-yy)/60,0,1);z.putalpha(ImageChops.multiply(z.getchannel('A'),Image.fromarray((g*255).astype('uint8')).resize(z.size)))
    o=MUR.copy();poser(o,z,-210,-190);return eclairer(o,t)
# 4. le fil bleu qui relie le réseau
NOE=[('j1',190,270,-5),('t1',540,195,2),('j3',890,285,5),('j4',165,745,4),('t3',915,760,-4),('j2',215,1200,-4),('t4',560,1235,2),('t5',885,1215,4)]
def fil(o,a,b,k):
    if k<=0:return
    P=[(a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s+26*math.sin(math.pi*s)) for s in np.linspace(0,k,40)];z=Image.new('RGBA',(W,1500),(30,24,20,0));d=ImageDraw.Draw(z);d.line([(x+6,y+10) for x,y in P],fill=(30,24,20,110),width=9);z=z.resize((W//3,500)).resize((W,1500),Image.BILINEAR);S=Image.new('RGBA',(W*2,3000),FE+(0,));ImageDraw.Draw(S).line([(x*2,y*2) for x,y in P],fill=FE+(255,),width=15,joint='curve');z.alpha_composite(S.resize((W,1500),Image.LANCZOS));o.alpha_composite(z)
def petite(n,im,w,a):
    def f():
        v=im().resize((w,int(w*4/3)),Image.LANCZOS);p=feuille(w+28,v.height+28,(252,250,246));p.paste(v,(14,14));return objet(papier(p,1.2),a,0)
    return ca(n,f)
def reseau(t):
    u=t-7.1;o=MUR.copy();c=(540,560)
    for j,(d,x,y,a) in enumerate(NOE):
        q=.12+j*.2
        if u>q:pose(o,petite('n'+d,lambda:img(d,14),205,a),x,y,u-q,.18)
    pose(o,petite('moi',lambda:Image.open('moi.png').convert('RGB'),330,-1),540,720,u+.12)
    for j,(d,x,y,a) in enumerate(NOE):fil(o,c,(x,y-110),ease((u-.24-j*.2)/.26))
    for j,(d,x,y,a) in enumerate(NOE):
        if u>.24+j*.2:poser(o,PUN,x-PUN.width/2,y-110-PUN.height/2)
    poser(o,PUN,c[0]-PUN.width/2,c[1]-PUN.height/2);return eclairer(cam(o,u,2.6,.06,.38),t)
# 5. trois compteurs
CO=[(9.7,300,"d'agents",-1.2),(11.4,715,'de directeurs sportifs',1.1),(13.2,1130,'de coachs',-.8)]
def compteurs(t):
    u=t-9.7;o=MUR.copy()
    for j,(t0,y,l,a) in enumerate(CO):
        v=t-t0
        if v<=-.05:continue
        def f():
            p=feuille(960,350);d=ImageDraw.Draw(p);d.rectangle((0,0,22,350),fill=FE);d.text((500,120),'numéros',font=F(SEMI,56),fill=ENCRE,anchor='lm')
            s=104
            while F(SERIF,s).getlength(l)>425:s-=2
            d.text((500,215),l,font=F(SERIF,s),fill=FE,anchor='lm');return objet(papier(p),a,1,1,430)
        s=ca(f'co{j}',f);pose(o,s,540,y,v+.05,.2)
        if v>.1:
            m=cl((v-.1)/.85);val=100*(1-(1-m)**2.2);z=Image.new('RGBA',(960,350),(0,0,0,0));fo=F(SANS,190)
            for c,(x,dv) in enumerate(((125,100),(250,10),(375,1))):
                q=val/dv;n=int(q);fr=q-n if dv==1 else max(0,(val%dv)-(dv-1)) if dv>1 else 0
                b=Image.new('RGBA',(118,230),(17,24,44,255));e=ImageDraw.Draw(b);e.text((59,115-fr*230),str(n%10),font=fo,fill=(255,255,255),anchor='mm');e.text((59,345-fr*230),str((n+1)%10),font=fo,fill=(255,255,255),anchor='mm');e.line((0,115,118,115),fill=(0,0,0,255),width=3);b.putalpha(ca('rb',lambda:rr(118,230,14,(255,255,255,255))).getchannel('A'));z.alpha_composite(b,(x-59,60))
            z=z.rotate(a,Image.BICUBIC,expand=True);poser(o,z,540-z.width/2,y-z.height/2)
    return eclairer(cam(o,u,5.4,.05,.4),t)
# 6. le puzzle
PZ=[('Directeurs|sportifs',0,0,FE,(255,255,255),16.75),('Coachs',1,0,PAP,ENCRE,17.9),('Agents',0,1,PAP,ENCRE,18.5),('Joueurs',1,1,FE,(255,255,255),19.12)]
def piece(j):
    n,cx,cy,co,ct,_=PZ[j];C=440;m=100;S=2;q=Image.new('L',((C+2*m)*S,(C+2*m)*S),0);d=ImageDraw.Draw(q);R=lambda *v:tuple(int(x*S) for x in v);d.rectangle(R(m,m,m+C,m+C),fill=255);r=58;k=26
    def bou(x,y,f):d.ellipse(R(x-r,y-r,x+r,y+r),fill=f)
    M=m+C/2
    if (cx,cy)==(0,0):bou(m+C+k,M,255);bou(M,m+C-k,0)
    if (cx,cy)==(1,0):bou(m+k,M,0);bou(M,m+C+k,255)
    if (cx,cy)==(0,1):bou(M,m-k,255);bou(m+C-k,M,0)
    if (cx,cy)==(1,1):bou(m-k,M,255);bou(M,m+k,0)
    if (cx,cy)==(1,0):bou(m+k,M,0)
    q=q.resize((C+2*m,C+2*m),Image.LANCZOS);p=feuille(C+2*m,C+2*m,co);e=ImageDraw.Draw(p);L=n.split('|')
    ty=M-(78 if cy==0 else -78)
    for i,s in enumerate(L):
        f=F(SANS,66 if len(L)>1 else 82);e.text((M+(-12 if cx==0 else 12),ty+(i-(len(L)-1)/2)*78),s,font=f,fill=ct,anchor='mm')
    p=papier(p,.1);p.putalpha(q);return objet(p,0,0)
def puzzle(t):
    u=t-16.7;o=MUR.copy();g=smooth((t-19.72)/.34);sec=math.sin(math.pi*cl((t-20.06)/.14))*.02
    for j,(n,cx,cy,_,_,t0) in enumerate(PZ):
        v=t-t0
        if v<=0:continue
        sx,sy=2*cx-1,2*cy-1;e=1-g;x=540+sx*(220+48*e);y=690+sy*(220+62*e);a=(1-g)*(-5,6,5,-7)[j];k=cl(v/.24);s=ca(f'pz{j}',lambda:piece(j));sprite(o,s,x,y,a,1+.3*(1-k)**3-sec,cl(v/.09))
    if t>20.1:
        s=ca('ez',lambda:objet(emb.resize((250,250),Image.LANCZOS),0,0));pose(o,s,540,690,t-20.1,.2)
    return eclairer(cam(o,u,3.96,.05,.36),t)
# 7. la page Opportunités qui se déroule
def rouleau(t):
    u=t-21.7;o=MUR.copy()
    P=ca('ro',lambda:papier(cap('opp2',(0,215,1081,5700),880),1.6));w=P.width
    lon=int(1200*ease((u+.12)/.75));sc=int(2420*smooth((u-.85)/1.5)+520*smooth((u-2.5)/1.9));bas_y=60+lon;hau=max(0,60-sc);deb=max(0,sc-60) if sc>60 else 0
    vis_h=bas_y-hau;q=P.crop((0,deb,w,min(P.height,deb+vis_h)));z=Image.new('RGBA',(w+180,q.height+180),(0,0,0,0));z.paste(q,(90,90));s=Image.new('RGBA',z.size,(38,31,26,0));s.putalpha(ImageChops.offset(z.getchannel('A'),14,16).filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.45)));s.alpha_composite(z);poser(o,s,540-w/2-90,hau-90)
    def cyl():
        h=92;g=np.sin(np.linspace(.12,math.pi-.05,h))**.75;a=np.zeros((h,w+36,4),np.float32);a[...,:3]=np.array((246,242,234))*(.55+.47*g[:,None,None]);a[...,3]=255;c=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA');z=Image.new('RGBA',(w+36+120,h+120),(38,31,26,0));m=Image.new('L',z.size,0);m.paste(170,(66,78,w+36+66,h+78));z.putalpha(m.filter(ImageFilter.GaussianBlur(16)));z.alpha_composite(c,(60,60));return z
    c=ca('cy',cyl);poser(o,c,540-c.width/2,bas_y-106)
    # coches au feutre à côté des annonces
    for j,(yy,t1) in enumerate(((3360,24.55),(3950,24.85),(4540,25.15),(5120,25.45))):
        y=(yy-215)*880/1081-deb+hau
        if t>t1 and 60<y<bas_y-120:feutre(o,lisse([(850,y+40),(885,y+85),(955,y-20)],20),(t-t1)/.18,FE,16)
    return eclairer(cam(o,u,4.6,.03,.4),t)
# 8. tableau tactique
PO=[(.5,.93),(.13,.74),(.37,.80),(.63,.80),(.87,.74),(.5,.60),(.27,.47),(.73,.47),(.16,.24),(.5,.15),(.84,.24)]
def _terrain():
    w,h=860,1180;p=feuille(w,h);d=ImageDraw.Draw(p);c=(150,160,182);l=6;m=34
    d.rectangle((m,m,w-m,h-m),outline=c,width=l);d.line((m,h/2,w-m,h/2),fill=c,width=l);d.ellipse((w/2-105,h/2-105,w/2+105,h/2+105),outline=c,width=l)
    for s in (0,1):
        for a,b in ((230,165),(110,70)):
            y0,y1=(m,m+b) if s==0 else (h-m-b,h-m);d.rectangle((w/2-a,y0,w/2+a,y1),outline=c,width=l)
    return objet(papier(p),-.8)
def terrain(o,u,lb):
    pose(o,ca('te',_terrain),540,690,u+.2)
    for j,(a,b) in enumerate(PO):
        if j==1 and lb:continue
        x,y=540-430+34+a*792,690-590+34+b*1112;v=u-.05-j*.045
        if v>0:
            s=ca('pi',lambda:(lambda q:(ImageDraw.Draw(q).ellipse((4,4,204,204),fill=ENCRE+(255,)),q.resize((70,70),Image.LANCZOS))[1])(Image.new('RGBA',(208,208),ENCRE+(0,))));sprite(o,s,x,y,0,max(.05,back(v/.2)))
LB=(540-430+34+.13*792,690-590+34+.74*1112)
def fiche_rech(txt_,cur):
    p=feuille(800,190);d=ImageDraw.Draw(p);d.text((44,52),'Je recherche',font=F(SEMI,38),fill=(112,118,134),anchor='lm');d.rounded_rectangle((36,84,764,166),22,outline=FE,width=5);d.ellipse((62,106,96,140),outline=FE,width=6);d.line((92,136,106,150),fill=FE,width=7);d.text((128,126),txt_,font=F(SANS,52),fill=ENCRE,anchor='lm')
    if cur:x=134+F(SANS,52).getlength(txt_);d.line((x,102,x,150),fill=FE,width=5)
    return p
def tactique(t):
    u=t-27.4;o=MUR.copy();terrain(o,u,0)
    if u>.5:pose(o,ca('fr0',lambda:objet(papier(fiche_rech('un joueur',0)),1.3,1,1,340)),540,330,u-.5)
    return eclairer(cam(o,u,1.47,.05,.4),t)
def tactique2(t):
    u=t-29.8;o=MUR.copy();terrain(o,1+u,1);x,y=LB
    f=F(SANS,74);p=.5+.5*math.sin(u*7)
    if t<33.3:txt(o,(x,y+26),'?',f,FE,1,'ms')
    feutre(o,ovale(x,y,74,74),(t-29.95)/.4,FE,12)
    if t>30.62:
        n=int(cl((t-31.45)/.85)*14+.01);q='Latéral gauche'[:n];s=ca(f'fr_{n}',lambda:(lambda r:r)(objet(papier(fiche_rech(q,n<14)),1.3,1,1,340)));pose(o,s,540,330,t-30.62)
    if t>32.75:
        P=[(300+ (x-300)*s-70*math.sin(math.pi*s),440+(y-95-440)*s) for s in np.linspace(0,1,500)];feutre(o,P,(t-32.75)/.4,FE,11)
        if t>33.12:feutre(o,lisse([(x-34,y-140),(x-2,y-92),(x+42,y-132)],30),(t-33.12)/.12,FE,11)
    if t>33.3:
        def carte_():
            p=feuille(400,520,(252,250,246));v=silh().resize((352,528),Image.LANCZOS).crop((0,60,352,420));p.paste(v,(24,24));d=ImageDraw.Draw(p);d.text((200,428),'Latéral',font=F(SERIF,64),fill=ENCRE,anchor='mm');d.text((200,482),'gauche',font=F(SERIF,64),fill=FE,anchor='mm');return objet(papier(p,1.4),-3)
        k=back((t-33.3)/.28);sprite(o,ca('lg',carte_),x+(420-x)*ease((t-33.3)/.3),y+(790-y)*ease((t-33.3)/.3),0,max(.08,k))
        if t>33.62:pose(o,ca('ok',lambda:(lambda q:(ImageDraw.Draw(q).ellipse((4,4,296,296),fill=FE+(255,)),ImageDraw.Draw(q).line((82,155,130,205,222,100),fill=(255,255,255,255),width=34,joint='curve'),objet(q.resize((130,130),Image.LANCZOS),0,0))[2])(Image.new('RGBA',(300,300),FE+(0,)))),600,560,t-33.62,.18)
    return eclairer(cam(o,u,4.4,.06,.42),t)
# 9. l'annonce du club, tapée puis publiée ; les candidatures arrivent
def affiche(t):
    u=t-35.0333;o=MUR.copy();T=[('On recherche',F(SEMI,56),ENCRE,330),('un attaquant',F(SANS,112),ENCRE,440),('Postulez ici',F(SERIF,92),FE,580)];n=int(cl((u-.1)/.85)*36)
    def f(n):
        p=feuille(840,900);d=ImageDraw.Draw(p);d.rectangle((0,0,840,200),fill=FE);d.text((420,108),'ANNONCE',font=F(SANS,112),fill=(255,255,255),anchor='mm');r=n
        for s,fo,c,y in T:d.text((420-fo.getlength(s)/2,y),s[:max(0,r)],font=fo,fill=c,anchor='lm');r-=len(s)
        return objet(papier(p),-1.4)
    pose(o,ca(f'af{n}',lambda:f(n)),540,560,u+.16)
    def tam():
        q=Image.new('RGBA',(620,190),FE+(0,));d=ImageDraw.Draw(q);d.rounded_rectangle((8,8,611,181),28,outline=FE+(235,),width=13);d.text((310,98),'PUBLIÉE',font=F(SANS,118),fill=FE+(235,),anchor='mm');return q.rotate(11,Image.BICUBIC,expand=True)
    if t>35.98:k=cl((t-35.98)/.13);sprite(o,ca('tp',tam),690,860,0,1.8-.8*k,k)
    for j in range(7):
        t0=36.45+j*.2
        if t<t0:continue
        def s_():
            p=feuille(330,220,(252,250,246));d=ImageDraw.Draw(p);d.ellipse((62,34,122,94),fill=(150,170,200));d.rounded_rectangle((36,104,148,186),34,fill=(150,170,200));d.rectangle((0,196,330,220),fill=FE);d.text((176,72),'Joueur',font=F(SANS,40),fill=ENCRE,anchor='lm');d.text((176,124),'postule',font=F(SERIF,50),fill=FE,anchor='lm');return objet(papier(p,1.3),0,0)
        k=ease((t-t0)/.28);sg=-1 if j%2==0 else 1;x=(200,880,370,720,540,250,840)[j];y=(1060,1075,1170,1180,1090,1230,1235)[j];sprite(o,ca('cd',s_),540+sg*900+(x-540-sg*900)*k,1500+(y-1500)*k,(-6,5,4,-4,2,3,-3)[j]+sg*40*(1-k))
    return eclairer(cam(o,u,3.37,.04,.4),t)
# 10. le dossier du joueur
KR=(212,178,132)
def dossier(t):
    u=t-38.4;o=MUR.copy()
    def dos():
        p=feuille(960,1250,KR);d=ImageDraw.Draw(p);return objet(papier(p,1.5),0,0)
    def fic():
        p=feuille(880,1170);d=ImageDraw.Draw(p);d.text((44,72),'Fiche joueur',font=F(SANS,74),fill=ENCRE,anchor='lm');d.line((44,132,836,132),fill=(205,202,196),width=4);p.paste(silh().crop((0,60,680,1000)).resize((210,290),Image.LANCZOS),(44,162))
        for i,(a,b) in enumerate((('Nom','Toi'),('Poste','Ton poste'),('Club','Ton club'))):d.text((292,196+i*96),a,font=F(SEMI,34),fill=(120,126,140),anchor='lm');d.text((430,194+i*96),b,font=F(SANS,50),fill=ENCRE,anchor='lm')
        d.text((44,510),'Vidéo',font=F(SEMI,38),fill=(120,126,140),anchor='lm');d.text((560,510),'Stats',font=F(SEMI,38),fill=(120,126,140),anchor='lm');d.text((44,952),'Parcours',font=F(SEMI,38),fill=(120,126,140),anchor='lm');return objet(papier(p,1.2),0,0)
    def couv():
        p=feuille(960,1250,KR);d=ImageDraw.Draw(p);d.rounded_rectangle((190,420,770,690),16,fill=PAP);d.text((480,510),'DOSSIER',font=F(SANS,92),fill=ENCRE,anchor='mm');d.text((480,618),'joueur',font=F(SERIF,110),fill=FE,anchor='mm');p.paste(emb.resize((130,130),Image.LANCZOS),(415,900),emb.resize((130,130),Image.LANCZOS));return objet(papier(p,1.5),0,0)
    cx,cy=540,690;pose(o,ca('d0',dos),cx,cy,u+.2);poser(o,(s:=ca('d1',fic)),cx-s.width/2,cy-s.height/2);x0,y0=cx-440,cy-585;i=int((t-40.3)*30)
    if t>40.34:
        def cv():return objet(papier(feuille(484,364,(252,250,246)),1.2),-2,0)
        s=ca('cv',cv).copy();v=img('vd',i).resize((460,340));q=Image.new('RGBA',(484+180,364+180),(0,0,0,0));q.paste(v,(102,102))
        if t<40.75:e=ImageDraw.Draw(q);e.ellipse((272,212,392,332),fill=(255,255,255,235));e.polygon([(315,242),(315,302),(362,272)],fill=FE)
        s.alpha_composite(q.rotate(-2,Image.BICUBIC,expand=True));pose(o,s,x0+272,y0+730,t-40.34,.2)
    for j,(h,l) in enumerate(((210,'M'),(150,'B'),(260,'P'))):
        t1=41.14+j*.13;bx=x0+590+j*92
        if t>t1:k=ease((t-t1)/.3);z=ImageDraw.Draw(o);z.rectangle((bx,y0+880-h*k,bx+62,y0+880),fill=FE if j==2 else (150,170,200));
    if t>41.12:feutre(o,lisse([(x0+570,y0+886),(x0+850,y0+884)],60),(t-41.12)/.2,ENCRE,7)
    if t>41.74:
        X=[x0+80,x0+300,x0+520,x0+760];Y=[y0+1090,y0+1060,y0+1078,y0+1030];feutre(o,lisse(list(zip(X,Y)),130),(t-41.74)/.5,FE,11)
        for j in range(4):
            v=t-41.74-j*.16
            if v>0:r=(17 if j<3 else 24)*back(v/.18);z=ImageDraw.Draw(o);z.ellipse((X[j]-r,Y[j]-r,X[j]+r,Y[j]+r),fill=(255,255,255) if j<3 else FE,outline=FE,width=7)
        if t>42.26:
            for q in (0,.5):v=((t-42.26)*1.7+q)%1;r=24+60*v;z=Image.new('RGBA',(200,200),FE+(0,));ImageDraw.Draw(z).ellipse((100-r,100-r,100+r,100+r),outline=FE+(int(220*(1-v)),),width=6);poser(o,z,X[3]-100,Y[3]-100)
    p=smooth((u-.28)/.42)
    if p<.5:
        s=ca('d2',couv);w=max(2,int(s.width*math.cos(math.pi*p)));q=s.resize((w,s.height),Image.BILINEAR);poser(o,q,cx-480-90*math.cos(math.pi*p),cy-s.height/2)
    elif p<1:
        k=-math.cos(math.pi*p);w=max(2,int(960*k));q=ca('d0',dos).crop((90,90,1050,1340)).resize((w,1250));poser(o,q,cx-480-w,cy-625)
    else:poser(o,ca('d0',dos).crop((90,90,1050,1340)),cx-480-960,cy-625)
    return eclairer(cam(o,u,4.4,.04,.42),t)
G={k:globals()[k] for _,_,k in SC}
