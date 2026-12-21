# Mois offert : un code promo unique par personne

**Page en ligne : https://offre.footpro.site**

À coller dans tes réponses automatiques (DM, commentaires, bio) :

> Merci ! 🎁 Récupère ton 1er mois FOOTPRO offert ici : https://offre.footpro.site

## Comment ça marche

```
DM / commentaire → réponse auto avec le lien → offre.footpro.site
→ la personne tape son e-mail → elle reçoit SON code MOIS-XXXXX par e-mail
→ elle s'abonne sur footpro.site et tape le code dans « Ajouter un code promo »
→ 1er mois à 0 €
```

- Chaque code est **unique** et **à usage unique** (Stripe : `max_redemptions = 1`).
- **Un seul code par e-mail.** Si la personne redemande, elle reçoit le même code
  (au plus 5 envois, pas plus d'un toutes les 10 minutes). `prenom+test@…` et,
  pour Gmail, `pre.nom@…` comptent comme la même adresse.
- Le code n'est **jamais affiché sur la page**, seulement envoyé par e-mail : impossible
  d'en récupérer en tapant des adresses inventées.
- 5 demandes par heure au maximum par connexion, plus un champ piège contre les robots.
- Les codes ne sont **pas** reconnus dans le champ « code fondateur » du site : ils se
  saisissent sur la page de paiement Stripe (« Ajouter un code promo »).

## Les pièces

| Élément | Où |
|---|---|
| Coupon Stripe | `arYK5WO5`, « 1er mois offert », 100 %, une fois |
| Codes Stripe | `MOIS-XXXXX`, metadata `type = mois_offert` |
| Réserve de codes | Supabase, table `mois_offert_codes` (code, e-mail, date) |
| Suivi | Supabase, vue `mois_offert_suivi` (codes libres / donnés) |
| Fonction | Supabase Edge Function `mois-offert` (`supabase/index.ts`) |
| Page | Worker Cloudflare `footpro-mois-offert` sur `offre.footpro.site` (`page/`) |
| E-mails | Resend, depuis `no-reply@footpro.site`, réponses vers `support@footpro.site` |

## Au quotidien

- **Combien de codes donnés ?** Dans Supabase → SQL : `select * from mois_offert_suivi;`
- **Qui a reçu quoi ?** `select code, email, attribue_le from mois_offert_codes where email is not null order by attribue_le desc;`
- **Réserve bientôt vide :** un e-mail part à `support@footpro.site` quand il reste 20 codes,
  puis un autre si elle est vide. Pour en remettre :
  ```
  STRIPE_SECRET_KEY=sk_live_... SUPABASE_ACCESS_TOKEN=sbp_... python3 mois-offert/creer-codes.py 200
  ```
- **Modifier la page :** édite `page/index.html` puis `CLOUDFLARE_API_TOKEN=... page/deployer.sh`.
- **Arrêter l'offre :** désactive le coupon dans Stripe, ou supprime le Worker `footpro-mois-offert`.
