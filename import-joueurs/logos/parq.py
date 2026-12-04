"""Relie les clubs aux logos par identifiant Wikidata (Q) : 1) lignes Wikidata ; 2) noms API par vote des joueurs."""
import json, sys, collections
sys.path.insert(0, '.')
from match import logo, norm
W = '../wiki/'
BYQ = {e['q']: e for e in json.load(open('liste.json'))}
liens, D = json.load(open(W + 'liens_wd.json')), json.load(open(W + 'details.json'))
J = {r['id']: r for r in json.load(open(W + 'joueurs_club.json'))}
ren = {}          # (ancien nom, pays) -> (nouveau nom, pays logo)
votes = collections.defaultdict(collections.Counter)
for jid, q in liens.items():
    d = D.get(q)
    if not d: continue
    for (tq, tl, tiso, s, e, m, g, acq) in d['eq']:
        if tq in BYQ and tl and not logo(tl, tiso):
            b = BYQ[tq]; ren[(tl, tiso)] = (b['n'], b['p'])
    j = J.get(jid)
    if j and j['club'] and not logo(j['club'], j['pays']):
        actu = [t for t in d['eq'] if t[0] in BYQ and not t[4] and BYQ[t[0]]['p'] == j['pays']]
        for t in actu: votes[(j['club'], j['pays'])][t[0]] += 1
for k, c in votes.items():
    (q, n), tot = c.most_common(1)[0], sum(c.values())
    if n >= 2 and n / tot >= 0.6 and k not in ren:
        ren[k] = (BYQ[q]['n'], BYQ[q]['p'])
ok = {k: v for k, v in ren.items() if logo(v[0], v[1])}
json.dump([{'ancien': a, 'pays': p, 'nouveau': n, 'pays_logo': pl} for (a, p), (n, pl) in ok.items()], open('plan3.json', 'w'), ensure_ascii=False, indent=0)
print(len(ok), 'renommages surs')
for (a, p), (n, pl) in list(ok.items())[:40]: print(f'{a} [{p}] -> {n} [{pl}]')
