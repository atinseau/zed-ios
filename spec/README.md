# Inventaire de parité

Ouvrir [Parite.html](Parite.html) directement dans un navigateur. Les tableaux, la recherche et les filtres fonctionnent hors ligne. Les liens du manuel supposent la présence du dépôt Zed voisin. Le [contrat produit](../SPEC.md) définit les exigences et le niveau de preuve. [actions.csv](actions.csv) contient une ligne par identifiant de l’union des trois registres. Le champ `focus_texte` signale un gestionnaire annoncé par GPUI sur un onglet texte de test.

Le contrôle de `agent::OpenAddContextMenu` comprend aussi les extraits de diagnostics. Relancer `./agent-diagnostics-test.sh` sur un Duo QA après compilation et inclure les lignes `ZED_AGENT_DIAGNOSTICS_` du résultat dans le journal de validation. Ce scénario enrichit une action existante sans augmenter le nombre d’actions enregistrées.

Les mentions de fils s’appuient aussi sur `agent::OpenAddContextMenu`. Exécuter `./thread-mention-test.sh` sur le Duo QA. Le test utilise un modèle HTTP de boucle locale. Il lit la consigne officielle dans le dépôt Zed et compare chaque échange aux données envoyées par le simulateur. Inclure les marqueurs `ZED_THREAD_MENTION_` des trois modes dans le journal.

Le scénario `./new-thread-test.sh` contrôle les trois commandes de création d’un fil et l’état des deux conversations SQLite. Inclure les marqueurs `ZED_NEW_THREAD_UI_OK` et `ZED_NEW_THREAD_OK` en local, sur Mac et en SFTP. Le modèle de test vérifie les échanges en boucle locale.

Tester les signets avec `./bookmarks-test.sh`. Le parcours vérifie les huit commandes de la palette et les actions GPUI, le filtre accentué, la navigation circulaire, le cas de deux curseurs, le déplacement d’une ancre dans un brouillon et le saut vers un fichier fermé. Les marqueurs `ZED_BOOKMARKS_OK` et `ZED_BOOKMARKS_DISK_OK` sont tous deux requis en local, sur Ce Mac et sur SFTP. Le second contrôle le contenu des deux fichiers sources. La persistance des repères est vérifiée séparément dans le processus iOS en relisant les réglages.

Tester la hiérarchie avec `./call-hierarchy-test.sh`. Les marqueurs `ZED_CALLS_OK` et `ZED_CALLS_DISK_OK` vérifient neuf requêtes du Mac, aucune en local et sur SFTP, et les originaux dans chacun des trois projets.

Tester le plan du fichier avec `./outline-panel-test.sh`. Vérifier `ZED_OUTLINE_OK` et `ZED_OUTLINE_DISK_OK` en local, via le compagnon Mac et sur SFTP. Le scénario vérifie le suivi du curseur, les replis, le filtre et l’épingle dans deux onglets puis relit les deux originaux.

Tester les réglages de raisonnement avec `./agent-thinking-test.sh`. Le serveur local enregistre les requêtes avant et après redémarrage. Vérifier `ZED_THINKING_OK`, `ZED_THINKING_RESUME_OK` et `ZED_THINKING_WIRE_OK` en local, via le compagnon Mac et sur SFTP.

Tester le passage de Git à l’Agent avec `./branch-review-test.sh`. Le serveur local compare le message reçu à `git diff --merge-base main --` et vérifie l’absence des brouillons et des données du fil précédent. Vérifier `ZED_BRANCH_REVIEW_OK` et `ZED_BRANCH_WIRE_OK` en local et via le compagnon Mac, puis `ZED_BRANCH_REVIEW_BLOCKED` pour SFTP seul.

Tester l’ouverture depuis Fichiers avec `./entry-open-test.sh`. Pour chaque projet (local, Mac et SFTP), conserver les lignes `ZED_TREE_OPEN_OK`, `ZED_TREE_OPEN_DISK_OK` et les deux mesures `ZED_ENTRY_PAIR_OK` (droite et bas). Le contrôle attend des dimensions stables avec le clavier masqué et compare le contenu des 60 fichiers d’origine.

Le sélecteur d’onglets se teste avec `./tab-switcher-test.sh` sur le Duo QA. Conserver les lignes `ZED_SWITCH_OK` et `ZED_SWITCH_DISK_OK` pour les trois types de projet. Le simulateur envoie les commandes UIKit et appelle la méthode de validation au relâchement. La transmission de l’événement physique reste à vérifier avec un clavier externe.

## Lire les parcours

