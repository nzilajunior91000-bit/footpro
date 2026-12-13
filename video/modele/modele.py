"""Modèle de montage FOOTPRO (style « texte derrière la personne »).

Qualité d'origine gardée (vidéo HDR iPhone HLG conservée, aucun zoom), grand mot-clé en italique derrière la
personne, petite phrase au-dessus, cartes du site qui flottent à côté, pastilles blanches devant.
Usage : python3 modele.py config.json            -> rendu complet (image seule, puis son.py pour le son)
        python3 modele.py config.json 3.5 10.2   -> aperçus JPG de quelques instants
"""
import json, math, os, subprocess, sys
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
CONF = json.load(open(sys.argv[1]))
SRC = CONF['video']
W, H, FPS = 1080, 1920, 30
FIN = CONF['fin']
NF = int(FIN * FPS)
BLEU = (11, 92, 255); BLANC = (255, 255, 255); MARINE = (11, 20, 38); VERT = (21, 128, 61)
P = os.path.join(ICI, 'polices') + '/'
@lru_cache(None)
def fnt(nom, taille, var=None):
    f = ImageFont.truetype(nom if nom.startswith('/') else P + nom, taille)
    if var: f.set_variation_by_axes([var])
    return f
INTER = '/usr/share/fonts/opentype/inter/'
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, d): return clamp((t - t0) / d)
def out_cubic(x): return 1 - (1 - x) ** 3
def in_cubic(x): return x ** 3
def out_back(x, s=1.7): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def emoji(ch, taille):
    im = Image.new('RGBA', (140, 130), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), ch, font=EMOJI, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((int(im.width * taille / im.height), taille), Image.LANCZOS)

def texte(s, police, couleur=BLANC):
    b = police.getbbox(s)
    im = Image.new('RGBA', (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-b[0] + 4, -b[1] + 4), s, font=police, fill=couleur)
    return im

