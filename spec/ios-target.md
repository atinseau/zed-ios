# Cible iOS dans le code source de Zed

Cette spécification remplace l’application parallèle `crates/zed_ios` par une compilation de l’application Zed elle-même pour iOS, avec l’iPhone Duo comme appareil de référence. Chaque écart avec Zed Desktop doit découler d’une contrainte d’iOS identifiée. Sinon, le code commun de Zed s’applique.

## 1. Constat au 14 décembre 2026

| Élément | Mesure |
| --- | --- |
| Base | Zed 1.34.0, commit `07bdb60`, branche `ios/duo` |
| Changements | 253 fichiers, 97 749 lignes ajoutées |
| `crates/zed_ios` | 189 fichiers Rust, 91 068 lignes, dont 52 scénarios de test |
| Crates partagées modifiées | 63 fichiers dans `editor`, `vim`, `language`, `project`, `repl`, `image_viewer`, `agent_ui` et d’autres |
| Outillage hors du dépôt Zed | 150 scripts shell et Python à la racine de `zed-ios`, dont des services d’appariement sur le Mac |

`crates/zed_ios` réutilise `editor`, `project`, `language`, `git`, `search` et `vim`. En revanche, il possède son propre espace de travail (`struct Workspace` dans `ios.rs`), ses panneaux, son Agent, son accès distant et son moteur d’extensions. L’application de bureau, `crates/zed`, n’est jamais compilée pour iOS.

GPUI prend déjà en charge iOS. `gpui_platform::current_platform` choisit `gpui_platform_ios` quand `target_os = "ios"`, et ce code vient du dépôt `zed-industries/gpui` (révision `66c3bc7`). Le point d’entrée de bureau, `build_application` dans `crates/zed/src/main.rs`, passe déjà par cette fonction.

### 1.1 Contournements à supprimer

| Domaine | Implémentation actuelle | Composant de Zed | Contrainte iOS réelle |
| --- | --- | --- | --- |
| Interface | `ios.rs`, `view.rs` et une vingtaine de vues | `workspace`, docks et panneaux | Aucune. Le Duo demande seulement une disposition adaptée. |
| Code distant | SFTP et services Python sur le Mac (`paired_lsp.py`, `paired_tasks.py`, `paired_debug.py`, `paired_repl.py`, `paired_toolchains.py`, `mac_login.py`), compagnon `zed-git` | `remote` côté client, `remote_server` sur l’hôte | Pas de binaire `ssh` et pas de processus enfant sur iOS. Le transport doit tourner dans l’app. |
| Serveurs de langage | Relais Python pour « Ce Mac » | `project` via `remote_server` | Pas de processus local. Les serveurs tournent sur l’hôte. |
| Symboles du projet | Index Tree-sitter dans `symbols.rs` | `Project::symbols` | Aucune, avec `remote_server`. |
| Agent | Client compatible OpenAI dans `agent*.rs` | `agent`, `agent_ui`, `acp_thread`, `language_models` | Les agents externes ACP lancent un processus. Ils doivent tourner sur l’hôte. |
| Git local | `git2` et vues Git maison | `git`, `git_ui` | Pas de binaire `git` sur iOS. |
| Extensions | Interpréteur `wasmi` dans `extension_wasm.rs` | `extension_host` avec wasmtime | Pas de compilation à la volée. wasmtime 48 dispose de l’interpréteur Pulley. |
| Terminal | Absent | `terminal`, `terminal_view` | Pas de PTY local. Le shell doit tourner sur l’hôte. |
| Comptes et collaboration | Absents | `client`, `collab_ui`, `call` | La connexion de bureau ouvre un serveur HTTP local pour le retour du navigateur. |
| Icône | Image macOS recadrée par `package.sh`, hors du dépôt Zed | `crates/zed/resources` | Format de catalogue iOS uniquement. |

### 1.2 Premier essai de compilation de `crates/zed` pour iOS

