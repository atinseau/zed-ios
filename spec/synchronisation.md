# Suivre Zed et GPUI

Le dépôt racine enregistre un couple de commits. Les branches iOS permanentes suivent leurs homologues sur `origin`. Les branches `upstream/main` servent à récupérer les nouveautés. Dans GPUI, la cible de la fusion est toujours la révision que Zed demande dans son `Cargo.toml`.

## Examiner une mise à jour

Depuis la racine, avec Git disposant de `merge-tree --write-tree` et `uv` pour Python 3.11 ou plus récent, lancer les commandes suivantes selon le besoin. La commande charge elle-même `outillage/env.sh`.

| Commande | Effet |
| --- | --- |
| `outillage/upstream status` | Récupère les branches amont et indique versions, commits et branches candidates locales. |
| `outillage/upstream check` | Simule les deux fusions et liste les fichiers en conflit. Un rapport avec conflits est une simulation réussie. |
| `outillage/upstream sync --zed e3fce01cb7a8` | Prépare les deux fusions sur la révision choisie de Zed. Sans `--zed`, prend la tête de main au moment du lancement. |
| `outillage/upstream validate --zed e3fce01cb7a8` | Vérifie et teste le candidat déjà préparé. Quand il n’y en a qu’un, `--zed` est facultatif. |

Les trois premières commandes acceptent `--offline` pour réutiliser les références locales. En ligne, elles créent le remote de lecture `upstream` s’il manque. Dans un clone peu profond, approfondir l’historique si Git ne trouve pas d’ancêtre commun. Un changement de lignée de GPUI ou un retour à une ancienne révision demande une revue.

Le rapport part des deux références enregistrées dans le commit racine courant. Les modifications locales, y compris les commits d’un fork qui ne sont pas encore référencés, restent dans le dossier initial. Il faut d’abord les publier et les référencer si elles doivent faire partie du candidat.

## Préparer puis valider

`sync` crée trois worktrees sur `codex/sync-<12 premiers caractères du commit Zed>` dans `artefacts/sync/<12 caractères>/`. Ces dossiers contiennent du travail Git. Les conserver pendant la revue. Une seconde tentative avec le même nom s’arrête sans écraser les fusions. La commande n’envoie rien sur GitHub.

1. Examiner chaque `git status` dans les sous-dossiers `gpui` et `zed` du candidat. Git peut réutiliser les résolutions mémorisées par `rerere`. Il laisse leur indexation au développeur. Un fork déjà à jour ne demande aucun commit.
2. Résoudre chaque conflit dans le composant concerné. Relire le [registre des modifications](patches.md). Conserver le même `rev` sur toutes les dépendances GPUI de Zed, y compris `gpui_platform_ios`. Vérifier les chemins régénérés dans `.cargo/config.toml`.
3. Dans chaque fork, ajouter les fichiers résolus explicitement. Contrôler `git diff --cached --check` et `git diff --cached`, puis terminer la fusion avec `git commit`. Les nouvelles révisions Git de GPUI doivent figurer dans le `Cargo.lock` committé. Les suppressions de `source` et les dépendances dues à la substitution locale restent hors du commit.
4. Depuis la racine initiale, exécuter `outillage/upstream validate`. Pour reprendre une étape, sélectionner `--only sources`, `--only gpui`, `--only build`, `--only native` ou `--only duo`. Dans un clone indépendant de la branche candidate, utiliser `--here --zed <commit amont>` après initialisation des sous-modules et de la chaîne Rust.
5. Contrôler sur le Duo les quatre postures, les menus natifs, VoiceOver, la saisie et le terminal SSH. Conserver les preuves dans `artefacts/`. Le lancement automatique vérifie le processus et capture l’écran extérieur. Les postures se choisissent dans Device Hub.

La validation complète combine contrôle des sources et des ascendances, tests de GPUI sur Mac, vérification des deux cibles iOS, vérification macOS, Clippy, test du clavier du terminal, construction de Zed.app pour le simulateur et tests UIKit sur un Duo QA propre au candidat. Le candidat utilise les outils Rust du dossier initial et ses propres dossiers `target`. Pour limiter la charge, définir par exemple `CARGO_BUILD_JOBS=8`. Les tests Git de l’outil fonctionnent hors ligne avec `uv run --managed-python python -B outillage/test_upstream.py`.

## Publier après revue

Pousser les branches candidates des deux forks vers leurs `origin`. Dans le worktree racine du candidat, indexer uniquement les références `zed`, `gpui` et la configuration `.cargo/config.toml`, vérifier les SHA et committer. Pousser cette branche racine pour la revue. Les trois branches permanentes restent disponibles tout au long des essais.

Après accord, vérifier que les trois branches permanentes sont encore ancêtres des commits testés. Si l’une a avancé indépendamment, intégrer ses modifications et relancer la validation. Avancer par fast-forward les forks sur `origin/ios/native-views` et `origin/ios/target`, puis le dépôt racine sur `origin/ios/duo`. Un push refusé arrête la publication. Ne jamais forcer ni écraser un tag. Poser un tag annoté `ios-v<version Zed>-<numéro>` sur le commit racine accepté.

## Retrouver la première version

Pour vérifier l’ancienne version sans toucher au travail courant, cloner le tag dans un nouveau dossier depuis le répertoire parent.

```bash
git clone --branch ios-v1.34.0-1 --recurse-submodules git@github.com:atinseau/zed-ios.git zed-ios-1.34
cd zed-ios-1.34
outillage/setup.sh
source outillage/env.sh
cd zed
script/check-ios
```

Le tag enregistre le code et les chemins de GPUI. Il ne contient ni certificats, ni outils téléchargés, ni IPA. Pour rétablir un couple antérieur dans la branche stable, créer un nouveau commit racine reprenant les deux références et la configuration du tag, puis refaire les contrôles.
