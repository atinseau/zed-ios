# Consignes pour les agents

Ce dossier compile l’application Zed pour iOS, avec l’iPhone Duo comme appareil de référence. Le seul code source est le fork de Zed dans `zed/`. Lire `README.md` et `spec/cible-ios.md` avant de commencer.

## Règles

- Tout changement se fait dans le code source de Zed, à l’endroit où le comportement est défini, de la manière dont l’équipe de Zed l’écrirait. Aucun contournement n’est autorisé. Sont exclus en particulier les correctifs appliqués hors du dépôt, les modifications des dépendances dans `.cargo/`, les valeurs codées en dur qui masquent un symptôme et les vues ou crates parallèles à celles de Zed.
- Aucun changement cassant. Les comportements, réglages, raccourcis, actions et API publiques de Zed restent identiques pour les utilisateurs du bureau.
- Notre build de Zed doit rester compilable et lançable sur macOS, Linux et Windows. On injecte seulement du code propre à iOS, par `cfg(target_os = "ios")`, par les sections `[target.'cfg(target_os = "ios")'.*]` des `Cargo.toml`, dans `crates/zed/resources/ios` ou dans `crates/zed/src/zed/ios`.
- Une crate partagée ne change que si la modification sert aussi le bureau ou répond à une contrainte d’iOS identifiée. Le changement arrive avec ses tests GPUI.
- GPUI vient du dépôt `zed-industries/gpui`, épinglé par révision dans `zed/Cargo.toml`. Un manque de GPUI se corrige dans le clone local `gpui/` (branche `ios/native-views`), que `.cargo/config.toml` substitue à la révision épinglée par `[patch]`. Les changements suivent `gpui/AGENTS.md`, avec une entrée dans `gpui/RELEASE_NOTES.md`.
- Le `[patch]` retire les lignes `source` des crates GPUI dans `zed/Cargo.lock`. Ne jamais committer ces lignes-là.
- `zed/` et `gpui/` sont des sous-modules qui pointent vers les forks `atinseau/zed` et `atinseau/gpui`. Le remote `upstream` de chaque fork désigne `zed-industries` et sert seulement à récupérer l’amont. Après un commit dans un fork, le pousser vers `origin`, puis committer à la racine le nouveau commit du sous-module.

## Vérifications

- Charger `outillage/env.sh` avant toute commande Cargo.
- `zed/script/check-ios` compile les deux cibles iOS. `cargo check -p zed` et `./script/clippy` vérifient le bureau sur le Mac.
- Ce Mac n’a pas de compilateur croisé pour Linux et Windows. Le code compilé sur ces plateformes passe donc par du code commun testé sur le Mac, sinon il doit être vérifié sur ces plateformes.