`cargo check --keep-going -p zed --target aarch64-apple-ios` a vérifié 658 crates avant de s’arrêter sur quatre blocages. Les crates qui en dépendent n’ont pas encore été vérifiées.

| Blocage | Origine | Traitement |
| --- | --- | --- |
| `gpui` · type `PlatformScreenCaptureFrame` absent | Fonction `screen-capture` activée par l’app pour les appels | Désactiver `screen-capture` sur iOS jusqu’à l’existence d’une capture iOS dans GPUI. |
| `wasmtime-c-api-impl` · `cmake` introuvable | Fonction `wasm` de Tree-sitter, utilisée par `grammars`, `languages` et `edit_prediction_context` | Installer `cmake` dans l’environnement de compilation puis vérifier la compilation de wasmtime pour iOS avec Pulley. |
| `minidump-writer` · 11 erreurs | `crashes` | Exclure `crashes` sur iOS. Les rapports de plantage passent par MetricKit. |
| `crash-handler` · 1 erreur | `crashes` | Même traitement. |

## 2. Principes

1. **Une seule application.** `crates/zed` compile pour `aarch64-apple-ios` et `aarch64-apple-ios-sim`. Les différences passent par `cfg(target_os = "ios")`, aux mêmes endroits que macOS, Linux et Windows. Les sections `[target.'cfg(...)'.dependencies]` de `crates/zed/Cargo.toml` et le module `zed` en donnent déjà le modèle.
2. **Composants de Zed d’abord.** Une crate de Zed est compilée telle quelle. Une modification ne passe dans une crate partagée que si elle sert aussi le bureau ou concerne une contrainte iOS du tableau 1.1.
3. **L’hôte exécute les processus.** Serveurs de langage, Git en ligne de commande, tâches, débogueurs, terminaux et agents externes tournent sur l’hôte distant via `remote_server`. Sur iOS, un projet local garde l’édition, la recherche, Git par `git2`, l’Agent avec un fournisseur en ligne et les extensions WebAssembly.
4. **Le Duo est une disposition.** Les postures du Duo choisissent l’emplacement des docks de `workspace`. Le rail du Duo affiche les boutons de panneau de `workspace`, comme la barre d’état du bureau.
5. **Mêmes tests.** Un comportement partagé est vérifié par les tests GPUI existants sur le Mac, puis sur le simulateur avec la même commande.

## 3. Architecture cible

