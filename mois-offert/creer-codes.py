#!/usr/bin/env python3
"""Remplit la réserve « mois offert » : crée N codes Stripe à usage unique
(MOIS-XXXXX) sur le coupon « 1er mois offert » et les enregistre dans Supabase.

    STRIPE_SECRET_KEY=sk_live_... SUPABASE_ACCESS_TOKEN=sbp_... python3 creer-codes.py 200

- STRIPE_SECRET_KEY     : clé secrète Stripe (ou clé restreinte « Promotion codes : écriture »)
- SUPABASE_ACCESS_TOKEN : jeton personnel Supabase (supabase.com/dashboard/account/tokens)
Relancer le script ajoute simplement N codes de plus à la réserve.
"""
import json, os, secrets, sys, urllib.error, urllib.parse, urllib.request

COUPON = "arYK5WO5"                 # « 1er mois offert (anciens membres) » : 100 %, une fois
PROJET = "hokowxzyzquurnfnembq"     # projet Supabase footpro
ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # sans 0/O, 1/I/L : lisible à la main


def appel(url, donnees=None, entetes=None, json_body=None):
    corps = None
    entetes = dict(entetes or {})
    if json_body is not None:
        corps = json.dumps(json_body).encode()
        entetes["Content-Type"] = "application/json"
    elif donnees is not None:
        corps = urllib.parse.urlencode(donnees).encode()
    req = urllib.request.Request(url, data=corps, headers=entetes, method="POST" if corps else "GET")
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode()[:300]}")


def creer_code_stripe(cle):
    for _ in range(5):
        code = "MOIS-" + "".join(secrets.choice(ALPHABET) for _ in range(5))
        try:
            p = appel("https://api.stripe.com/v1/promotion_codes",
                      {"promotion[type]": "coupon", "promotion[coupon]": COUPON, "code": code,
                       "max_redemptions": "1", "metadata[type]": "mois_offert"},
                      {"Authorization": f"Bearer {cle}", "Stripe-Version": "2025-09-30.clover"})
            return p["code"], p["id"]
        except RuntimeError as e:
            if "already exists" not in str(e):
                raise
    raise RuntimeError("Impossible de trouver un code libre")


def enregistrer(jeton, lignes):
    valeurs = ",".join(f"('{c}','{i}')" for c, i in lignes)
    appel(f"https://api.supabase.com/v1/projects/{PROJET}/database/query",
          entetes={"Authorization": f"Bearer {jeton}"},
          json_body={"query": f"insert into public.mois_offert_codes (code, stripe_id) values {valeurs} on conflict do nothing"})


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    cle, jeton = os.environ["STRIPE_SECRET_KEY"], os.environ["SUPABASE_ACCESS_TOKEN"]
    lot = []
    for i in range(1, n + 1):
        lot.append(creer_code_stripe(cle))
        if len(lot) == 20 or i == n:
            enregistrer(jeton, lot)
            print(f"{i}/{n} codes créés et enregistrés")
            lot = []


if __name__ == "__main__":
    main()
