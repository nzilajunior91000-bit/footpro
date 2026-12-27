# FOOTPRO pour Android

Application Capacitor, jumelle de l'app iPhone. Elle affiche https://footpro.site : une mise à jour du site
apparaît sans nouvel envoi. La marque « FootProApp » permet au site de masquer prix et paiements.

- Identifiant : `site.footpro.app` (le même que sur iPhone). Android 8 minimum, cible Android 17 (API 37).
- Fiche du Play Store : `fiche-google-play/FICHE.md`.

## Compiler

Node.js 24, Java 21 et le SDK Android 37. Placer `footpro-cle-envoi.jks` et `keystore.properties` dans `android/`
(ignorés par Git), puis :

    npm ci && npm run sync
    cd android && ./gradlew bundleRelease

Résultat : `android/app/build/outputs/bundle/release/app-release.aab`.
Augmenter `versionCode` dans `android/app/build.gradle` avant chaque envoi.

## Limites de cette version

- Pas de notifications sur le téléphone : il faut Firebase et une adaptation du serveur (prévu pour iPhone seulement).
  Ne pas ajouter le module sans `google-services.json` : l'app planterait à l'enregistrement.
- Téléchargement de fichiers (dossiers PDF, exports) : le site utilise la fenêtre de partage, absente de la WebView Android.
- Jamais lancée sur un vrai téléphone dans la session de construction.
