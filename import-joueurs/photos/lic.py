import json, time, urllib.request, urllib.parse, os, re, html
M = json.load(open('match.json'))
L = json.load(open('lic.json')) if os.path.exists('lic.json') else {}
noms = [urllib.parse.unquote(m['img'].rsplit('/', 1)[1]) for m in M]
a_faire = [x for x in dict.fromkeys(noms) if x not in L]
def txt(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip()
for i in range(0, len(a_faire), 50):
    lot = a_faire[i:i+50]
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action':'query','format':'json','prop':'imageinfo','iiprop':'extmetadata|size|mime','titles':'|'.join('File:'+x for x in lot)})
    for essai in range(12):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'PhotoLicenseChecker/1.0 (non-commercial batch, low rate)'}), timeout=60)); break
        except Exception as e:
            ra = getattr(e, 'headers', None) and e.headers.get('retry-after'); print('erreur', e, flush=True); time.sleep(int(ra or 10) + 3*essai)
    else: continue
    norm = {x['to']: x['from'] for x in r['query'].get('normalized', [])}
    for p in r['query']['pages'].values():
        t = norm.get(p['title'], p['title'])[5:]
        ii = (p.get('imageinfo') or [{}])[0]; e = ii.get('extmetadata', {})
        g = lambda k: txt(e.get(k, {}).get('value'))
        L[t] = {'lic': g('LicenseShortName'), 'url': g('LicenseUrl'), 'auteur': g('Artist')[:150], 'w': ii.get('width'), 'h': ii.get('height'), 'mime': ii.get('mime')}
    if i % 500 == 0:
        json.dump(L, open('lic.json','w')); print(i, '/', len(a_faire), flush=True)
    time.sleep(5)
json.dump(L, open('lic.json','w'))
import collections; print(collections.Counter(v['lic'] for v in L.values()).most_common(25))
