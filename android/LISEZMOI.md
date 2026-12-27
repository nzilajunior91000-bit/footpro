# FOOTPRO pour Android

L'application ouvre https://footpro.site en plein écran (Trusted Web Activity).
Une mise à jour du site apparaît donc dans l'app sans nouvel envoi sur Google Play.

- Identifiant : `site.footpro.app` (définitif après le premier envoi)
- Android 7 minimum, cible Android 16 (API 36)

## Compiler

Il faut Java 17 ou plus et le SDK Android 36. Placer `footpro-cle-envoi.jks` et
`keystore.properties` dans ce dossier (ignorés par Git), puis :

    ./gradlew bundleRelease

Résultat : `app/build/outputs/bundle/release/app-release.aab`.
Augmenter `versionCode` dans `app/build.gradle` avant chaque nouvel envoi.

## Relier l'app au site

Servir `site/assetlinks.json` en JSON, sans redirection, à l'adresse
https://footpro.site/.well-known/assetlinks.json (dans un projet Next.js :
`public/.well-known/assetlinks.json`). Sans lui, une barre d'adresse reste visible.

Après le premier envoi, ajouter dans `sha256_cert_fingerprints` l'empreinte SHA-256
de la **clé de signature d'application** affichée par la Play Console. Google signe
l'app avec sa propre clé : l'empreinte actuelle ne couvre que l'APK de test.
