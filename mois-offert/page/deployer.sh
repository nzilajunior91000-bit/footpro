#!/usr/bin/env bash
# Publie index.html sur offre.footpro.site (Worker Cloudflare « footpro-mois-offert »).
# Nécessite CLOUDFLARE_API_TOKEN (droits Workers Scripts : édition).
set -euo pipefail
cd "$(dirname "$0")"
COMPTE=79f28e0883237e895f2fd542df0f3885
NOM=footpro-mois-offert
DOMAINE=offre.footpro.site
ZONE=a1d655280fe92ff0c6506b982a79ee2e
API=https://api.cloudflare.com/client/v4
AUTH="Authorization: Bearer ${CLOUDFLARE_API_TOKEN:?}"
TMP=$(mktemp -d)

python3 - "$TMP/worker.js" <<'PY'
import json, sys
html = open("index.html", encoding="utf-8").read()
open(sys.argv[1], "w", encoding="utf-8").write(
"const HTML = " + json.dumps(html) + ";\n" +
"""export default {
  fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === "/robots.txt") return new Response("User-agent: *\\nDisallow: /\\n", { headers: { "Content-Type": "text/plain" } });
    if (url.pathname !== "/" && url.pathname !== "/index.html") return Response.redirect(url.origin + "/", 302);
    return new Response(HTML, { headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "public, max-age=300",
      "X-Content-Type-Options": "nosniff",
      "X-Robots-Tag": "noindex, nofollow",
      "Referrer-Policy": "strict-origin-when-cross-origin",
    }});
  },
};
""")
PY

curl -sf -X PUT "$API/accounts/$COMPTE/workers/scripts/$NOM" -H "$AUTH" \
  -F 'metadata={"main_module":"worker.js","compatibility_date":"2026-11-01"};type=application/json' \
  -F "worker.js=@$TMP/worker.js;type=application/javascript+module" > /dev/null
echo "Worker $NOM publié"

curl -sf -X PUT "$API/accounts/$COMPTE/workers/domains" -H "$AUTH" -H "Content-Type: application/json" \
  -d "{\"hostname\":\"$DOMAINE\",\"service\":\"$NOM\",\"zone_id\":\"$ZONE\",\"environment\":\"production\"}" > /dev/null
echo "Domaine https://$DOMAINE relié"
rm -rf "$TMP"
