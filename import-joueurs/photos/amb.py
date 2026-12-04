import json, re, unicodedata, collections
def n(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower())
def toks(s): return [t for t in n(s).split() if len(t) > 1]
W = collections.defaultdict(list)
for lst in json.load(open('wd_tous.json')).values():
    for w in lst: W[w['d']].append(w)
J = json.load(open('joueurs.json')); L = json.load(open('liens_wd.json'))
amb = {}
for j in J:
    if j['id'] in L: continue
    nt, pt, at = toks(j['n']), toks(j['p']), toks(j['a'] or '')
    c = {}
    for w in W.get(j['d'], []):
        for l in w['l']:
            lt = toks(l)
            if not lt or not nt: continue
            nom_ok = all(t in lt for t in nt) or (at and at[-1] in lt and len(at[-1]) > 3)
            pre_ok = any(t in lt for t in pt) or (lt[0][0] == (pt[0][0] if pt else '?')) or len(lt) == 1
            if nom_ok and pre_ok: c[w['q']] = w['l'][0]; break
    if len(c) > 1: amb[j['id']] = c
json.dump(amb, open('amb.json', 'w'), ensure_ascii=False)
print(len(amb), 'ambigus,', sum(len(v) for v in amb.values()), 'candidats')
json.dump(sorted({q for v in amb.values() for q in v}), open('qs.json', 'w'))
