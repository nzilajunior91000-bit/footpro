import json, re, unicodedata, collections
def n(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower())
def toks(s): return [t for t in n(s).split() if len(t) > 1]
W = collections.defaultdict(list)
for w in json.load(open('wd.json')): W[w['d']].append(w)
J = json.load(open('joueurs.json'))
res, amb = [], 0
for j in J:
    nt, pt = toks(j['n']), toks(j['p'])
    at = toks(j['a'] or '')
    c = []
    for w in W.get(j['d'], []):
        ok = False
        for l in w['l']:
            lt = toks(l)
            if not lt or not nt: continue
            # nom de famille : tous ses mots (ou le dernier mot du nom API) présents dans le libellé
            nom_ok = all(t in lt for t in nt) or (at and at[-1] in lt and len(at[-1]) > 3)
            pre_ok = any(t in lt for t in pt) or (lt[0][0] == (pt[0][0] if pt else '?')) or len(lt) == 1
            if nom_ok and pre_ok: ok = True; break
        if ok: c.append(w)
    if len({x['q'] for x in c}) == 1: res.append({'id': j['id'], 'p': j['p'], 'n': j['n'], 'q': c[0]['q'], 'l': c[0]['l'][0], 'img': c[0]['img']})
    elif c: amb += 1
json.dump(res, open('match.json','w'), ensure_ascii=False)
print(len(J), 'joueurs ;', len(res), 'trouves avec photo ;', amb, 'ambigus')
import random; random.seed(1)
for r in random.sample(res, 15): print(r['p'], r['n'], '->', r['l'])
