// Fonction Supabase « mois-offert »
// Reçoit { email } depuis la page offre.footpro.site, attribue un code Stripe
// unique de la réserve (toujours le même pour un e-mail donné) et l'envoie par e-mail.
// Le code n'est JAMAIS renvoyé au navigateur : il faut ouvrir sa boîte mail,
// ce qui empêche de récupérer des codes en tapant des adresses inventées.
import { createClient } from "npm:@supabase/supabase-js@2";

const ORIGINES = ["https://offre.footpro.site", "https://footpro.site", "https://www.footpro.site"];
const MAX_DEMANDES_PAR_HEURE = 5; // par adresse IP
const SEUIL_ALERTE = 20; // prévenir support@ quand il reste ce nombre de codes libres
const LIEN_INSCRIPTION = "https://footpro.site/fr/inscription";

const supabase = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false },
});

function cors(origine: string | null) {
  return {
    "Access-Control-Allow-Origin": origine && ORIGINES.includes(origine) ? origine : ORIGINES[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type",
    "Vary": "Origin",
  };
}

function reponse(statut: number, corps: unknown, origine: string | null) {
  return new Response(JSON.stringify(corps), {
    status: statut,
    headers: { "Content-Type": "application/json", ...cors(origine) },
  });
}

// Même personne = même clé : minuscules, sans « +alias », sans points pour Gmail.
function cleEmail(email: string) {
  let [local, domaine] = email.split("@");
  local = local.split("+")[0];
  if (domaine === "googlemail.com") domaine = "gmail.com";
  if (domaine === "gmail.com") local = local.replaceAll(".", "");
  return `${local}@${domaine}`;
}

function htmlEmail(code: string) {
  return `<!doctype html><html lang="fr"><body style="margin:0;background:#050d22;font-family:Inter,Arial,sans-serif;color:#ffffff">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#050d22;padding:32px 16px"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:480px">
<tr><td style="font-size:26px;font-weight:800;font-style:italic;letter-spacing:.5px;padding-bottom:24px">FOOT<span style="color:#36b6ff">PRO</span></td></tr>
<tr><td style="font-size:22px;font-weight:700;padding-bottom:8px">Ton mois offert est là&nbsp;🎁</td></tr>
<tr><td style="font-size:15px;line-height:1.6;color:#c9d6f0;padding-bottom:24px">Voici ton code personnel. Il ne fonctionne qu'une seule fois&nbsp;: garde-le pour toi.</td></tr>
<tr><td align="center" style="background:#0b1426;border:2px dashed #0b6cff;border-radius:14px;padding:22px 12px">
<div style="font-size:12px;letter-spacing:2px;color:#9cc0ff;text-transform:uppercase;padding-bottom:6px">Ton code</div>
<div style="font-family:'Courier New',monospace;font-size:32px;font-weight:700;letter-spacing:4px;color:#ffffff">${code}</div>
</td></tr>
<tr><td style="font-size:15px;line-height:1.7;color:#c9d6f0;padding:24px 0 8px">
<b style="color:#fff">Comment l'utiliser&nbsp;:</b><br>
1. Crée ton compte sur FOOTPRO (joueur ou agent).<br>
2. Choisis ton abonnement.<br>
3. Sur la page de paiement, clique sur <b style="color:#fff">«&nbsp;Ajouter un code promo&nbsp;»</b> et tape <b style="color:#fff">${code}</b>.<br>
Ton premier mois est à 0&nbsp;€. Tu peux résilier quand tu veux.
</td></tr>
<tr><td align="center" style="padding:16px 0 28px"><a href="${LIEN_INSCRIPTION}" style="display:inline-block;background:#0b6cff;color:#fff;text-decoration:none;font-weight:700;padding:14px 28px;border-radius:12px">Créer mon compte</a></td></tr>
<tr><td style="font-size:12px;color:#6f7f9e;line-height:1.5">Tu reçois cet e-mail parce que tu as demandé ton mois offert sur offre.footpro.site. Une question&nbsp;? Réponds simplement à ce message.</td></tr>
</table></td></tr></table></body></html>`;
}

function texteEmail(code: string) {
  return `Ton mois offert FOOTPRO\n\nTon code personnel (une seule utilisation) : ${code}\n\n` +
    `1. Crée ton compte : ${LIEN_INSCRIPTION}\n2. Choisis ton abonnement.\n` +
    `3. Sur la page de paiement, clique sur « Ajouter un code promo » et tape ${code}.\n\n` +
    `Ton premier mois est à 0 €. Tu peux résilier quand tu veux.`;
}

async function envoyer(a: string, sujet: string, html: string, texte: string, cleIdem: string) {
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${Deno.env.get("RESEND_API_KEY")}`,
      "Content-Type": "application/json",
      "Idempotency-Key": cleIdem,
    },
    body: JSON.stringify({
      from: "FOOTPRO <no-reply@footpro.site>",
      reply_to: "support@footpro.site",
      to: [a],
      subject: sujet,
      html,
      text: texte,
    }),
  });
  if (!r.ok) throw new Error(`Resend ${r.status}: ${await r.text()}`);
}

Deno.serve(async (req) => {
  const origine = req.headers.get("origin");
  if (req.method === "OPTIONS") return new Response(null, { headers: cors(origine) });
  if (req.method !== "POST") return reponse(405, { erreur: "methode" }, origine);

  let corps: { email?: string; site?: string };
  try {
    corps = await req.json();
  } catch {
    return reponse(400, { erreur: "email_invalide" }, origine);
  }

  // Champ piège invisible : seuls les robots le remplissent.
  if (corps.site) return reponse(200, { ok: true }, origine);

  const email = String(corps.email ?? "").trim().toLowerCase();
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/.test(email)) {
    return reponse(400, { erreur: "email_invalide" }, origine);
  }

  // Limite par IP.
  const ip = (req.headers.get("x-forwarded-for") ?? "inconnue").split(",")[0].trim();
  const depuis = new Date(Date.now() - 3600_000).toISOString();
  const { count } = await supabase.from("mois_offert_demandes").select("id", { count: "exact", head: true })
    .eq("ip", ip).gte("cree_le", depuis);
  if ((count ?? 0) >= MAX_DEMANDES_PAR_HEURE) return reponse(429, { erreur: "trop_de_demandes" }, origine);
  await supabase.from("mois_offert_demandes").insert({ ip });

  const { data, error } = await supabase.rpc("attribuer_mois_offert", { p_email: cleEmail(email) });
  if (error) {
    console.error("rpc", error);
    return reponse(500, { erreur: "serveur" }, origine);
  }
  const ligne = data?.[0];
  if (!ligne) {
    await envoyer("support@footpro.site", "Mois offert : réserve de codes VIDE",
      "<p>Plus aucun code libre. Lance <code>mois-offert/creer-codes.py</code> pour en recréer.</p>",
      "Plus aucun code libre. Lance mois-offert/creer-codes.py pour en recréer.", `reserve-vide-${new Date().toISOString().slice(0, 13)}`)
      .catch(console.error);
    return reponse(503, { erreur: "plus_de_codes" }, origine);
  }

  // Déjà envoyé il y a moins de 10 min (ou 5 fois) : on ne renvoie pas, mais on répond OK.
  if (!ligne.renvoi_autorise) return reponse(200, { ok: true, deja: true }, origine);

  try {
    await envoyer(email, "Ton mois offert FOOTPRO 🎁", htmlEmail(ligne.code), texteEmail(ligne.code),
      `mois-offert-${ligne.code}-${Date.now() - (Date.now() % 600_000)}`);
  } catch (e) {
    console.error(e);
    return reponse(502, { erreur: "envoi" }, origine);
  }

  if (ligne.nouveau) {
    const { count: libres } = await supabase.from("mois_offert_codes").select("code", { count: "exact", head: true })
      .is("email", null);
    if (libres === SEUIL_ALERTE) {
      await envoyer("support@footpro.site", `Mois offert : plus que ${SEUIL_ALERTE} codes`,
        `<p>Il reste ${SEUIL_ALERTE} codes libres. Lance <code>mois-offert/creer-codes.py</code> pour en ajouter.</p>`,
        `Il reste ${SEUIL_ALERTE} codes libres. Lance mois-offert/creer-codes.py pour en ajouter.`, `reserve-basse-${SEUIL_ALERTE}`)
        .catch(console.error);
    }
  }

  return reponse(200, { ok: true, deja: !ligne.nouveau }, origine);
});
