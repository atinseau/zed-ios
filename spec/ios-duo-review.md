# Tri des modifications de l’ancienne branche hors de `crates/zed_ios`

Ce document trie les changements de l’ancienne branche `ios/duo` (tag `archive/zed_ios`) faits hors de `crates/zed_ios`. Il couvre l’étape 0 de [cible-ios.md](cible-ios.md).

## Méthode

- L’inventaire vient de `git -C zed diff 07bdb60 archive/zed_ios -- . ':!crates/zed_ios' ':!Cargo.lock'`. Il couvre 49 fichiers, 3 600 lignes ajoutées et 619 supprimées.
- L’intention de chaque changement vient de `git log 07bdb60..archive/zed_ios -- <fichier>`. L’usage dans l’app parallèle a été vérifié par `git grep` sur `archive/zed_ios -- crates/zed_ios`. Chaque API publique ajoutée y est utilisée.
- Une reprise exige un défaut visible sur le bureau, reproduit par un test qui échoue sur `ios/target` (75db219) puis réussit avec la correction.

## Classes

| Classe | Sens | Traitement |
| --- | --- | --- |
| A | Correction générale, utile au bureau | Reprise dans la branche `ios/fixes`, un commit par correction |
| B | Code propre à `zed_ios` | Écarté |
| C | Contrainte iOS réelle de la vraie app | Non repris maintenant. L’étape de la spec et la façon de la traiter sont notées. |

## Résumé

| Classe | Changements |
| --- | --- |
| A | 3 corrections reprises, chacune avec un test |
| B | Toutes les API rendues publiques pour `zed_ios`, les actions déplacées dans `zed_actions`, les relais Python, Vim sans espace de travail, les aperçus intégrés et les tests de l’échange Duo |
| C | Saisie UIKit dans `editor`, cibles tactiles, zone visible avec le clavier, adaptations de compilation dans `client`, `fs` et `settings` |

## Reprises de la classe A

Branche `ios/fixes` du worktree `/Users/arthur/.codex/worktrees/ios-fixes/zed`, créée depuis `ios/target` à 75db219.

| Commit | Correction | Test |
| --- | --- | --- |
| `9cca866` | editor: Keep the final snippet tabstop after an adjacent placeholder | `test_snippet_final_tabstop_after_adjacent_placeholder` |
| `daf87f7` | editor: Redraw when signature help hides after an empty response | `test_signature_help_notifies_when_hidden_by_empty_response` |
| `2c9a26f` | tabular_data_preview: Keep focus while showing a parse error | `test_preview_keeps_focus_while_showing_parse_error` |

Les défauts corrigés sont les suivants.

1. Snippet `const ${1:name} = ${2:42}; $1$0`. Après la saisie dans `$1`, le dernier arrêt `$0` restait ancré avant le texte copié dans le miroir de `$1`. Tab sélectionnait `total` au lieu de placer le curseur après. L’ancre de début d’un dernier arrêt vide suit maintenant le texte inséré juste avant lui.
2. Aide à la signature. Quand le serveur répond sans signature, l’état était masqué sans `cx.notify()`. Le panneau restait affiché jusqu’au rendu suivant, par exemple au prochain clignotement du curseur. Il restait affiché plus longtemps quand le clignotement était désactivé.
3. Aperçu tabulaire en erreur d’analyse. Le message d’erreur remplaçait la table sans suivre le `FocusHandle` de l’élément. Le chemin de focus devenait vide et le panneau perdait le focus avec ses actions, par exemple fermer l’onglet au clavier. Seul `track_focus` est repris. Le `key_context("TableView")` de l’ancienne branche n’est pas repris, car les actions de `TableView` ne sont pas rendues dans l’état d’erreur.

## Tableau détaillé