| Composant | Bureau | iOS | Travail |
| --- | --- | --- | --- |
| Point d’entrée | `crates/zed/src/main.rs` | Même fichier. `gpui_platform_ios` gère `UIApplication`, les scènes et les fenêtres. | Exclure de `main.rs` l’instance unique, la CLI, les mises à jour et l’installation de la commande `zed`. |
| Fenêtres et saisie | AppKit | `gpui_platform_ios`, saisie UIKit et clavier matériel | Vérifier les gestes tactiles, le menu contextuel par appui long et l’IME dans `editor`. |
| Espace de travail | `workspace` | Même code. Disposition Duo dans `crates/zed/src/zed/ios/layout.rs`. | Associer les postures aux docks gauche, droit et bas, et masquer un dock quand la largeur utile ne suffit pas. |
| Fichiers | `fs::RealFs` | `RealFs` dans le bac à sable, dossier « Projets » de l’app, sélecteur de documents avec signets d’accès | Ajouter le sélecteur de dossiers et la conservation des signets dans `crates/zed/src/zed/ios/documents.rs`. |
| Code distant | `remote::transport::ssh` lance le binaire `ssh` | Nouveau transport `remote::transport::russh` dans le processus de l’app | Implémenter `RemoteConnection` avec `russh` pour lancer le proxy `remote_server`, envoyer des fichiers, transférer des ports, vérifier les empreintes d’hôte et lire les clés du trousseau. |
| Binaire `remote_server` | Téléchargé pour la version du client | Téléchargé par l’app via `download_server_binary_locally` puis envoyé à l’hôte | Publier les binaires `remote_server` de la branche pour macOS et Linux, à la même version que l’app. |
| Langage, Git distant, tâches, débogage, recherche, symboles | `project` en local ou via `remote_server` | Via `remote_server` | Aucun changement attendu. Retirer les relais Python. |
| Git local | Binaire `git` et `git2` | `git2` seul | Ajouter une implémentation de `GitRepository` sans binaire, limitée aux opérations proposées par `git_ui` en local. |
| Terminal | `alacritty_terminal` et PTY local, commande `ssh` pour un projet distant | `alacritty_terminal` alimenté par un canal SSH avec PTY distant | Ajouter dans `terminal` un mode où l’entrée et la sortie passent par un canal fourni par le transport. |
| Extensions | `extension_host` avec wasmtime et Cranelift | `extension_host` avec wasmtime et Pulley | Activer la fonction `pulley` et la cible `pulley64` sur iOS. Les serveurs de langage d’une extension tournent sur l’hôte. |
| Agent | `agent`, `agent_ui`, `language_models`, `agent_servers` | Mêmes crates | Les outils terminal et les agents ACP passent par `remote_server`. Sans hôte, l’Agent n’a que les outils de fichiers. |
| Compte Zed et collaboration | `client` avec retour du navigateur sur un serveur HTTP local | `ASWebAuthenticationSession` et schéma d’URL `zed://` | Ajouter le mode de connexion iOS dans `client`. Laisser les appels de côté tant que `screen-capture` et LiveKit ne sont pas validés sur iOS. |
| Rapports de plantage et mises à jour | `crashes`, `auto_update` | MetricKit, mises à jour par TestFlight puis l’App Store | Exclure ces crates sur iOS. |
| Ressources | `crates/zed/resources` | `crates/zed/resources/ios` | Déplacer `Info.plist`, les droits et la génération de l’icône. |

## 4. Arborescence cible

### 4.1 Dépôt Zed

```text
zed/
├── crates/
│   ├── zed/
│   │   ├── Cargo.toml                 sections [target.'cfg(target_os = "ios")'.*]
│   │   ├── resources/ios/             Info.plist, droits, catalogue d’icônes
│   │   └── src/zed/ios/               cycle de vie, disposition Duo, documents, schéma d’URL
│   ├── remote/src/transport/russh.rs  transport SSH dans le processus
│   ├── terminal/src/                  mode canal distant
│   ├── git/src/                       dépôt git2 sans binaire
│   ├── extension_host/src/            moteur Pulley sur iOS
│   └── client/src/                    connexion par ASWebAuthenticationSession
├── script/
│   ├── bundle-ios                     remplace package.sh
│   └── ios/                           simulateurs Duo et tests de bout en bout
└── docs/src/development/ios.md        compilation, signature, tests
```

Ce schéma reprend les conventions du dépôt. `script/bundle-mac` construit l’app de bureau, `docs/src/development` décrit chaque plateforme et les différences de plateforme restent dans les crates concernées. `crates/zed_ios` disparaît à la dernière étape.

### 4.2 Dossier de travail

```text
~/Documents/Devs/OpenSources/zed-ios/
├── zed/          fork de Zed, seul code source
├── outillage/    scripts actuels jusqu’à leur migration vers zed/script/ios
├── spec/         présente spécification et matrice de parité
└── artefacts/    builds, captures et preuves, non suivis par Git
```

Le projet est déplacé dans `~/Documents/Devs/OpenSources/zed-ios`. Les scripts gardent leur place actuelle jusqu’à l’étape 0. Les chaînes d’outils restent dans `.rustup` et `.cargo`. Le premier build après le déplacement recompile tout, car Cargo enregistre les chemins absolus.

## 5. Étapes

Chaque étape se termine par un build simulateur, un build appareil et une recette sur les quatre configurations du Duo.

