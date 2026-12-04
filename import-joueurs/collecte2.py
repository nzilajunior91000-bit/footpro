#!/usr/bin/env python3
"""Collecte les joueurs des championnats européens (API-Football), page par page, reprenable."""
import json, os, re, sys, time, urllib.request, urllib.error

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, os.environ.get('DOSSIER', 'raw'))
os.makedirs(RAW, exist_ok=True)
MARGE = int(os.environ.get('MARGE', '1200'))  # requêtes laissées au site chaque jour

EXCLURE = re.compile(r'(Elitettan|^Premier League$|Final Four|Premiership)')


def appel(url):
    for essai in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'footpro-import'})
            with urllib.request.urlopen(req, timeout=60) as r:
                restant = int(r.headers.get('x-ratelimit-requests-remaining', '9999'))
                return json.load(r), restant
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            print('erreur', url, e, flush=True)
            time.sleep(5 * (essai + 1))
    raise RuntimeError('echec ' + url)


STOP = False


def une_ligue(lg):
    global STOP
    lid, nom, pays, saison = lg
    if True:
        if pays in ('Belgium', 'Norway') and EXCLURE.search(nom):
            return
        if nom in ('Elitettan', 'Second League - Final Four'):
            return
        page, total = 1, 1
        while page <= total:
            f = os.path.join(RAW, f'{lid}_{saison}_p{page}.json')
            if os.path.exists(f):
                total = json.load(open(f)).get('paging', {}).get('total', total)
                page += 1
                continue
            d, restant = appel(f'https://v3.football.api-sports.io/players?league={lid}&season={saison}&page={page}')
            if d.get('errors'):
                print('erreurs api', lid, page, d['errors'], flush=True)
                if 'rateLimit' in str(d['errors']):
                    time.sleep(60); continue
                break
            json.dump(d, open(f + '.tmp', 'w')); os.replace(f + '.tmp', f)
            total = d.get('paging', {}).get('total', 1)
            print(f'{pays} | {nom} {saison} p{page}/{total} restant={restant}', flush=True)
            if restant < MARGE:
                STOP = True
            if STOP:
                print('QUOTA: arret, reprendre demain', flush=True)
                return
            page += 1
            time.sleep(0.3)


def sur(lg):
    try:
        une_ligue(lg)
    except Exception as e:
        print('ECHEC ligue', lg, e, flush=True)


def main():
    from concurrent.futures import ThreadPoolExecutor
    ligues = json.load(open(os.path.join(BASE, os.environ.get('LISTE', 'keep.json'))))
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(sur, ligues))
    print('QUOTA ATTEINT' if STOP else 'TERMINE', flush=True)


if __name__ == '__main__':
    main()
