#!/usr/bin/env python3
"""Complète les fiches importées avec Wikidata : lien Transfermarkt, taille, nationalités, anciens clubs, sélections.
Ne remplace jamais une valeur existante. Usage : chargewd.py [--sec]"""
import json, re, sys, unicodedata, urllib.request
PROJET = 'hokowxzyzquurnfnembq'
def sql(q):
    req = urllib.request.Request(f'https://api.supabase.com/v1/projects/{PROJET}/database/query', data=json.dumps({'query': q}).encode(),
                                 method='POST', headers={'content-type': 'application/json', 'User-Agent': 'footpro-import'})
    with urllib.request.urlopen(req, timeout=600) as r: return json.load(r)
def slug(s): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())).strip('-')[:80] or 'joueur'
PAYS = json.load(open('pays_fr.json'))
UK = {'England': 'Angleterre', 'Scotland': 'Écosse', 'Wales': 'Pays de Galles', 'Northern Ireland': 'Irlande du Nord', 'Republic of Ireland': 'Irlande'}
def selection(label, iso):
    m = re.match(r"^(.*?)\s+(men's\s+)?(national|olympic)\b(.*)$", label or '', re.I)
    if not m or re.search(r'women|futsal|beach|amputee|esports|universit|students|military', label, re.I): return None
    pays = UK.get(m.group(1).strip()) or PAYS.get(iso) or m.group(1).strip()
    u = re.search(r'under[- ](\d\d)', label, re.I)
    cat = f' U{u.group(1)}' if u else (' Olympique' if re.search('olympic', label, re.I) else (' B' if re.search(r'\bB\b', m.group(4)) else ''))
    return (pays + cat)[:120]
def an(x):
    try: return int(x) if x and 1950 <= int(x) <= 2100 else None
    except ValueError: return None
def ent(x):
    try: return max(0, min(int(float(x)), 1500)) if x not in (None, '') else None
    except ValueError: return None
def main():
    sec = '--sec' in sys.argv
    liens, D = json.load(open('liens_wd.json')), json.load(open('details.json'))
    J = {r['id']: r for r in sql("""select j.id, j.prenom, j.nom, j.taille_cm t, j.nationalite n, j.nationalite_2 n2, j.transfermarkt_url tm,
        (select min(annee_debut) from public.joueurs_carriere k where k.joueur_id = j.id) mini,
        (select count(*) from public.joueurs_carriere k where k.joueur_id = j.id) nb
      from public.joueurs j where j.importe_le is not null""")}
    pris_tm = {r['u'] for r in sql("select transfermarkt_url u from public.joueurs where transfermarkt_url is not null")}
    champs, carr = [], []
    stat = {'tm': 0, 'taille': 0, 'nat': 0, 'nat2': 0, 'clubs': 0, 'selections': 0}
    for jid, q in liens.items():
        j, d = J.get(jid), D.get(q)
        if not j or not d: continue
        f = {'id': jid}
        if not j['tm'] and d['tm'] and re.fullmatch(r'\d{1,9}', d['tm']):
            u = f"https://www.transfermarkt.fr/{slug(j['prenom'] + ' ' + j['nom'])}/profil/spieler/{d['tm']}"
            if u not in pris_tm: f['tm'] = u; pris_tm.add(u); stat['tm'] += 1
        if not j['t'] and d['h']:
            h = float(d['h']); h = h * 100 if h < 3 else h
            if 150 <= h <= 215: f['t'] = round(h); stat['taille'] += 1
        isos = [i for i in d['iso'] if re.fullmatch(r'[A-Z]{2}', i)]
        if not j['n'] and isos: f['n'] = isos[0]; stat['nat'] += 1
        nat = j['n'] or f.get('n')
        autres = [i for i in isos if i != nat]
        if not j['n2'] and nat and autres: f['n2'] = autres[0]; stat['nat2'] += 1
        if len(f) > 1: champs.append(f)
        place = 30 - (j['nb'] or 0)
        lignes = []
        for (tq, tl, tiso, s, e, m, g, acq) in d['eq']:
            s, e = an(s), an(e)
            if not s or not tl or (e and e < s): continue
            sel = selection(tl, tiso)
            if sel:
                # Les sélections ne vont plus dans le parcours (décembre 2026) : elles sont résumées dans
                # joueurs.selections (voir migrations/10_selections_hors_parcours.sql).
                continue
            elif re.search(r'national|women', tl, re.I):
                continue
            elif e and j['mini'] and e <= j['mini']:
                lignes.append({'j': jid, 'club': tl[:120], 'pays': tiso, 'div': 'Prêt' if (acq or '').lower() == 'loan' else None, 'd': s, 'f': e, 'm': ent(m), 'b': ent(g), 'sel': 0})
        lignes.sort(key=lambda x: (-x['d'], x['sel']))
        for x in lignes[:max(place, 0)]:
            carr.append(x); stat['selections' if x['sel'] else 'clubs'] += 1
    print(len(champs), 'fiches a completer ;', stat, flush=True)
    if sec:
        print(json.dumps(champs[:3], ensure_ascii=False)); print(json.dumps(carr[:12], ensure_ascii=False)); return
    for i in range(0, len(champs), 2000):
        js = json.dumps(champs[i:i + 2000], ensure_ascii=False).replace('$J$', '')
        sql(f"""with d as (select * from jsonb_to_recordset($J${js}$J$::jsonb) x(id uuid, tm text, t int, n text, n2 text))
update public.joueurs j set transfermarkt_url = coalesce(j.transfermarkt_url, d.tm), taille_cm = coalesce(j.taille_cm, d.t),
  nationalite = coalesce(j.nationalite, d.n),
  nationalite_2 = case when j.nationalite_2 is null and d.n2 is distinct from coalesce(j.nationalite, d.n) then d.n2 else j.nationalite_2 end
  from d where j.id = d.id and j.importe_le is not null;""")
        print('champs', min(i + 2000, len(champs)), flush=True)
    for i in range(0, len(carr), 3000):
        js = json.dumps(carr[i:i + 3000], ensure_ascii=False).replace('$J$', '')
        sql(f"""insert into public.joueurs_carriere (joueur_id, club, pays, division, annee_debut, annee_fin, matchs, buts)
select x.j, x.club, x.pays, x.div, x.d, x.f, x.m, x.b from jsonb_to_recordset($J${js}$J$::jsonb) x(j uuid, club text, pays text, div text, d int, f int, m int, b int)
 where not exists (select 1 from public.joueurs_carriere k where k.joueur_id = x.j and k.club = x.club and k.annee_debut = x.d);""")
        print('carriere', min(i + 3000, len(carr)), flush=True)
    print('presentations', sql("select count(*) n from (select public.rafraichir_presentation(id) from public.joueurs where importe_le is not null) t"), flush=True)
    print('CHARGE WIKIDATA TERMINE', flush=True)
if __name__ == '__main__': main()
