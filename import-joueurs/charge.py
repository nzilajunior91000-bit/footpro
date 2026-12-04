#!/usr/bin/env python3
"""Prépare et charge les fiches importées dans la base FootPro.

Usage : charge.py [--ligues 62,61] [--lot 250] [--sec]   (--sec : n'écrit rien, affiche le bilan)
"""
import argparse, datetime, glob, json, os, re, secrets, sys, unicodedata, urllib.request, uuid

BASE = os.path.dirname(os.path.abspath(__file__))
PROJET = 'hokowxzyzquurnfnembq'
AUJ = datetime.date.today()

POSTES = {'Goalkeeper': 'GB', 'Defender': 'DC', 'Midfielder': 'MC', 'Attacker': 'BU', 'Forward': 'BU'}
EN_PLUS = {  # nationalités écrites autrement que dans /countries
    "cote d'ivoire": 'CI', "côte d'ivoire": 'CI', 'ivory coast': 'CI', 'congo dr': 'CD', 'dr congo': 'CD',
    'korea republic': 'KR', 'cape verde islands': 'CV', 'cape verde': 'CV', 'usa': 'US', 'united states': 'US',
    'guinea bissau': 'GW', 'central african republic': 'CF', 'equatorial guinea': 'GQ', 'czech republic': 'CZ',
    'czechia': 'CZ', 'bosnia and herzegovina': 'BA', 'bosnia': 'BA', 'north macedonia': 'MK', 'macedonia': 'MK',
    'republic of ireland': 'IE', 'ireland': 'IE', 'northern ireland': 'GB', 'england': 'GB', 'scotland': 'GB',
    'wales': 'GB', 'türkiye': 'TR', 'turkey': 'TR', 'russia': 'RU', 'kosovo': 'XK', 'curacao': 'CW',
    'curaçao': 'CW', 'suriname': 'SR', 'comoros': 'KM', 'madagascar': 'MG', 'sierra leone': 'SL',
    'mozambique': 'MZ', 'new caledonia': 'NC', 'french guiana': 'GF', 'guadeloupe': 'GP', 'martinique': 'MQ',
    'reunion': 'RE', 'réunion': 'RE', 'mayotte': 'YT', 'chad': 'TD', 'niger': 'NE', 'south sudan': 'SS',
    'eritrea': 'ER', 'djibouti': 'DJ', 'liberia': 'LR', 'sao tome and principe': 'ST', 'são tomé e príncipe': 'ST',
    'faroe islands': 'FO', 'gibraltar': 'GI', 'liechtenstein': 'LI', 'san marino': 'SM', 'monaco': 'MC',
    'luxembourg': 'LU', 'malta': 'MT', 'cyprus': 'CY', 'iceland': 'IS', 'montenegro': 'ME', 'moldova': 'MD',
    'belarus': 'BY', 'armenia': 'AM', 'georgia': 'GE', 'azerbaijan': 'AZ', 'kazakhstan': 'KZ', 'israel': 'IL',
    'new zealand': 'NZ', 'australia': 'AU', 'canada': 'CA', 'jamaica': 'JM', 'haiti': 'HT', 'venezuela': 'VE',
}