| Fichier | Changement | Classe | Justification |
| --- | --- | --- | --- |
| `Cargo.toml` | `crates/zed_ios` ajouté aux membres | B | Sert seulement l’app parallèle. |
| `README.md` | Bandeau « Remove this line to confirm… » | B | Texte de modèle de PR ajouté par erreur. |
| `crates/agent/tests/duo_exchange.rs` | Test d’échange de conversations avec le Duo | B | Il inclut `crates/zed_ios/src/shared_thread.rs`. |
| `crates/agent_ui/src/agent_ui.rs` | 15 actions (défilement, recherche, revue Keep et Reject, `OpenAgentDiff`) déplacées vers `zed_actions::agent` | B | Permet à `zed_ios` de déclencher ces actions sans dépendre d’`agent_ui`. La vraie app utilise `agent_ui` directement. |
| `crates/agent_ui/src/conversation_view/thread_search_bar.rs` | 3 actions de recherche déplacées vers `zed_actions::agent` | B | Même raison. |
| `crates/client/Cargo.toml` | `objc2-foundation` aussi pour iOS | C | Étape 1. `os_version` lit `NSProcessInfo`, disponible sur iOS. À reprendre tel quel quand `client` compilera pour iOS. |
| `crates/client/src/telemetry.rs` | `os_name` vaut « iOS » et `os_version` suit la branche macOS | C | Étape 1. Même forme que les autres plateformes, avec `cfg(target_os = "ios")`. |
| `crates/debugger_ui/src/debugger_ui.rs` | 13 actions déplacées vers `zed_actions::debugger` | B | Servait le relais LLDB de `zed_ios`. Sur iOS, le débogage passera par `remote_server`. |
| `crates/editor/src/bookmarks.rs`, `element/header.rs` | `StandaloneBookmarks` et `ExcerptTitles` | B | Signets et titres pour un éditeur sans `Project` ni espace de travail. |
| `crates/editor/src/clipboard.rs` | Dépli des sélections repliées avant copier, couper et coller | C | Étape 2. Activé seulement par la saisie UIKit. À reprendre avec `input.rs`. |
| `crates/editor/src/clipboard.rs`, `input.rs` | `edit_with_carets` garde les curseurs séparés entre remplacements adjacents | C | Étape 2. Le comportement ne change que pour la saisie iOS. À reprendre avec `input.rs`. |
| `crates/editor/src/code_actions.rs` | Actions de code à la demande par un fournisseur sans `Project` | B | Sert le relais LSP Python. La vraie app obtient les actions par `project` et `remote_server`. |
| `crates/editor/src/code_context_menus.rs` | Menus de complétion et d’actions à la largeur de l’éditeur, lignes de 44 points | C | Étape 2. Cibles tactiles et écran étroit. À faire sous `cfg(target_os = "ios")` dans le même fichier, sans le paramètre de largeur ajouté à `render`, en lisant la largeur depuis la disposition de l’éditeur. |
| `crates/editor/src/completions.rs` | `match_snippets` public | B | Snippets fournis par `zed_ios` sans `Project`. |
| `crates/editor/src/editor.rs` | Ancre du dernier arrêt de snippet vide après un espace réservé | A | Défaut du bureau reproduit. Reprise dans `9cca866`. |
| `crates/editor/src/editor.rs` | Champs `paired_hints`, `pending_code_actions`, `signature_help_provider`, `BlameWidth`, `in_snippet`, contexte `signature_help_visible` | B | Support des fournisseurs et du blame propres à `zed_ios`. |
| `crates/editor/src/editor.rs` | Contraste relevé des indices en ligne sur iOS | B | Choix visuel sans contrainte iOS identifiée. Le thème s’applique comme sur le bureau. |
| `crates/editor/src/editor_tests.rs` | 14 tests `test_ios_*` | C | Étape 2. Ils accompagnent `input.rs` et `clipboard.rs`. À reprendre avec eux. |
| `crates/editor/src/editor_tests.rs` | `test_duo_palette_reference` | B | Cas de référence pour `zed_ios`, déjà couverts par les tests existants du tri, des majuscules et de `SelectAllMatches`. |
| `crates/editor/src/editor_tests.rs` | `test_snippet_adjacent_final_stop` | A | Repris dans `9cca866` sous le nom `test_snippet_final_tabstop_after_adjacent_placeholder`. |
| `crates/editor/src/element.rs` | Rendu du blame détaché, déplacement du `prepaint` du blame en ligne | B | Blame fourni par le compagnon `zed-git`. La vraie app utilise `git_ui` et `project`. |
| `crates/editor/src/element.rs` | Popovers limités à la zone de texte, `available_above` mesuré depuis le haut de la zone visible | C | Étape 2. Clavier virtuel et zones réservées du Duo. Sur le bureau, l’origine de `viewport_bounds` vaut zéro, donc le calcul ne change rien. À faire en obtenant la zone visible (clavier et marges de sécurité) de `gpui_platform_ios` et en l’utilisant à la place de `window.viewport_size()`. |
| `crates/editor/src/element.rs` | Taille maximale de l’aide à la signature sur iOS | C | Étape 2. Écran étroit. À reprendre avec le rendu tactile de `signature_help.rs`. |
| `crates/editor/src/git.rs`, `git/blame.rs` | `set_buffer_blame`, `GitBlameKind::Detached`, `BufferBlameRenderer` | B | Blame fourni par l’hôte de `zed_ios`. |
| `crates/editor/src/inlays/inlay_hints.rs`, `inlays/paired_hints.rs` | Indices fournis par le relais Python | B | Relais `paired_lsp.py`. La vraie app passe par `remote_server`. |
| `crates/editor/src/input.rs` | Saisie UIKit avec composition IME à plusieurs curseurs, Backspace par graphème, plages UTF-16 absolues, Return dans un champ d’une ligne, curseur dans une paire de substitution, notifications aux services de texte, plage éditable bornée | C | Étape 2, ligne « Fenêtres et saisie ». La vraie app passe par le même `EntityInputHandler`. À reprendre en petits commits sous `cfg(target_os = "ios")` avec les tests `test_ios_*`, après vérification des API de saisie de `gpui_platform_ios` à la révision de GPUI utilisée (`text_input_configuration`, `text_input_editable_range`, `notify_text_input_changed`). |
| `crates/editor/src/input.rs` | `ios_modal_commands` garde le clavier en mode normal Vim et Helix | C | Étape 2. UIKit retire le clavier quand l’entrée est désactivée. À reprendre avec le reste de `input.rs`. |
| `crates/editor/src/signature_help.rs` | `cx.notify()` après masquage sur réponse vide | A | Défaut du bureau reproduit. Reprise dans `daf87f7`. |
| `crates/editor/src/signature_help.rs` | `SignatureHelpProvider`, accesseurs, annulation de la requête en attente quand un fournisseur existe | B | Fournisseur du relais. L’annulation sur Échap avant la réponse pourrait servir au bureau. Elle n’était active qu’avec un fournisseur et touche aussi le flux de l’aide automatique. Elle n’est pas reprise sans test qui montre le défaut. |
| `crates/editor/src/signature_help.rs` | Boutons de 44 points et bouton Fermer sur iOS | C | Étape 2. Cibles tactiles. À reprendre sous `cfg(target_os = "ios")` dans le même rendu. |
| `crates/fs/Cargo.toml`, `crates/fs/src/fs.rs` | `trash` exclu sur iOS, `cfg` étendus à iOS pour `renamex_np`, `F_GETPATH` et `MaybeUninit`, corbeille en erreur explicite | C | Étape 1. Les extensions de `cfg` peuvent être reprises telles quelles. Pour la corbeille, vérifier d’abord si `trash-rs` compile pour iOS. Sinon, utiliser `NSFileManager trashItemAtURL` quand le volume le permet, et une erreur explicite dans les autres cas. |
| `crates/image_viewer/src/image_viewer.rs`, `viewport.rs` | Calculs de zoom et de déplacement extraits dans un module public | B | Extraction pour la visionneuse de `zed_ios`. La garde ajoutée contre un zoom nul n’a pas de cas reproduit sur le bureau. |
| `crates/language/src/code_cells.rs`, `language.rs` | Découpage des cellules Jupytext déplacé de `repl` vers `language` | B | Permet à `zed_ios` de l’utiliser sans `repl`. |
| `crates/project/src/lsp_command.rs` | `InlayHint::from_paired_lsp` | B | Conversion des réponses du relais Python. |
| `crates/repl/src/repl_editor.rs` | Appel de `language::code_cells` | B | Suite du déplacement précédent. |
| `crates/repl/src/repl_sessions_ui.rs` | Actions REPL déplacées vers `zed_actions::repl` | B | Servait le REPL relayé de `zed_ios`. |
| `crates/settings/src/settings.rs` | Keymaps macOS sur iOS | C | Étape 2, raccourcis macOS. Sans ce `cfg`, iOS prend le keymap Linux. À reprendre tel quel. |
| `crates/settings/src/vscode_import.rs` | Plateforme « osx » sur iOS | C | Étape 1. Sans branche iOS, `platform` n’est pas défini et la crate ne compile pas pour iOS. À reprendre tel quel. |
| `crates/svg_preview/src/svg_preview_view.rs` | `for_buffer`, `Rasterizer`, `rendered` | B | Aperçu SVG sans espace de travail pour `zed_ios`. |
| `crates/tabular_data_preview/src/parser.rs`, `tabular_data_preview.rs` | `TabularFormat` public, `for_editor`, format explicite, accesseurs | B | Aperçu intégré à l’éditeur de `zed_ios`. |
| `crates/tabular_data_preview/src/parser.rs`, `table_view.rs` | Limites sur iOS (256 colonnes, 150 000 cellules, 300 000 séparateurs) avec messages en français | B | Limites sans mesure de mémoire sur l’iPhone. Une limite future devra venir d’une mesure. |
| `crates/tabular_data_preview/src/renderer/table_cell.rs`, `table_view.rs` | Sélection d’une cellule au toucher, largeur des colonnes, `selected_text`, `dimensions` | B | Upstream n’active la sélection qu’en debug. Sur iOS, GPUI transmet les touchers comme des évènements de souris, donc la vraie app suivra la sélection à la souris quand upstream l’activera. |
| `crates/tabular_data_preview/src/tabular_data_preview.rs` | `track_focus` sur le message d’erreur | A | Défaut du bureau reproduit. Reprise dans `2c9a26f`, sans `key_context`. |
| `crates/toolchain_selector/Cargo.toml`, `toolchain_selector.rs` | Actions déplacées vers `zed_actions::toolchain` | B | Servait la sélection d’environnements Python de `zed_ios`. |
| `crates/vim/src/ios.rs`, `ios_ex.rs` | Recherche, commandes Ex et substitutions sans pane | B | La vraie app a un `Workspace` et des panes, donc les chemins existants de `vim` s’appliquent. |
| `crates/vim/src/command.rs`, `helix.rs`, `normal/search.rs`, `normal/mark.rs`, `vim.rs` | Branches iOS quand `pane` ou `workspace` manque, marques locales `ios_marks`, `word_for_search` extrait, `command_palette_hooks::init` | B | Même raison. L’extraction de `word_for_search` et l’ordre des tests dans `set_mark` ne changent rien sur le bureau. |
| `crates/zed_actions/src/lib.rs` | Modules `agent`, `repl`, `toolchain` et `debugger` enrichis | B | Contrepartie des déplacements d’actions ci-dessus. |

## Points ouverts

- Les tests GPUI de `editor` et `tabular_data_preview` échouent avec `loading asset at path "fonts/lilex/Lilex-Regular.ttf"` quand le dossier cible est `artefacts/target-fixes`. `util::dev_repo_root` remonte depuis l’exécutable de test jusqu’au premier dossier qui contient `.git`. C’est le dépôt d’outillage `zed-ios`, qui n’a pas de dossier `assets`. Les tests ont été lancés par un lien symbolique `target` du worktree vers `artefacts/target-fixes`, depuis le dossier de la crate. Le dossier `target` est ignoré par Git dans le fork. Le même problème touchera tout dossier cible placé sous `artefacts`.
- Les classes C de l’étape 1 (`client`, `fs`, `settings`) sont de simples extensions de `cfg`. Elles pourront être reprises dès que la compilation de `crates/zed` pour iOS les atteint.
- La saisie UIKit de `input.rs` représente l’essentiel de la classe C. Elle dépend des API de saisie de `gpui_platform_ios` à la révision de GPUI utilisée par le fork, qui doivent être vérifiées avant la reprise.