def ombre(im, rayon=16, decal=8, force=110, couleur=(0, 0, 0)):
    a = im.split()[3].point(lambda v: v * force // 255)
    o = Image.new('RGBA', (im.width + rayon * 4, im.height + rayon * 4), (0, 0, 0, 0))
    c = Image.new('RGBA', im.size, couleur + (255,)); c.putalpha(a)
    o.paste(c, (rayon * 2, rayon * 2 + decal), c); o = o.filter(ImageFilter.GaussianBlur(rayon))
    o.alpha_composite(im, (rayon * 2, rayon * 2)); return o

def degrade(im, haut, bas):
    """Remplit le texte (alpha de im) avec un dégradé vertical."""
    g = np.zeros((im.height, im.width, 4), np.uint8)
    k = np.linspace(0, 1, im.height)[:, None]
    for i in range(3): g[..., i] = (haut[i] * (1 - k) + bas[i] * k).astype(np.uint8)
    g[..., 3] = np.array(im.split()[3])
    return Image.fromarray(g, 'RGBA')

# ---------- Textes « héros » (derrière la personne) ----------
@lru_cache(None)
def heros_img(s, taille):
    if any(ch.isdigit() for ch in s) and '%' in s:
        im = texte(s, fnt('BebasNeue-Regular.ttf', int(taille * 1.9)))
    else:
        im = texte(s, fnt('PlayfairDisplay-Italic[wght].ttf', taille, 600))
    # largeur max
    if im.width > W - 60:
        im = im.resize((W - 60, int(im.height * (W - 60) / im.width)), Image.LANCZOS)
    im = degrade(im, (110, 165, 255), (8, 72, 230))
    return ombre(im, 26, 8, 170, (4, 12, 40))

@lru_cache(None)
def chapeau_img(s):
    im = texte(s, fnt(INTER + 'Inter-Bold.otf', 52))
    im = ombre(im, 8, 2, 235, (0, 0, 0))
    return ombre(im, 22, 4, 140, (0, 0, 0))

# ---------- Pastilles (devant) : style barre de recherche blanche ----------
def pastille(s, icone=None, bouton=None, couleur_bouton=BLEU, taille=40, fond=(255, 255, 255, 240), couleur=(15, 23, 42)):
    t = texte(s, fnt(INTER + 'Inter-SemiBold.otf', taille), couleur)
    iw = icone.width + 18 if icone else 0
    b = None
    if bouton:
        bt = texte(bouton, fnt(INTER + 'Inter-Bold.otf', int(taille * 0.85)), BLANC)
        b = Image.new('RGBA', (bt.width + 44, bt.height + 22), (0, 0, 0, 0))
        ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=b.height // 2, fill=couleur_bouton)
        b.alpha_composite(bt, (22, 11))
    h = max(t.height, b.height if b else 0) + 34
    w = 34 + iw + t.width + (b.width + 22 if b else 0) + 14
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fond)
    x = 30
    if icone: im.alpha_composite(icone, (x, (h - icone.height) // 2)); x += iw
    im.alpha_composite(t, (x, (h - t.height) // 2)); x += t.width + 22
    if b: im.alpha_composite(b, (x, (h - b.height) // 2))
    return ombre(im, 18, 10, 120)

ICONE = Image.open(os.path.join(ICI, 'icone.png')).convert('RGBA')
_m = Image.new('L', ICONE.size, 0); ImageDraw.Draw(_m).rounded_rectangle((0, 0, 1023, 1023), radius=230, fill=255); ICONE.putalpha(_m)
ICONE_P = ICONE.resize((60, 60), Image.LANCZOS)

def etiquette(s):  # petite étiquette sombre (comme « BEFORE / AFTER »)
    t = texte(s, fnt(INTER + 'Inter-Bold.otf', 26))
    im = Image.new('RGBA', (t.width + 28, t.height + 14), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=10, fill=(12, 16, 26, 235))
    im.alpha_composite(t, (14, 7)); return im

# ---------- Cartes (captures du site) ----------
@lru_cache(None)
def carte(nom, larg=400, haut=760, defil=0):
    src = Image.open(os.path.join(ICI, 'captures', f'{nom}.png')).convert('RGBA')
    k = larg / src.width
    src = src.resize((larg, int(src.height * k)), Image.LANCZOS)
    return src, haut
def carte_img(nom, etiq, s=0.0, larg=400, haut=760, defil_max=0):
    src, _ = carte(nom, larg, haut)
    y = int(min(defil_max, src.height - haut) * s)
    im = src.crop((0, y, larg, y + haut))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, larg - 1, haut - 1), radius=34, fill=255)
    cad = Image.new('RGBA', (larg + 12, haut + 12), (0, 0, 0, 0))
    ImageDraw.Draw(cad).rounded_rectangle((0, 0, larg + 11, haut + 11), radius=40, fill=(255, 255, 255, 255))
    im.putalpha(m); cad.alpha_composite(im, (6, 6))
    cad.alpha_composite(etiquette(etiq), (22, 22))
    return ombre(cad, 24, 14, 140)

def poser(calque, im, cx, cy, echelle=1.0, alpha=1.0, angle=0.0, flou=0.0):
    if im is None or alpha <= 0.01 or echelle <= 0.01: return
    if echelle != 1.0: im = im.resize((max(1, int(im.width * echelle)), max(1, int(im.height * echelle))), Image.BILINEAR)
    if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if flou > 0.5:
        pad = int(flou * 2); g = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0)); g.alpha_composite(im, (pad, pad))
        im = g.filter(ImageFilter.GaussianBlur(flou))
    if alpha < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: calque.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))

# ---------- Déroulé (tout vient de config.json, calé sur les mots prononcés) ----------
SEG = [tuple(x) for x in CONF['phrases']]
DEVANT = set(CONF.get('heros_devant', []))
Y_CHAP, Y_HEROS = CONF.get('y_phrase', 285), CONF.get('y_mot', 470)
def textes(derriere, devant, t):
    for a, b, chap, hero, th in SEG:
        if a - 0.05 <= t < b:
            k = out_cubic(prog(t, a - 0.05, 0.35)); ko = in_cubic(prog(t, b - 0.22, 0.22)) if b < FIN else 0
            poser(devant, chapeau_img(chap), W / 2, Y_CHAP + (1 - k) * 30 - ko * 20, 1, k * (1 - ko))
            if t >= th - 0.08:
                kh = out_cubic(prog(t, th - 0.08, 0.45))
                taille = 330 if len(hero) <= 3 else 250 if len(hero) <= 9 else 190 if len(hero) <= 13 else 160
                cible = devant if hero in DEVANT else derriere
                poser(cible, heros_img(hero, taille), W / 2, Y_HEROS + (1 - kh) * 40, 1.12 - 0.12 * kh, kh * (1 - ko), 0, (1 - kh) * 18 + ko * 14)
            return

