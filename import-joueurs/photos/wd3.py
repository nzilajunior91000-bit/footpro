"""Détails Wikidata des joueurs reconnus : lien Transfermarkt, taille, pied, nationalités, clubs et sélections (avec années)."""
import json, sys, time, urllib.request, urllib.parse, os
QA = """SELECT ?p ?tm ?hm ?foot ?iso WHERE { VALUES ?p { %s }
 OPTIONAL { ?p wdt:P2446 ?tm }
 OPTIONAL { ?p p:P2048/psn:P2048/wikibase:quantityAmount ?hm }
 OPTIONAL { ?p wdt:P552 ?f. ?f rdfs:label ?foot FILTER(LANG(?foot)="en") }
 OPTIONAL { ?p wdt:P1532|wdt:P27 ?c. ?c wdt:P297 ?iso } }"""
QB = """SELECT ?p ?t ?tl ?tiso ?s ?e ?m ?g ?acq WHERE { VALUES ?p { %s }
 ?p p:P54 ?st. ?st ps:P54 ?t. FILTER NOT EXISTS { ?st wikibase:rank wikibase:DeprecatedRank }
 OPTIONAL { ?t rdfs:label ?tle FILTER(LANG(?tle)="en") } OPTIONAL { ?t rdfs:label ?tlm FILTER(LANG(?tlm)="mul") }
 BIND(COALESCE(?tle, ?tlm) AS ?tl)
 OPTIONAL { ?t wdt:P17/wdt:P297 ?tiso }
 OPTIONAL { ?st pq:P580 ?s } OPTIONAL { ?st pq:P582 ?e } OPTIONAL { ?st pq:P1350 ?m } OPTIONAL { ?st pq:P1351 ?g }
 OPTIONAL { ?st pq:P1642 ?a. ?a rdfs:label ?acq FILTER(LANG(?acq)="en") } }"""
def req(q):
    for essai in range(6):
        try:
            url = 'https://query.wikidata.org/sparql'
            data = urllib.parse.urlencode({'query': q, 'format': 'json'}).encode()
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'User-Agent': 'footpro-import/1.0', 'content-type': 'application/x-www-form-urlencoded'}), timeout=120))
            return r['results']['bindings']
        except Exception as e:
            print('erreur', e, flush=True); time.sleep(15 * (essai + 1))
    return []
v = lambda x, k: x[k]['value'] if k in x else None
qs = json.load(open('qs.json'))
out = json.load(open('details.json')) if os.path.exists('details.json') else {}
reste = [q for q in qs if q not in out]
for i in range(0, len(reste), 150):
    lot = reste[i:i + 150]; vals = ' '.join('wd:' + q for q in lot)
    D = {q: {'tm': None, 'h': None, 'foot': set(), 'iso': set(), 'eq': []} for q in lot}
    for x in req(QA % vals):
        d = D[v(x, 'p').rsplit('/', 1)[1]]
        d['tm'] = d['tm'] or v(x, 'tm'); d['h'] = d['h'] or v(x, 'hm')
        if v(x, 'foot'): d['foot'].add(v(x, 'foot'))
        if v(x, 'iso'): d['iso'].add(v(x, 'iso'))
    vus = set()
    for x in req(QB % vals):
        q = v(x, 'p').rsplit('/', 1)[1]
        e = (v(x, 't').rsplit('/', 1)[1], v(x, 'tl'), v(x, 'tiso'), (v(x, 's') or '')[:4], (v(x, 'e') or '')[:4], v(x, 'm'), v(x, 'g'), v(x, 'acq'))
        if (q, e[0], e[3]) in vus: continue
        vus.add((q, e[0], e[3])); D[q]['eq'].append(e)
    for q, d in D.items():
        d['foot'] = sorted(d['foot']); d['iso'] = sorted(d['iso']); out[q] = d
    json.dump(out, open('details.json', 'w'))
    print(i + len(lot), '/', len(reste), flush=True); time.sleep(1)
print('DETAILS TERMINES', len(out))
