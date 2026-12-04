import json,re,unicodedata
from match import *
EXTRA=str.maketrans({'ł':'l','Ł':'l','ø':'o','Ø':'o','æ':'ae','Æ':'ae','ß':'ss','đ':'d','Đ':'d','ı':'i','þ':'th','Þ':'th','ð':'d','Ð':'d','œ':'oe'})
GEN=set(STOP)|set("f c fk ff fotballklubb fotballforening idrettslag idrettsforening idrottsforening idrottsklubb bollklubb mens men s foot futebol clube kv gd cp ac afc fc sk if ik bk fbc cfc sad sport sports club klub kulubu spor spor kulubu kulub ssv tsv vfb vfl sg ss asd ssd usd fotbal fotboll fodbold voetbalvereniging bv vv nk hnk gnk ofk fk sc ca cd ud rcd sd cf ad sociedad deportiva desportivo e esporte as us".split())-{'real','sporting','atletico','athletic','united','city','town','rovers','wanderers','dynamo','dinamo','spartak','lokomotiv','zenit','olympique','racing','union'}
RES=re.compile(r'\b(ii|b|2|u\d\d|reserves?|primavera|youth|juvenil|jugend|women|womens|feminin\w*|femminile|frauen|dames|kvinner|damer|sector|academy|juniors?|youth sector)\b')
def toks(s):
  s=(s or '').translate(EXTRA)
  s=norm(s); s=re.sub(r'\bst\b','saint',s); s=re.sub(r'\butd\b','united',s)
  return [w for w in s.split() if w]
def core(s): return {w for w in toks(s) if w not in GEN and not RES.fullmatch(w)}
def is_res(s): return bool(RES.search(' '.join(toks(s))))
