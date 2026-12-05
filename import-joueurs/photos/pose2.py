#!/usr/bin/env python3
"""Pose les photos libres Wikimedia Commons sur les fiches importées (jeton photo à usage unique + crédit)."""
import hashlib, io, json, os, re, secrets, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageOps
PROJET = 'hokowxzyzquurnfnembq'
UA = {'User-Agent': 'FootProPhotos/1.0 (https://footpro.site; parteneriat.footpro@gmail.com) python-urllib'}
FONCTION_WM = f'https://{PROJET}.supabase.co/functions/v1/photo-wikimedia'
LIMITE = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9

def sql(q):
    req = urllib.request.Request(f'https://api.supabase.com/v1/projects/{PROJET}/database/query', data=json.dumps({'query': q}).encode(),
                                 method='POST', headers={'content-type': 'application/json', 'User-Agent': 'footpro-import'})
    for essai in range(30):  # l'API de Supabase renvoie parfois 502/503 : on réessaie
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print('SQL', e.code, e.read()[:200], flush=True)
            if e.code < 500 or essai == 29: raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print('SQL reseau', e, flush=True)
            if essai == 29: raise
        time.sleep(min(60, 5 * (essai + 1)))

def libre(lic):
    l = (lic or '').lower()
    return (l.startswith('cc by') or l.startswith('cc0') or l.startswith('public domain') or l.startswith('pd')) and 'nc' not in l.split('-') and '-nd' not in l

def vignette(nom, larg):
    f = nom.replace(' ', '_'); h = hashlib.md5(f.encode()).hexdigest(); q = urllib.parse.quote(f)
    if larg and larg <= 500:
        return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}'
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/500px-{q}' + ('.jpg' if f.lower().endswith(('.tif', '.tiff', '.svg')) else '')

def telecharge(url):
    for essai in range(30):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            attente = min(int(e.headers.get('retry-after') or 30), 900) + 5
            print('pause wikimedia', e.code, attente, 's', flush=True); time.sleep(attente)
        except Exception:
            time.sleep(15)
    return None

def portrait(octets):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(octets))).convert('RGB')
    w, h = im.size
    if w / h > 0.8:          # trop large : on garde le centre, en 4:5
        nw = int(h * 0.8); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    elif w / h < 0.7:        # trop haut : on garde le haut (le visage)
        nh = int(w / 0.75); y = int((h - nh) * 0.1); im = im.crop((0, y, w, y + nh))
    im.thumbnail((500, 700))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86, optimize=True); return b.getvalue()

def enregistrer(credits):
    js = json.dumps(credits, ensure_ascii=False).replace('$J$', '')
    d = f"with d as (select * from jsonb_to_recordset($J${js}$J$::jsonb) x(j uuid, c text, a text, l text, u text, s text)) "
    sql(d + """insert into public.photos_credits (joueur_id, chemin, auteur, licence, licence_url, source_url) select j, c, a, l, u, s from d
on conflict (joueur_id) do update set chemin = excluded.chemin, auteur = excluded.auteur, licence = excluded.licence,
  licence_url = excluded.licence_url, source_url = excluded.source_url, pose_le = now()""")
    sql(d + "delete from public.notifications n using d where n.compte_id = d.j and n.type = 'fiche_modifiee'")
    sql(d + "select count(*) from (select public.rafraichir_presentation(j) from d) t")

def rattrapage(M, L):
    """Photos posées sans crédit (interruption) : on retrouve le fichier Commons et on écrit le crédit."""
    r = sql("select j.id, j.photo_chemin c from public.joueurs j where j.importe_le is not null and j.photo_chemin is not null "
            "and not exists (select 1 from public.photos_credits p where p.joueur_id = j.id)")
    par = {m['id']: m for m in M}; credits = []
    for x in r:
        m = par.get(x['id'])
        if not m: continue
        nom = urllib.parse.unquote(m['img'].rsplit('/', 1)[1]); li = L[nom]
        credits.append({'j': x['id'], 'c': x['c'], 'a': li['auteur'], 'l': li['lic'], 'u': li.get('url') or None,
                        's': 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(nom.replace(' ', '_'))})
    if credits: enregistrer(credits)
    print('rattrapage credits', len(credits), flush=True)

def main():
    M = json.load(open('match.json')); L = json.load(open('lic.json'))
    fait = json.load(open('pose.json')) if os.path.exists('pose.json') else {}
    rattrapage(M, L)
    deja = {r['id'] for r in sql('select id from public.joueurs where importe_le is not null and photo_chemin is not null')}
    a_faire = []
    for m in M:
        nom = urllib.parse.unquote(m['img'].rsplit('/', 1)[1]); li = L.get(nom)
        if m['id'] in fait or m['id'] in deja or not li or not libre(li['lic']) or not li.get('auteur'):
            continue
        a_faire.append((m, nom, li))
    a_faire = a_faire[:LIMITE]
    print(len(a_faire), 'photos a poser', flush=True)
    for i in range(0, len(a_faire), 25):
        lot = a_faire[i:i + 25]
        jetons = {m['id']: secrets.token_urlsafe(36) for m, _, _ in lot}
        vals = ','.join(f"('{hashlib.sha256(t.encode()).hexdigest()}','{j}',now()+interval '6 hours')" for j, t in jetons.items())
        sql(f'insert into outils.jetons_photo (empreinte, joueur_id, expire_le) values {vals}')
        credits = []
        for m, nom, li in lot:
            corps = json.dumps({'url': vignette(nom, li.get('w'))}).encode()
            chemin = None
            for essai in range(12):
                req = urllib.request.Request(FONCTION_WM, data=corps, method='POST', headers={'x-jeton-photo': jetons[m['id']], 'content-type': 'application/json'})
                try:
                    with urllib.request.urlopen(req, timeout=90) as r: chemin = json.load(r)['chemin']; break
                except urllib.error.HTTPError as e:
                    corps_err = e.read().decode(errors='ignore')
                    if e.code == 429:
                        try: att = int(json.loads(corps_err).get('attente') or 30)
                        except Exception: att = 30
                        print('pause wikimedia', min(att, 900), 's', flush=True); time.sleep(min(att, 900) + 2); continue
                    print('echec', m['id'], e.code, corps_err[:120], flush=True); break
                except Exception as e:
                    print('reseau', e, flush=True); time.sleep(10)
            if not chemin: continue
            credits.append({'j': m['id'], 'c': chemin, 'a': li['auteur'], 'l': li['lic'], 'u': li.get('url') or None,
                            's': 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(nom.replace(' ', '_'))})
            fait[m['id']] = chemin
            time.sleep(1)
        if credits:
            enregistrer(credits)
        sql("delete from outils.jetons_photo where joueur_id in (select id from public.joueurs where importe_le is not null)")
        json.dump(fait, open('pose.json.tmp', 'w')); os.replace('pose.json.tmp', 'pose.json')
        print('pose', len(fait), flush=True)
    print('POSE TERMINEE', len(fait), flush=True)

if __name__ == '__main__':
    main()