| Étape | Contenu | Critère d’acceptation |
| --- | --- | --- |
| 0 · Organisation | Nouvelle branche `ios/target` depuis Zed à jour. Tri des 63 fichiers modifiés hors de `zed_ios` : les corrections générales sont reprises une à une, le code propre à `zed_ios` est écarté. Rangement du dossier de travail selon 4.2. | `script/check-ios` lance `cargo check -p zed` pour les deux cibles iOS. |
| 1 · Compilation | Traitement des blocages de 1.2, puis des crates découvertes ensuite. Exclusions par `cfg` listées dans `docs/src/development/ios.md`. | `cargo check -p zed --target aarch64-apple-ios` réussit sans `zed_ios`. |
| 2 · Lancement | `script/bundle-ios` produit `Zed.app`. Espace de travail réel, projet local, réglages, thèmes et raccourcis macOS. Disposition Duo par docks. | L’app s’ouvre dans les quatre postures. Les tests GPUI de `workspace`, `editor` et `project_panel` passent sur le Mac. |
| 3 · Distant | Transport `russh` et `remote_server` téléchargé puis envoyé à l’hôte. | Projet SSH sur un Mac et un conteneur Linux. Diagnostics, renommage, symboles du projet, recherche, Git et tâches identiques au bureau sur le même projet. |
| 4 · Terminal | Canal SSH avec PTY dans `terminal`. | Redimensionnement, Unicode, Ctrl+C, fermeture et reconnexion. |
| 5 · Agent | Panneau Agent de Zed, fournisseurs, outils via l’hôte, agents ACP sur l’hôte. | Les scénarios de l’Agent de bureau passent avec un modèle de test et un projet distant. |
| 6 · Extensions | wasmtime avec Pulley et catalogue d’extensions. | Installation, mise à jour et désinstallation d’un thème, d’une grammaire et d’une extension de serveur de langage utilisée sur l’hôte. |
| 7 · Git local | `GitRepository` sur `git2`. | Statut, diff, indexation, commit, branches et stash dans un projet de l’iPhone. |
| 8 · Compte | Connexion iOS dans `client`. | Connexion, déconnexion et prédictions de Zed. Appels hors périmètre. |
| 9 · Retrait | Suppression de `crates/zed_ios`, des services Python et de `zed-git`. Migration des tests restants vers `script/ios`. | La matrice de parité est rejouée et chaque écart restant cite une contrainte iOS. |

## 6. Tests

- Les tests GPUI de Zed restent la référence pour le comportement partagé. Ils tournent sur le Mac comme aujourd’hui.
- `script/ios` garde un petit nombre de parcours de bout en bout sur le simulateur Duo : lancement, disposition dans chaque posture, ouverture d’un projet SSH, terminal et Agent.
- La matrice `spec/actions.csv` relie les 1 411 actions de Zed à une preuve. Une action partagée est validée par le même scénario sur le bureau et sur iOS.
- L’icône est comparée à `crates/zed/resources/app-icon@2x.png` par `test-icon.sh`, qui sera déplacé dans `script/ios`.

## 7. Points à vérifier

- Compilation de wasmtime 48 pour iOS avec Pulley, et ses performances sur les grammaires et les extensions.
- Prise en charge des agents ACP sur un hôte distant dans la version de Zed retenue.
- Compatibilité de `russh` avec les algorithmes et les options d’hôte utilisés par `remote`, dont le transfert de ports.
- Publication des binaires `remote_server` de la branche, et vérification de la version côté client.
- LiveKit et WebRTC sur iOS pour les appels.
- Règles de l’App Store sur le téléchargement de `remote_server` vers un hôte. Le binaire n’est jamais exécuté sur l’iPhone.

## 8. Avancement au 14 décembre 2026, soir

Les étapes 0, 1 et 2 sont faites sur la branche `ios/target` du fork, créée depuis l’upstream `75db219`. Elle compte 35 commits locaux, sans push. L’ancienne branche `ios/duo` et l’outillage de `crates/zed_ios` restent disponibles par le tag `archive/zed_ios` dans les deux dépôts.