Dans **Parcours**, le filtre d’état distingue les familles partielles, celles à porter et celles à vérifier. Combinez-le avec le lot et la recherche. Les exemples décrivent les essais réalisés, puis les écarts encore ouverts. **Critères de parité** affiche le contrat complet, la preuve attendue et l’état initial. Les états courants proviennent de la section 4.1 de la spécification. Mettre les deux tableaux à jour dans le même ordre lorsque les familles changent.

Dans **Actions**, le filtre **Essais Duo documentés** recherche les commandes de la section 4.2. Les champs `geste_duo`, `observation_duo` et `preuve_duo` du CSV décrivent le test effectué sur le simulateur. La colonne des touches indicatives décrit les références du bureau. Pour rapprocher les fiches des profils testés, exécuter successivement `./entry-rename-test.sh > arbre.log`, `./markdown-test.sh > apercu.log`, `./image-test.sh > images.log`, `./data-preview-test.sh > donnees.log`, `./signature-test.sh > signatures.log`, `./code-action-test.sh > corrections.log`, `./inlay-test.sh > indices.log`, `./format-test.sh > formatage.log`, `./modal-test.sh > modes.log`, `./ex-test.sh > ex.log`, `./prediction-test.sh > pred.log` (avec `./agent-local.sh` actif pour Qwen), `./merge-test.sh > fusion.log`, `./task-test.sh > taches.log`, `./debug-test.sh > debug.log`, `./toolchain-test.sh > env.log`, `./repl-test.sh > repl.log`, `./notebook-test.sh > notebooks.log`, `./profiles-test.sh > profils.log`, `./agent-diff-test.sh > revue.log`, `./deferred-review-test.sh > reprise.log`, `./thread-search-test.sh > fil.log`, `./tool-cards-test.sh > outils.log`, `./saved-tools-test.sh > copies.log`, `./thread-markdown-test.sh > transcription.log`, `./agent-queue-test.sh > file.log` et `./agent-context-test.sh > contexte.log` puis `./market-update-test.sh > extensions.log` et `./market-update-test.sh --versions > versions.log`. Regrouper les preuves avec `cat arbre.log apercu.log images.log donnees.log signatures.log corrections.log indices.log formatage.log modes.log ex.log pred.log fusion.log taches.log debug.log env.log repl.log notebooks.log profils.log revue.log reprise.log fil.log outils.log copies.log transcription.log file.log contexte.log extensions.log versions.log > duo.log`. Ajouter les résultats TOML avec `./toml-test.sh >> duo.log`. Pour les commandes Git, lancer `./smoke.sh qa.id` puis `grep -E '^ZED_GIT_(COMPARE|DOCUMENTS|FILE|MODIFIED_READ)_OK local ' "logs/test-$(cat qa.id).log" >> duo.log`. Ces tests tactiles utilisent des dépôts locaux isolés. Lancer `./thread-exchange-test.sh >> duo.log` pour produire le fil de départ avec le crate agent de Zed Desktop puis relire les exports du simulateur avec le même crate. Lancer `./document-selectors-test.sh >> duo.log` pour les sélecteurs de langage et de fins de ligne ainsi que le conflit provoqué par une écriture externe. Lancer `./git-tabs-test.sh >> duo.log` avec le compagnon Mac recompilé pour vérifier les onglets, les diffs du même chemin, le choix de base et les références Git. Exécuter `./project-diagnostics-test.sh >> duo.log` pour les trois commandes du panneau de diagnostics. Le test exige les trois analyseurs du Mac et vérifie aussi la conservation des originaux. Exécuter `./git-stash-test.sh >> duo.log` pour les treize commandes de stash. Git contrôle le retour à l’état initial du dépôt, de la pile, de l’index partiel et des fichiers. Exécuter `./git-graph-test.sh >> duo.log` pour les huit commandes du graphe, avec comparaison du commit ciblé à Git et vérification de l’index. Lancer `./git-review-test.sh >> duo.log` pour la lecture de 35 fichiers et le retour au brouillon. Les quatre commandes de déplacement exigent aussi les preuves dans l’arbre. Exécuter `./git-listing-test.sh >> duo.log` pour vérifier le tri, les groupes, le parcours de l’arbre et la préservation de l’index. Ajouter `./git-panel-test.sh >> duo.log` pour les parcours depuis un espace sans onglet sur les trois profils. Sur l’écran intérieur, préciser `ZED_DUO_DISPLAY` avec son numéro obtenu par `xcrun simctl io "$(cat qa.id)" enumerate`. Pour la lecture groupée avec le Mac jumelé, exécuter `uv run --managed-python --python .venv/bin/python python test_git_sync.py` puis ajouter `grep '^ZED_GIT_MODIFIED_READ_OK SSH ' "logs/test-$(cat qa.id).log" >> duo.log`. Le test séparé `test_mac_login.Tests.test_git_comparison_over_ssh` vérifie les comparaisons HEAD et branche par défaut sur le compagnon Mac par SSH. Pour les captures de la file sur le Duo déplié, choisir le numéro de l’écran intérieur avec `xcrun simctl io "$(cat qa.id)" enumerate` et exécuter par exemple `ZED_DUO_DISPLAY=3 ./agent-queue-test.sh`. La valeur par défaut est 1 pour l’écran extérieur. Passer `duo.log` ou le fichier `verification.txt` de la livraison à `node spec/test-dom.cjs`. Pour les signatures, corrections, indices et opérations de formatage, le profil Ce Mac exerce le serveur de langage. Le local et le SFTP simple contrôlent que le serveur ne reçoit rien. Un refus attendu, par exemple pour la corbeille en SFTP, vérifie le comportement décrit sans prouver une prise en charge complète.