# Lignes de texte en plus (devant) : [début, fin, texte, y]
def lignes_bas(devant, t):
    for a, b, s_, y in CONF.get('lignes_bas', []):
        if a <= t < b:
            k = out_cubic(prog(t, a, 0.35)); ko = in_cubic(prog(t, b - 0.22, 0.22))
            poser(devant, chapeau_img(s_), W / 2, y + (1 - k) * 30, 1, k * (1 - ko))

# Cartes (captures du site, derrière la personne) : [début, fin, capture, étiquette, côté g/d, défilement]
CARTES = [tuple(x) for x in CONF.get('cartes', [])]
def cartes(derriere, t):
    for a, b, nom, etiq, cote, defil in CARTES:
        if a <= t < b + 0.3:
            k = out_back(prog(t, a, 0.5), 1.2); ko = in_cubic(prog(t, b - 0.05, 0.3))
            s = (0.5 - 0.5 * math.cos(math.pi * prog(t, a + 0.4, (b - a) - 0.6))) if defil else 0
            im = carte_img(nom, etiq, s, 370, 700, 4200 if defil else 0)
            sx = -1 if cote == 'g' else 1
            cx = W / 2 + sx * 300 + sx * (1 - k) * 420 + sx * ko * 500
            ang = -sx * 7 + math.sin(t * 1.6) * 1.2
            poser(derriere, im, cx, 1180 + math.sin(t * 1.3) * 10, 1, clamp(k * 1.5) * (1 - ko), ang)


# Encarts (sections du site, sans inclinaison) : [début, fin, capture, [y0, y1] en px de la capture, largeur, cx, cy, anim, plan]
#   anim : "monte" (glisse du bas), "zoom" (apparaît en grossissant), "gauche"/"droite" (glisse depuis le côté)
#   plan : "derriere" (la personne passe devant) ou "devant"
@lru_cache(None)
def encart_img(nom, y0, y1, larg):
    src = Image.open(os.path.join(ICI, 'captures', f'{nom}.png')).convert('RGBA')
    im = src.crop((0, y0, src.width, min(y1, src.height)))
    im = im.resize((larg, int(im.height * larg / im.width)), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=30, fill=255)
    im.putalpha(m)
    return ombre(im, 26, 14, 150)
def encarts(derriere, devant, t):
    for a, b, nom, (y0, y1), larg, cx, cy, anim, plan in CONF.get('encarts', []):
        if a <= t < b + 0.3:
            k = out_cubic(prog(t, a, 0.45)); ko = in_cubic(prog(t, b - 0.05, 0.3))
            im = encart_img(nom, y0, y1, larg); x, y, e = cx, cy, 1.0
            if anim == 'monte': y = cy + (1 - k) * 260 + ko * 120
            elif anim == 'zoom': kb = out_back(prog(t, a, 0.45), 1.4); e = 0.55 + 0.45 * kb - 0.1 * ko
            elif anim == 'gauche': x = cx - (1 - k) * 600 - ko * 400
            elif anim == 'droite': x = cx + (1 - k) * 600 + ko * 400
            y += math.sin(t * 1.4) * 8
            poser(derriere if plan == 'derriere' else devant, im, x, y, e, clamp(k * 1.6) * (1 - ko))

# Pastilles blanches (devant) : [début, fin, texte, icône ("icone" = logo FOOTPRO, ou un emoji, ou null), bouton, y]
@lru_cache(None)
def pastille_conf(texte_, icone, bouton):
    ic = ICONE_P if icone == 'icone' else emoji(icone, 44) if icone else None
    return pastille(texte_, ic, bouton, taille=38)
def pastille_opp(poste, etat):
    if etat == 0: return pastille(f'Opportunité · {poste}', emoji('⚽', 40), 'Postuler', taille=36)
    return pastille(f'Opportunité · {poste}', emoji('⚽', 40), '✓ Envoyée', VERT, taille=36)
