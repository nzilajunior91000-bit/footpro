import json,re,unicodedata
STOP=set("fc afc pfc sc ssc ac as us cf cd sd ud rc sv fk nk sk ks if ik bk cs sa spa srl asd ssd club football futbol fussball fussballclub calcio de du des la le el of the u17 u18 u19 u20 u21 u23 b ii iii women feminin feminine femminile frauen primavera youth juniors junior reserves reserve sector academy academie jeunes espoirs pret formation r ur urs royal royale union".split())
ALIAS={"FR|psg":"Q483020","FR|paris sg":"Q483020","FR|paris":"Q483020","FR|ol":"Q704","FR|lyon":"Q704","FR|om":"Q132885","GB|man utd":"Q18656","GB|man united":"Q18656","GB|manchester utd":"Q18656","GB|man city":"Q50602","GB|spurs":"Q18741","ES|barca":"Q7156","ES|barcelona":"Q7156","ES|real":"Q8682","ES|atleti":"Q8701","ES|atletico":"Q8701","IT|juve":"Q1422","IT|inter":"Q631","IT|inter milan":"Q631","IT|internazionale":"Q631","DE|bayern":"Q15789","DE|bayern munich":"Q15789","DE|bvb":"Q41420","DE|dortmund":"Q41420"}
def norm(s):
  s=unicodedata.normalize('NFD',s); s=re.sub('[̀-ͯ]','',s).lower()
  return re.sub('[^a-z0-9Ѐ-ӿͰ-Ͽ]+',' ',s).strip()
def coeur(s): return ' '.join(w for w in norm(s).split(' ') if w and w not in STOP)
def index(entries):
  ix={'pn':{},'n':{},'pc':{},'p':{}}
  for e in entries:
    a=norm(e['n']);c=coeur(e['n'])
    ix['pn'][e['p']+'|'+a]=e; ix['n'].setdefault(a,[]).append(e)
    if c: ix['pc'].setdefault(e['p']+'|'+c,[]).append(e)
    ix['p'].setdefault(e['p'],[]).append((e,[w for w in c.split(' ') if w]))
  return ix
def uniq(l):
  out=[];seen=set()
  for e in l:
    if e['url'] not in seen: seen.add(e['url']); out.append(e)
  return out
def m2(ix,nom,pays):
  if not nom: return None
  if pays and (pays.upper()+'|'+norm(nom))=='BE|ur namur flv': nom='Union Royale Namur'
  a=norm(nom)
  if not a: return None
  if not pays:
    b=uniq(ix['n'].get(a,[])); return b[0] if len(b)==1 else None
  P=pays.upper(); h=ix['pn'].get(P+'|'+a)
  if h: return h
  c=coeur(nom)
  if not c: return None
  j=uniq(ix['pc'].get(P+'|'+c,[]))
  if len(j)==1: return j[0]
  m=c.split(' ')
  if not any(len(w)>=4 for w in m): return None
  n=uniq([e for e,mots in ix['p'].get(P,[]) if all(w in mots for w in m)])
  return n[0] if len(n)==1 else None
L=json.load(open('liste.json'))
BYQ={e['q']:e for e in L}
IXB=index([dict(e,url='/logos-clubs/'+e['q']+'.webp') for e in L])
IXA=index([{'n':r['nom'],'p':r['pays'],'url':r['chemin']} for r in json.load(open('admin.json'))])
def logo(nom,pays):
  r=m2(IXA,nom,pays)
  if r: return r['url']
  q=ALIAS.get((pays or '').upper()+'|'+norm(nom or '')) if nom and pays else None
  if q and q in BYQ: return '/logos-clubs/'+q+'.webp'
  r=m2(IXB,nom,pays); return r['url'] if r else None
