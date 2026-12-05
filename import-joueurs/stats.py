#!/usr/bin/env python3
"""Statistiques API-Football des fiches importées : liens « confirmés » + joueurs_stats_api (+ carrière).

Usage : stats.py DOSSIER [--carriere]   (DOSSIER : fichiers de /players?league&season)
"""
import time, glob, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charge import iso
RENOMME = {(x['ancien'], x['pays']): x['nouveau'] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logos', 'plan2.json')))}

PROJET = 'hokowxzyzquurnfnembq'


def sql(q):
    req = urllib.request.Request(f'https://api.supabase.com/v1/projects/{PROJET}/database/query',
                                 data=json.dumps({'query': q}).encode(), method='POST',
                                 headers={'content-type': 'application/json', 'User-Agent': 'footpro-import'})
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


def main():
    dossier, carriere = sys.argv[1], '--carriere' in sys.argv
    ids = {r['a']: r['id'] for r in sql('select api_football_id a, id from public.joueurs where importe_le is not null')}
    liens, stats = {}, {}
    for f in glob.glob(os.path.join(dossier, '*.json')):
        for r in json.load(open(f)).get('response', []):
            p = r['player']
            jid = ids.get(p['id'])
            if not jid:
                continue
            for s in r['statistics']:
                s['team']['name'] = s['team']['name'] or '?'
                g = s['games']
                m = g.get('appearences') or 0
                if m <= 0 or not s['team']['id'] or not s['league']['id']:
                    continue
                cle = (jid, s['league']['season'], s['team']['id'], s['league']['id'])
                stats[cle] = {
                    'j': jid, 's': s['league']['season'], 'e': s['team']['id'], 'c': s['league']['id'],
                    'club': (s['team']['name'] or '?')[:120], 'comp': (s['league']['name'] or '?')[:120],
                    'pays': (s['league']['country'] or None), 'iso': iso(s['league']['country']), 'm': min(m, 200),
                    't': min(g.get('lineups') or 0, 200), 'min': min(g.get('minutes') or 0, 20000),
                    'b': min((s['goals'] or {}).get('total') or 0, 200), 'p': min((s['goals'] or {}).get('assists') or 0, 200),
                    'y': min((s['cards'] or {}).get('yellow') or 0, 200), 'r': min((s['cards'] or {}).get('red') or 0, 200)}
            liens.setdefault(jid, {'j': jid, 'a': p['id'], 'n': (p.get('name') or '?')[:120],
                                   'd': (p.get('birth') or {}).get('date'), 'nat': (p.get('nationality') or None)})
    print(len(liens), 'joueurs,', len(stats), 'lignes de stats', flush=True)
    L, S = list(liens.values()), list(stats.values())
    for i in range(0, len(L), 2000):
        js = json.dumps(L[i:i + 2000], ensure_ascii=False).replace('$J$', '')
        sql(f"""insert into public.api_football_liens (joueur_id, api_id, nom_api, naissance_api, nationalite_api, etat, repondu_le, synchro_le)
select x.j, x.a, x.n, x.d, left(x.nat, 60), 'confirme', now(), now()
  from jsonb_to_recordset($J${js}$J$::jsonb) x(j uuid, a int, n text, d date, nat text)
on conflict (joueur_id) do nothing;""")
    for i in range(0, len(S), 2000):
        js = json.dumps(S[i:i + 2000], ensure_ascii=False).replace('$J$', '')
        q = f"""with d as (select * from jsonb_to_recordset($J${js}$J$::jsonb) x(j uuid, s int, e int, c int, club text, comp text,
  pays text, m int, t int, min int, b int, p int, y int, r int))
insert into public.joueurs_stats_api (joueur_id, saison, equipe_id, competition_id, club, competition, pays, matchs,
  titularisations, minutes, buts, passes, jaunes, rouges, source)
select j, s, e, c, club, comp, left(pays, 60), m, t, min, b, p, y, r, 'api' from d
on conflict (joueur_id, saison, equipe_id, competition_id) do update set matchs = excluded.matchs,
  titularisations = excluded.titularisations, minutes = excluded.minutes, buts = excluded.buts, passes = excluded.passes,
  jaunes = excluded.jaunes, rouges = excluded.rouges, maj_le = now();"""
        jc = json.dumps([dict(x, clubc=RENOMME.get((x['club'], x['iso']), x['club'])) for x in S[i:i + 2000]], ensure_ascii=False).replace('$J$', '')
        if carriere:
            q += f"""
with d as (select * from jsonb_to_recordset($J${jc}$J$::jsonb) x(j uuid, s int, clubc text, iso text, comp text, m int, b int, p int, min int)),
g as (select j, s, clubc, max(iso) iso, (array_agg(comp order by m desc))[1] comp, sum(m) m, sum(b) b, sum(p) p, sum(min) mi from d group by j, s, clubc)
insert into public.joueurs_carriere (joueur_id, club, pays, division, annee_debut, annee_fin, matchs, buts, passes, minutes)
select g.j, g.clubc, g.iso, g.comp, g.s, g.s + 1, g.m, g.b, g.p, nullif(g.mi, 0) from g
 where not exists (select 1 from public.joueurs_carriere k where k.joueur_id = g.j and (k.annee_debut = g.s or (k.annee_debut <= g.s and k.annee_fin > g.s)))
   and (select count(*) from public.joueurs_carriere k where k.joueur_id = g.j) < 25;"""
        sql(q)
        print('stats', min(i + 2000, len(S)), '/', len(S), flush=True)
    n = sql("select count(*) n from (select public.rafraichir_presentation(id) from public.joueurs where importe_le is not null) t")
    print('presentations', n, flush=True)


if __name__ == '__main__':
    main()