def sans_accents(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def carte_pays():
    m = {}
    for c in json.load(open(os.path.join(BASE, 'countries.json')))['response']:
        code = (c['code'] or '')[:2].upper()
        if re.fullmatch(r'[A-Z]{2}', code):
            m[sans_accents(c['name'].replace('-', ' '))] = code
    for k, v in EN_PLUS.items():
        m[sans_accents(k)] = v
    return m


PAYS = carte_pays()


def iso(nom):
    if not nom:
        return None
    return PAYS.get(sans_accents(nom.replace('-', ' ')))


def nettoie(s, n=80):
    s = re.sub(r'\s+', ' ', (s or '').strip())
    return s[:n] if s else None


def candidats(ligues):
    meilleurs = {}
    for f in glob.glob(os.path.join(BASE, 'raw', '*.json')):
        lid = int(os.path.basename(f).split('_')[0])
        if ligues and lid not in ligues:
            continue
        for r in json.load(open(f)).get('response', []):
            p = r['player']
            stats = [s for s in r['statistics'] if s['league']['id'] == lid] or r['statistics'][:1]
            if not stats:
                continue
            s = stats[0]
            cle = (s['league']['season'] or 0, s['games']['minutes'] or 0)
            if p['id'] in meilleurs and meilleurs[p['id']][0] >= cle:
                continue
            meilleurs[p['id']] = (cle, p, s)
    return meilleurs


def fiche(p, s):
    prenom, nom = nettoie(p.get('firstname')), nettoie(p.get('lastname'))
    if not prenom or not nom or len(nom) < 2:
        return None
    try:
        naissance = datetime.date.fromisoformat(p['birth']['date'])
    except (TypeError, ValueError, KeyError):
        return None
    age = AUJ.year - naissance.year - ((AUJ.month, AUJ.day) < (naissance.month, naissance.day))
    if age < 18 or age > 45:
        return None
    taille = None
    m = re.match(r'(\d{3})', str(p.get('height') or ''))
    if m and 150 <= int(m.group(1)) <= 215:
        taille = int(m.group(1))
    g = s['games']
    return {
        'api': p['id'], 'prenom': prenom, 'nom': nom, 'naissance': naissance.isoformat(),
        'nat': iso(p.get('nationality')), 'poste': POSTES.get(g.get('position')),
        'taille': taille, 'club': nettoie(s['team']['name'], 120), 'division': nettoie(s['league']['name'], 120),
        'pays_club': iso(s['league']['country']), 'saison': s['league']['season'],
        'matchs': g.get('appearences') or 0, 'buts': (s['goals'] or {}).get('total') or 0,
        'passes': (s['goals'] or {}).get('assists') or 0, 'minutes': g.get('minutes') or 0,
    }


def sql(q):
    req = urllib.request.Request(f'https://api.supabase.com/v1/projects/{PROJET}/database/query',
                                 data=json.dumps({'query': q}).encode(), method='POST',
                                 headers={'content-type': 'application/json', 'User-Agent': 'footpro-import'})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


LOT_SQL = """
with d as (select * from jsonb_to_recordset($J$%s$J$::jsonb) as x(id uuid, email text, api int, prenom text, nom text,
  naissance date, nat text, poste text, taille int, club text, division text, pays_club text, saison int,
  matchs int, buts int, passes int, minutes int)),
u as (insert into auth.users (instance_id,id,aud,role,email,raw_app_meta_data,raw_user_meta_data,created_at,updated_at,
  confirmation_token,recovery_token,email_change_token_new,email_change,email_change_token_current,phone_change,
  phone_change_token,reauthentication_token,is_sso_user,is_anonymous)
  select '00000000-0000-0000-0000-000000000000', d.id, 'authenticated','authenticated', d.email,
    '{"footpro_gere":"oui","footpro_acces_offert":"oui","footpro_import":"api-football"}'::jsonb,
    jsonb_build_object('nom',d.nom,'prenom',d.prenom,'role','joueur','langue','fr','date_naissance',d.naissance,'pays',d.nat),
    now(),now(),'','','','','','','','',false,false
  from d where not exists (select 1 from public.joueurs j where j.api_football_id = d.api)
    and not exists (select 1 from public.api_football_liens l where l.api_id = d.api)
  returning id)
insert into auth.identities (provider_id,user_id,identity_data,provider,created_at,updated_at)
select d.id::text, d.id, jsonb_build_object('sub',d.id,'email',d.email,'email_verified',true,'phone_verified',false),'email',now(),now()
  from d join u on u.id = d.id;
"""

LOT_SQL_2 = """
with d as (select * from jsonb_to_recordset($J$%s$J$::jsonb) as x(id uuid, api int, nat text, poste text, taille int,
  club text, division text, pays_club text, saison int, matchs int, buts int, passes int, minutes int)),
j as (update public.joueurs j set api_football_id = d.api, importe_le = now(), poste = d.poste, nationalite = d.nat,
  taille_cm = d.taille, club_actuel = d.club, division = d.division, pays_club = d.pays_club,
  statut = 'sous_contrat', bio_auto = true
  from d where j.id = d.id and j.importe_le is null returning j.id),
c as (update public.comptes c set rapport_email = false from d where c.id = d.id returning c.id)
insert into public.joueurs_carriere (joueur_id, club, pays, division, annee_debut, annee_fin, matchs, buts, passes, minutes)
select d.id, d.club, d.pays_club, d.division, d.saison, null, d.matchs, d.buts, d.passes, nullif(d.minutes, 0)
  from d join j on j.id = d.id where d.club is not null;
select count(*) from (select public.rafraichir_presentation(x.id) from jsonb_to_recordset($J$%s$J$::jsonb) as x(id uuid)) t;
"""


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--ligues', default='')
    a.add_argument('--lot', type=int, default=250)
    a.add_argument('--sec', action='store_true')
    o = a.parse_args()
    ligues = {int(x) for x in o.ligues.split(',') if x}
    deja = {r['api'] for r in sql('select api_football_id api from public.joueurs where api_football_id is not null '
                                   'union select api_id from public.api_football_liens')}
    existants = {(sans_accents(r['p']), sans_accents(r['n']), r['d']) for r in sql(
        "select j.prenom p, j.nom n, c.date_naissance::text d from public.joueurs j join public.comptes c using (id)")}
    fiches, rejet = [], 0
    for _, p, s in candidats(ligues).values():
        f = fiche(p, s)
        if not f:
            rejet += 1
            continue
        if f['api'] in deja or (sans_accents(f['prenom']), sans_accents(f['nom']), f['naissance']) in existants:
            continue
        fiches.append(f)
    print(f'{len(fiches)} fiches a creer, {rejet} rejetees (mineurs, sans date ou sans nom)', flush=True)
    if o.sec:
        print(json.dumps(fiches[:3], ensure_ascii=False, indent=1))
        return
    for i in range(0, len(fiches), o.lot):
        lot = fiches[i:i + o.lot]
        for f in lot:
            f['id'] = str(uuid.uuid4())
            f['email'] = f'gere-{secrets.token_hex(6)}@footpro.invalid'
        js = json.dumps(lot, ensure_ascii=False).replace('$J$', '')
        sql(LOT_SQL % js)
        ids = json.dumps([{'id': f['id']} for f in lot])
        sql(LOT_SQL_2 % (js, ids))
        print(f'lot {i // o.lot + 1}: {i + len(lot)}/{len(fiches)}', flush=True)
    print('CHARGE TERMINE', flush=True)


if __name__ == '__main__':
    main()