Le contrôle des extensions comprend également [le parcours TOML](../toml-test.sh) sur deux lancements du Duo QA. Le premier installe l’extension officielle depuis le catalogue et exerce les commandes du menu. Le second contrôle la restauration depuis le cache et le retrait sur un fichier ouvert. Fournir les trois noms de fichiers PNG en arguments pour conserver les captures d’installation, de formatage et de diagnostic.

## Origine et reproduction

Depuis la racine du port, utiliser les outils de `setup.sh` et le checkout correspondant. Le relevé du bureau installé suppose Zed 1.32.0. Si la référence change, mettre à jour les versions du générateur, les libellés, les contrôles de taille et la spécification après examen des écarts. La version du Mac est figée dans le rapport livré.

```bash
set -e
source ./env.sh
source ./qa-device.sh
scratch=$(mktemp -d)
mkdir "$scratch/profile"
HOME="$scratch/profile" /Applications/Zed.app/Contents/MacOS/zed --dump-all-actions >"$scratch/mac.json"
(cd zed && cargo build --locked -p zed --bin zed)
HOME="$scratch/profile" "$CARGO_TARGET_DIR/debug/zed" --dump-all-actions >"$scratch/pinned.json"
./release.sh --locked
./package.sh
./qa.sh
data=$(xcrun simctl get_app_container "$(qa_device)" org.local.zed.ios data)
cp "$data/Library/Application Support/Zed/qa-actions.json" "$scratch/ios.json"
cp "$data/Library/Application Support/Zed/qa-focused.json" "$scratch/qa-focused.json"
uv run --managed-python --python .venv/bin/python python spec/inventory.py "$scratch"
npm install --ignore-scripts --no-save --prefix "$scratch" jsdom@27.0.1
NODE_PATH="$scratch/node_modules" node spec/test-dom.cjs
```

Le test du simulateur produit uniquement les noms d’actions enregistrées par GPUI. Il s’exécute sur un Duo QA distinct. Le script de génération ne lit ni le trousseau, ni les projets, ni les préférences personnelles. Les liaisons proviennent de `default-macos.json`, `specific-overrides-macos.json` et `vim.json` dans le checkout. Elles décrivent les contextes déclarés, sans résoudre les priorités, les profils personnalisés, les valeurs nulles et les dispositions physiques. Les schémas sont ceux de la version 1.34 si disponible, sinon ceux de la 1.32. Les références JSON internes nécessitent le champ `schema_definitions` du relevé correspondant.

La table tactile est dérivée de `view::COMMANDS` et `palette::GROUPS`. La génération exige que chaque commande associée soit enregistrée et annoncée dans le contexte du fichier texte de test. La présence d’une autre action dans une barre, une palette ou une adaptation du port exige une vérification dédiée. Les réglages reprennent chaque ligne « Setting » du manuel, avec son numéro de ligne. L’index documentaire suit les liens Markdown du sommaire de la 1.34. Ces sources ne couvrent pas les états conditionnels de tous les services et extensions tierces.

Pour rejouer la reprise, exécuter `./recovery-test.sh` après la fin des autres tests sur ce Duo QA. Ce contrôle redémarre le processus et crée des projets synthétiques dans le simulateur. Le scénario SSH de ce test emploie une identité fictive sans connexion. La suite `./qa.sh` exerce séparément le transfert SFTP avec un serveur de test.
