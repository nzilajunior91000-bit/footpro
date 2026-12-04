import json, sys, time, urllib.request, urllib.parse
Q = """SELECT ?p ?d ?img (GROUP_CONCAT(DISTINCT ?l; separator="|") AS ?ls) WHERE {
 ?p wdt:P106 wd:Q937857; wdt:P569 ?d; wdt:P18 ?img.
 FILTER(?d >= "%d-01-01"^^xsd:dateTime && ?d < "%d-01-01"^^xsd:dateTime)
 ?p rdfs:label ?l. FILTER(LANG(?l) IN ("en","fr","de","es","it","pt","nl","pl","mul"))
} GROUP BY ?p ?d ?img"""
out = []
for y in range(1981, 2009):
    for essai in range(4):
        try:
            url = 'https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(Q % (y, y + 1))
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'footpro-import/1.0'}), timeout=120))
            b = r['results']['bindings']
            out += [{'q': x['p']['value'].rsplit('/', 1)[1], 'd': x['d']['value'][:10], 'img': x['img']['value'], 'l': x['ls']['value'].split('|')} for x in b]
            print(y, len(b), flush=True); break
        except Exception as e:
            print(y, 'erreur', e, flush=True); time.sleep(20)
    time.sleep(2)
json.dump(out, open('wd.json', 'w'))
print('total', len(out))