| Étape | État |
| --- | --- |
| 0 · Organisation | Dossier de travail rangé selon 4.2. Les 49 fichiers partagés de l’ancienne branche sont triés dans [tri-ios-duo.md](tri-ios-duo.md). Trois corrections générales sont reprises avec leurs tests. `script/check-ios` existe. |
| 1 · Compilation | `script/check-ios` réussit pour les deux cibles sans avertissement. Le blocage `screen-capture` a disparu avec l’upstream. Les exclusions et leurs contraintes sont listées dans `docs/src/development/ios.md`. |
| 2 · Lancement | `script/bundle-ios` produit `Zed.app` pour le simulateur et l’appareil. L’app ouvre le dossier `Documents` comme projet, avec le keymap macOS, les marges de sécurité et la restauration de session après réinstallation. Les docks se ferment quand l’éditeur aurait moins de 60 colonnes, puis reviennent quand la place le permet. Les sélecteurs et les modales tiennent dans l’écran plié. |

Vérifications sur le Mac après l’étape 2. `cargo check -p zed` et clippy passent sans avertissement sur l’hôte et sur `aarch64-apple-ios-sim`. Les tests des crates touchées passent. Linux et Windows ne peuvent pas être compilés depuis ce Mac faute de compilateur C croisé, avec les mêmes erreurs que l’upstream d’origine. Les changements de code pour ces plateformes sont additifs ou passent par du code commun testé sur le Mac.

Manques de GPUI constatés, à traiter dans le dépôt `zed-industries/gpui` et non dans Zed.

- `prompt_for_paths` et `prompt_for_new_path` renvoient une erreur. Il n’y a donc ni sélecteur de dossier ni boîte d’enregistrement.
- `Modifiers::secondary` vaut Ctrl sur iOS. Il faudrait ⌘ comme sur macOS.
- Une seule scène et une seule fenêtre.
- `reveal_path` et `open_with_system` ne font rien. Les actions correspondantes sont retirées sur iOS.

Prochaine étape. L’étape 3 (transport `russh` et `remote_server`) demande un hôte SSH de test et la publication des binaires `remote_server` de la branche.


### Étapes 3 et 6, 14 décembre 2026, nuit

La branche `ios/target` compte 50 commits.

| Étape | État |
| --- | --- |
| 3 · Distant | Transport `remote::transport::russh` dans le processus de l’app, utilisé sur iOS. Le bureau garde le binaire `ssh`, et les deux transports partagent la préparation de l’hôte. Le `remote_server` de la branche est compilé en local et embarqué dans la build dev par `script/bundle-ios`. Recette faite sur ce Mac via `outillage/hote-ssh.sh` (empreinte, diagnostics, définition, renommage, recherche, enregistrement, commit Git, reconnexion). |
| 6 · Extensions | wasmtime cible Pulley sur iOS pour les extensions et les grammaires, sans mémoire exécutable. Recette faite avec la boutique réelle (thème, thème d’icônes, grammaire, retour à une version antérieure puis mise à jour, désinstallation, serveur de langage d’une extension lancé sur l’hôte). |

Corrections apportées pendant ces étapes. L’éditeur fournit la longueur de son texte à GPUI, sans quoi aucune frappe n’arrivait sur iOS. Un appui long ouvre le menu contextuel de l’éditeur. Les modales rétrécissent à la largeur de la fenêtre. La barre d’état d’iOS suit le thème. Un projet local ne lance plus Prettier.

Restent à faire. Les terminaux, tâches, débogueurs et agents ACP d’un projet distant attendent l’étape 4. GPUI n’envoie aucun événement de touche sur iOS, donc ni raccourci, ni flèche, ni Échap. Les binaires `remote_server` pour Linux et la publication pour les canaux publiés ne sont pas faits. Le message de la boîte « Failed to connect over SSH » est coupé au lieu de revenir à la ligne.
