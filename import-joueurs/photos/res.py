import json, re, unicodedata
def n(s): return re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii','ignore').decode().lower())
GEN = {'fc','cf','sc','club','de','du','la','le','ks','kf','sk','fk','if','il','ac','as','us','cd','sd','ud','rc','sv','ff','bk','calcio','football','futbol','sport','team','fotball','fotboll','idrettslag','af','cs','ca','ad','united','city','town','ii','b'}
def mots(s): return {t for t in n(s).split() if len(t) >= 3 and t not in GEN}
A, D = json.load(open('amb.json')), json.load(open('details_amb.json'))
I = {r['id']: r for r in json.load(open('jinfo.json'))}
res, reste = {}, []
for jid, cands in A.items():
    j = I[jid]; sc = {}
    for q in cands:
        d = D.get(q); s = 0
        if not d: sc[q] = -1; continue
        for (tq, tl, tiso, a, e, m, g, acq) in d['eq']:
            if mots(tl) & mots(j['c']): s = max(s, 3 if not e or int(e or 0) >= 2024 else 2)
        if j['p'] and any(t[2] == j['p'] for t in d['eq']): s += 1
        if j['n'] and j['n'] in d['iso']: s += 1
        sc[q] = s
    best = sorted(sc.items(), key=lambda x: -x[1])
    if best[0][1] >= 3 and best[0][1] - best[1][1] >= 2: res[jid] = best[0][0]
    else: reste.append((j['prenom'], j['nom'], j['c'], {cands[q]: s for q, s in sc.items()}))
print(len(res), 'resolus ;', len(reste), 'restent ambigus')
for r in reste[:15]: print(r)
L = json.load(open('liens_wd.json')); L.update(res)
json.dump(res, open('amb_resolus.json', 'w'))

# 2e passe : prénom exact + données plus riches (souvent deux fiches Wikidata pour la même personne)
res2 = {}
for jid, cands in A.items():
    if jid in res: continue
    j = I[jid]; p0 = (n(j['prenom']).split() or [''])[0]
    sc = {}
    for q, lab in cands.items():
        d = D.get(q)
        if not d: continue
        s = 0
        for (tq, tl, tiso, a, e, m, g, acq) in d['eq']:
            if mots(tl) & mots(j['c']): s = max(s, 3)
        s += (j['p'] and any(t[2] == j['p'] for t in d['eq'])) + (j['n'] in d['iso']) + 2 * (p0 in n(lab).split()) + (1 if d['tm'] else 0)
        sc[q] = s
    if not sc: continue
    b = sorted(sc.items(), key=lambda x: -x[1])
    if b[0][1] >= 4 and (len(b) == 1 or b[0][1] - b[1][1] >= 1):
        res2[jid] = b[0][0]
print(len(res2), 'resolus en 2e passe')
import random; random.seed(2)
for jid in random.sample(list(res2), min(15, len(res2))): print(I[jid]['prenom'], I[jid]['nom'], I[jid]['c'], '->', A[jid][res2[jid]], D[res2[jid]]['tm'])
res.update(res2); json.dump(res, open('amb_resolus.json', 'w'))