OPPS = [tuple(x) for x in CONF.get('postuler', [])]   # [poste, apparition, clic, fin]
OPP_IMG = {(p, e): pastille_opp(p, e) for p, *_ in OPPS for e in (0, 1)}
REP = [tuple(x) for x in CONF.get('mots_cotes', [])]  # [texte, début, fin, côté, y]
REP_IMG = {x[0]: pastille(x[0], emoji(x[5], 42) if len(x) > 5 else None, taille=40) for x in REP}
DOIGT = emoji('👆', 90)

def pastilles(devant, t):
    def p(im, a, b, cx, cy, ang=0):
        if a <= t < b:
            k = out_back(prog(t, a, 0.35)); ko = in_cubic(prog(t, b - 0.2, 0.2))
            poser(devant, im, cx, cy + (1 - k) * 40, 0.85 + 0.15 * k, clamp(k * 1.6) * (1 - ko), ang)
    for a, b, txt, ic, bouton, y in CONF.get('pastilles', []):
        p(pastille_conf(txt, ic, bouton), a, b, W / 2, y)
    for poste, a, c, b in OPPS:
        etat = 1 if t >= c + 0.1 else 0
        p(OPP_IMG[(poste, etat)], a, b, W / 2, 1520)
        if c - 0.1 <= t < c + 0.45:
            im = OPP_IMG[(poste, 0)]
            poser(devant, DOIGT, W / 2 + im.width / 2 - 110, 1600 + 25 * (1 - prog(t, c - 0.1, 0.15)), 1, 1 - prog(t, c + 0.25, 0.2))
    for n, a, b, cote, y, *_ in REP:
        im = REP_IMG[n]
        cx = 40 + im.width / 2 if cote == 'g' else W - 40 - im.width / 2
        p(im, a, b, cx, y, 3 if cote == 'g' else -3)
    # icône FOOTPRO (révélation) : [début, fin]
    if CONF.get('icone'):
        a, b = CONF['icone']
        if a <= t < b:
            k = out_back(prog(t, a, 0.45)); ko = in_cubic(prog(t, b - 0.17, 0.17))
            poser(devant, ombre(ICONE.resize((190, 190), Image.LANCZOS), 18, 10, 140), W / 2, 1330 + (1 - k) * 60 + math.sin(t * 3) * 6, 0.6 + 0.4 * k, clamp(k * 1.5) * (1 - ko))

# ---------- Couleurs : calques sRGB -> signal HLG BT.2020 (même rendu que la vidéo d'origine) ----------
def lut_srgb():
    c = np.arange(256) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)
LIN = lut_srgb()
M = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)
def hlg(e):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    e = np.clip(e, 0, 1)
    return np.where(e <= 1 / 12, np.sqrt(3 * e), a * np.log(np.maximum(12 * e - b, 1e-6)) + c)
def vers_hlg(rgb8):
    lin = LIN[rgb8] @ M.T
    return hlg(lin * 0.2647) * 65535.0

def composer(frame, calque, masque=None):
    """frame : float32 HxWx3 (0-65535, signal HLG). calque RGBA sRGB. masque : personne (0-1) qui passe devant."""
    bb = calque.getbbox()
    if not bb: return
    x0, y0, x1, y1 = bb
    arr = np.asarray(calque.crop(bb))
    a = arr[..., 3:4].astype(np.float32) / 255.0
    if masque is not None: a = a * (1 - masque[y0:y1, x0:x1, None])
    col = vers_hlg(arr[..., :3])
    zone = frame[y0:y1, x0:x1]
    frame[y0:y1, x0:x1] = zone * (1 - a) + col * a

def apercu_sdr(out):
    e = out.astype(np.float32) / 65535.0
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    lin = np.where(e <= 0.5, e * e / 3, (np.exp((e - c) / a) + b) / 12) / 0.2647
    lin = lin @ np.linalg.inv(M).T
    lin = lin / (1 + lin / 4)  # léger tassement des hautes lumières
    sr = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)
    return Image.fromarray((np.clip(sr, 0, 1) * 255).astype(np.uint8))

