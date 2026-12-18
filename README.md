# Zed pour iOS · dossier de travail

Ce dossier sert à compiler l’application Zed (`crates/zed`) pour iOS, avec l’iPhone Duo comme appareil de référence. Le code source se trouve dans les forks de Zed et de GPUI. Ce dépôt Git contient l’outillage, les spécifications et, sous forme de sous-modules, la référence au commit de chaque fork.

## Arborescence

```text
zed-ios/
├── zed/          sous-module, fork atinseau/zed sur la branche ios/target, seul code source
├── gpui/         sous-module, fork atinseau/gpui sur la branche ios/native-views
├── outillage/    scripts de compilation, de simulateur et de signature
├── spec/         spécification de la cible iOS et matrice de parité
├── artefacts/    builds, captures, journaux et preuves, non suivis par Git
├── .cargo/       Cargo local
└── .rustup/      Rust 1.100.0 et cibles iOS
```

## Forks et amont

Ce dépôt ne contient pas le code de Zed ni celui de GPUI. Il enregistre seulement le commit de chaque fork. Les deux forks suivent l’amont avec deux remotes :

| Remote | Dépôt | Usage |
| --- | --- | --- |
| `upstream` | `zed-industries/zed`, `zed-industries/gpui` | Récupération seule, l’envoi est désactivé |
| `origin` | `atinseau/zed`, `atinseau/gpui` | Destination de `git push` |

Pour suivre l’amont, lancer `git fetch upstream` dans le fork, puis rebaser ou fusionner la branche iOS sur `upstream/main`. Après un commit dans `zed/` ou `gpui/`, le pousser vers le fork, puis committer ici le nouveau commit du sous-module. Un nouveau clone se prépare avec `git submodule update --init`.

Un correctif repris d’une pull request de l’amont encore en revue garde son auteur et cite la pull request dans son message. Au rebasage, si l’amont l’a fusionnée, on retire notre copie et on garde la sienne.

| Commit de `ios/target` | Pull request de l’amont | Objet |
| --- | --- | --- |
| `786df3d` | [zed#67345](https://github.com/zed-industries/zed/pull/67345) | La preview Markdown ne met en page que les blocs proches de la zone visible |
| `aa29963` | À proposer sur zed#67345 | Défilement vers un titre ou une position dans une preview qui vient de s’ouvrir |

## Environnement

Charger l’environnement avant toute commande Cargo.

```bash
source outillage/env.sh
```

Ce fichier définit `ROOT`, `ZED`, `ARTEFACTS` et les dossiers de Rust. Cargo compile dans `zed/target`, le dossier habituel de Zed, car Zed cherche ses ressources dans la racine Git au-dessus de ses exécutables. La première installation se fait avec `outillage/setup.sh`. Ce script installe Rust et les cibles iOS, vérifie `cmake` et crée le simulateur Duo principal.

## Scripts

| Script | Rôle |
| --- | --- |
| `outillage/env.sh` | Variables de compilation |
| `outillage/setup.sh` | Installation de Rust, des cibles iOS et du simulateur Duo |
| `outillage/cargo-ios.sh` | Commande Cargo sur le fork pour le simulateur ou l’appareil, par exemple `outillage/cargo-ios.sh check zed sim` |
| `outillage/test-gpui.sh` | Tests d’une crate de Zed sur le Mac, par exemple `outillage/test-gpui.sh editor` |
| `outillage/duo.sh` | Création des simulateurs Duo, installation d’une app et captures des écrans plié et déplié |
| `outillage/test-icon.sh` | Comparaison de l’icône iOS avec l’icône de Zed sur macOS |
| `outillage/test-archive-icon.sh` | Contrôle de l’icône d’une archive de simulateur sur un Duo temporaire |
| `outillage/sign-development.py` | Signature locale d’un IPA de développement, avec `uv run --managed-python` |

`outillage/duo.sh aide` liste les commandes du simulateur. La posture du Duo se choisit dans Device Hub. Les identifiants des simulateurs sont rangés dans `artefacts/simulateurs`.

## Spécifications

- [Cible iOS dans le code source de Zed](spec/cible-ios.md) décrit l’architecture, l’arborescence et les étapes.
- [Ergonomie tactile et accessibilité sur iPhone Duo](spec/ergonomie-tactile.md) traite les problèmes de la revue du 15 décembre 2026, par lots.
- [actions.csv](spec/actions.csv) relie les actions de Zed à leurs preuves.
- [Journal de l’application parallèle](spec/parite-zed_ios.md) garde l’historique de `crates/zed_ios`.

L’ancienne application `crates/zed_ios`, ses scripts et ses services d’appariement sont conservés par le tag `archive/zed_ios` de ce dépôt et du fork.
