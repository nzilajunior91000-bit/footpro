import json, sys, time, urllib.request, urllib.parse, os
Q = """SELECT ?p ?d (GROUP_CONCAT(DISTINCT ?l; separator="|") AS ?ls) WHERE {
 ?p wdt:P106 wd:Q937857; wdt:P569 ?d.
 FILTER(?d >= "%s"^^xsd:dateTime && ?d < "%s"^^xsd:dateTime)
 ?p rdfs:label ?l. FILTER(LANG(?l) IN ("en","fr","de","es","it","pt","nl","pl","mul"))
} GROUP BY ?p ?d"""
out = json.load(open('wd_tous.json')) if os.path.exists('wd_tous.json') else {}
for y in range(1981, 2009):
    for h, (a, b) in enumerate([(f'{y}-01-01', f'{y}-07-01'), (f'{y}-07-01', f'{y+1}-01-01')]):
        k = f'{y}-{h}'
        if k in out: continue
        for essai in range(5):
            try:
                url = 'https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(Q % (a, b))
                r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'footpro-import/1.0'}), timeout=120))
                out[k] = [{'q': x['p']['value'].rsplit('/', 1)[1], 'd': x['d']['value'][:10], 'l': x['ls']['value'].split('|')} for x in r['results']['bindings']]
                print(k, len(out[k]), flush=True); break
            except Exception as e:
                print(k, 'erreur', e, flush=True); time.sleep(20)
        json.dump(out, open('wd_tous.json', 'w')); time.sleep(2)
print('total', sum(len(v) for v in out.values()))
