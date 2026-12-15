# Zed pour iOS · dossier de travail

Ce dossier sert à compiler l’application Zed (`crates/zed`) pour iOS, avec l’iPhone Duo comme appareil de référence. Le code source se trouve dans le fork de Zed. Ce dépôt Git contient l’outillage et les spécifications.

## Arborescence

```text
zed-ios/
├── zed/          fork de Zed sur la branche ios/target, seul code source
├── outillage/    scripts de compilation, de simulateur et de signature
├── spec/         spécification de la cible iOS et matrice de parité
├── artefacts/    builds, captures, journaux et preuves, non suivis par Git
├── .cargo/       Cargo local
└── .rustup/      Rust 1.100.0 et cibles iOS
```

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