def lecteurs():
    # Nettoyage léger du bruit et des défauts de compression du téléphone (avant tout le reste).
    debruit = 'hqdn3d=2:1.5:5:4,' if Q.get('debruitage', False) else ''
    d = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', debruit + 'scale=in_range=tv:out_range=pc:in_color_matrix=bt2020:out_color_matrix=bt2020,format=rgb48le', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    m = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', CONF.get('masque', 'masque.mkv'), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    while True:
        b = d.stdout.read(W * H * 6); mb = m.stdout.read(W * H)
        if len(b) < W * H * 6 or len(mb) < W * H: break
        yield np.frombuffer(b, np.uint16).reshape(H, W, 3), np.frombuffer(mb, np.uint8).reshape(H, W)

# Rendu « caméra » : arrière-plan flouté comme avec un objectif pro (le lointain plus que le sol proche),
# netteté renforcée sur la personne.
Q = CONF.get('qualite', {})
FLOU = float(Q.get('flou_fond', 0))
MARGE = int(Q.get('marge', 18))
NET = float(Q.get('nettete', 0))
_y = np.linspace(0, 1, H, dtype=np.float32)
POIDS_FLOU = np.clip(1 - (_y - 0.5) / 0.5 * 0.85, 0.15, 1)[:, None, None]  # lointain (haut) : 100 %, sol proche : 15 %

_PROTEGE = None
def camera(frame, msk):
    """Flou d'arrière-plan doux + netteté sur la personne. La zone protégée (personne + marge de sécurité) est
    lissée dans le temps : le flou ne mord jamais sur la tête, les cheveux ou les mains, et ne scintille pas."""
    import cv2
    global _PROTEGE
    m = msk[..., None]
    if NET > 0:
        doux = cv2.GaussianBlur(frame, (0, 0), 1.3)
        frame = frame + NET * (frame - doux) * m
    if FLOU > 0:
        p = cv2.dilate(msk, np.ones((MARGE * 2 + 1, MARGE * 2 + 1), np.uint8))           # marge autour de la silhouette
        p = cv2.GaussianBlur(p, (0, 0), MARGE * 0.6)                                       # bord très progressif
        p = np.maximum(p, msk)
        _PROTEGE = p if _PROTEGE is None else np.maximum(p, 0.6 * _PROTEGE + 0.4 * p)      # stable d'une image à l'autre
        bg = (1 - msk)[..., None]
        fond = cv2.GaussianBlur(frame * bg, (0, 0), FLOU) / np.maximum(cv2.GaussianBlur(bg, (0, 0), FLOU)[..., None], 1e-3)
        k = (1 - _PROTEGE[..., None]) * POIDS_FLOU
        frame = frame * (1 - k) + fond * k
    return frame

def image(t, src16, masque8):
    frame = src16.astype(np.float32)
    msk = masque8.astype(np.float32) / 255.0
    frame = camera(frame, msk)
    derriere = Image.new('RGBA', (W, H), (0, 0, 0, 0)); devant = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cartes(derriere, t); encarts(derriere, devant, t); textes(derriere, devant, t); lignes_bas(devant, t); pastilles(devant, t)
    composer(frame, derriere, msk)
    composer(frame, devant)
    return np.clip(frame, 0, 65535).astype(np.uint16)

if __name__ == '__main__':
    if len(sys.argv) > 2:  # aperçus (converti en SDR seulement pour regarder)
        temps = [float(x) for x in sys.argv[2:]]
        voulu = {int(tt * FPS): tt for tt in temps}
        for i, (s16, m8) in enumerate(lecteurs()):
            if i in voulu:
                tt = voulu[i]; out = image(tt, s16, m8)
                apercu_sdr(out).resize((360, 640), Image.LANCZOS).save(f'apercu_{tt:05.2f}.jpg', quality=88)
            if i > max(voulu): break
        sys.exit()
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            # Un seul encodage, en HEVC 10 bits (le format des iPhone) : pas de dégradation en cascade.
                            '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt2020:out_color_matrix=bt2020,format=yuv420p10le',
                            '-c:v', 'libx265', '-preset', 'slow', '-crf', str(Q.get('crf', 16)), '-tag:v', 'hvc1',
                            '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error',
                            '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv',
                            'image_seule.mp4'], stdin=subprocess.PIPE)
    dernier = None; gen = lecteurs()
    for i in range(NF):
        t = i / FPS
        try: dernier = next(gen)
        except StopIteration: pass
        enc.stdin.write(image(t, *dernier).tobytes())
        if i % 150 == 0: print('image', i, '/', NF, flush=True)
    enc.stdin.close(); enc.wait(); print('ok')
