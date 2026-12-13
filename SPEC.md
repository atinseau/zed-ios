# Zed sur iPhone Duo • Spécification de parité

**Version 1 · 13 décembre 2026 · Projet local `ios/duo`**

## 1. Contrat produit

Sur le Duo je dois pouvoir reprendre un projet du Mac, comprendre une anomalie, demander une modification à un agent, comparer deux fichiers, tester, réviser les différences et livrer un commit sans perdre mon travail lorsque je replie le téléphone. Hors connexion, je dois pouvoir continuer sur les données locales et retrouver mes modifications.

**Référence fonctionnelle.** Le contrat reprend les fonctionnalités utilisateur, commandes, paramètres et comportements de Zed desktop, y compris les fonctions sans raccourci et celles offertes par des extensions. La référence du dépôt est Zed 1.34.0 issu de `07bdb60`. L’installation 1.32.0 du Mac sert également de référence de compatibilité. Le point de départ mobile est `57741c9` avec les scripts `8eedd7f`. Un changement d’amont produit un nouvel inventaire et une revue des écarts. Une commande supprimée en amont conserve sa décision de migration.

**Règle de parité.** Pour un même projet, une même version des outils, les mêmes accès et la même intention, comparer le résultat observable, le texte et les fichiers, la sélection, les erreurs, les effets de bord, les permissions et l’annulation. Le geste peut changer. Une simple présence au catalogue, une fonction de bibliothèque ou un bouton inactif ne valide rien. Les services qui nécessitent un compte, un abonnement ou une machine d’exécution restent dans le périmètre. Une limitation iOS doit déboucher sur un parcours équivalent vérifiable ou rester ouverte.

**Deux modes à maintenir.** Le projet local réside dans le conteneur de l’iPhone. Le projet distant appartient à l’hôte choisi. Le passage de l’un à l’autre ne doit ni déplacer des données sans accord, ni inventer un chemin local équivalent. Un appareil hors ligne affiche les fonctions encore disponibles, l’origine des données et ce qu’il reste à synchroniser.

## 2. Scénarios de référence

1. **Interruption sur le trajet.** Modifier deux fichiers dont un avec emoji et retours CRLF. Fermer brutalement le processus après confirmation du point de reprise. Changer un original depuis le Mac. Rouvrir sans réseau. Les deux brouillons doivent être récupérables. Le fichier distant modifié reste intact. L’utilisateur choisit de comparer, fusionner, conserver une copie ou abandonner.
2. **Correction à distance.** Sélectionner un profil Mac depuis un téléphone distinct. Ouvrir un dépôt choisi par le propriétaire. Rechercher une référence globale, renommer un symbole et examiner les diagnostics entre deux fichiers. Débrancher le réseau, reconnecter, relancer le test en échec et ouvrir la ligne du diagnostic.
3. **Agent et Git.** Partir d’un fichier déjà partiellement indexé. Demander à l’agent une modification sur trois fichiers. Interdire une commande, approuver une autre, interrompre et reprendre le fil. Accepter un bloc et refuser le second. Préserver les lignes indexées avant la session. Vérifier le commit puis la synchronisation dans une forge de test isolée.
4. **Duo sans clavier matériel.** Refaire les trois scénarios uniquement au toucher. Tourner et replier pendant la composition de texte, le transfert, un diff et une demande de permission. Aucun appui ne doit changer de cible. Refaire avec VoiceOver puis un clavier physique français et américain.
5. **Travail local.** Créer un projet sans Mac, importer un dossier autorisé, éditer, exécuter les outils compatibles, changer de thème, lancer Git et exporter une copie. Aucun appel vers un fournisseur ni envoi de code tant qu’une telle fonction n’est pas demandée.

## 3. Interaction propre au Duo

| Situation | Surface principale | Accès et comportement |
| --- | --- | --- |
| Plié, portrait | Un document ou un panneau plein écran | Rail sur la bande dégagée si les cibles tiennent, sinon ☰. Éditeur rend sélection, défilement et clavier. |
| Plié, paysage | Code prioritaire et barre compacte | Menu horizontal à la demande. Le clavier ne recouvre ni la ligne active ni la décision à prendre. |
| Déplié, portrait | Code et panneau adaptable | Deux zones superposées si le côte-à-côte réduit trop la largeur. Séparateur ajustable. Préserver la zone active lors du repli. |
| Déplié, paysage | Groupes d’éditeurs, diff ou code avec panneaux | Arborescence ou Git à gauche, Agent à droite si la place suffit. Console en bas sur demande. Panneaux repliables indépendamment. |
| Position intermédiaire, clavier ou fenêtre réduite | Décision selon les dimensions utiles mesurées | Respecter les zones système, la charnière et les insets UIKit. Revenir au panneau unique avant tout chevauchement. |

- L’en-tête porte le document, la recherche et la sauvegarde. La navigation change de panneau. Le menu du fichier donne accès aux outils du langage. Actions recherche toutes les commandes pertinentes par nom, alias et raccourci. Une commande n’occupe qu’une place permanente.
- L’interface existante utilise 650 points utiles pour ouvrir la barre latérale. Pour chaque évolution, mesurer les largeurs minimales des contenus, la taille du texte et le clavier. Tester les seuils à une unité de part et d’autre. Les cibles tactiles visent au moins 44 points, avec nom accessible, état, contraste et ordre de focus.
- Une rotation conserve l’identifiant du projet, le document, la version du buffer, les sélections multiples, le curseur, le défilement, les panneaux, les filtres et les opérations en cours. Aucun envoi, commit, abandon ni confirmation par simple changement de posture.
- Toute commande longue affiche progression, possibilité d’arrêt lorsque disponible, résultat, raison d’échec et reprise sûre. Une réponse tardive cible le document et la révision d’origine.

## 4. Matrice d’acceptation

Les états décrivent le **point de départ**. « Partiel » indique un parcours mobile identifiable. « À porter » indique une fonction à intégrer. « À vérifier » réclame une preuve supplémentaire. Les lots fixent l’ordre de réalisation, sans exclure les suivants. Chaque ligne doit être déclinée en cas nominal, erreur et interruption. Les tests de la section 2 s’ajoutent aux preuves ci-dessous.

| ID | Lot | Parcours | Départ | Exigence de parité | Preuve minimale |
| --- | --- | --- | --- | --- | --- |
| REC | 0 | Brouillons et reprise | Partiel | Journal privé versionné local et distant, sauvegarde automatique configurable, restauration des onglets et de leur état, détection des conflits, copies de secours. | Interrompre avant et après sauvegarde, puis pendant la reprise. Comparer les octets, les versions et les effets d’un abandon explicite. |
| DOC | 0 | Intégrité des documents | Partiel | Écritures atomiques, permissions et attributs, verrouillage, détection des changements externes, versions, encodages, BOM, fins de ligne et documents volumineux. | Remplacer le parent, modifier les droits et saturer le stockage. Aucun écrasement silencieux. Ouvrir un fichier de plus de 2 Mio. |
| TRUST | 0 | Confiance et autorisations | Partiel | Distinguer identité d’hôte, confiance dans le dépôt, exécution de tâches, accès de l’agent et partages externes. Trousseau, révocation et protection des données de reprise. | Refuser une empreinte modifiée et une capacité non accordée. Vérifier les journaux et exports sans secret. |
| DUO | 0 | Postures et accessibilité | Partiel | Navigation stable, cibles accessibles, clavier logiciel, matériel et pointeur, composition multilingue et VoiceOver. | Captures et actions dans les quatre postures, pendant saisie IME et affichage d’un dialogue. Vérifier le focus effectif. |
| CMD | 0 | Palette et commandes | Partiel | Réutiliser le registre GPUI, le contexte de focus, les arguments et les conditions. Ajouter recherche, raccourcis et raisons d’indisponibilité. | Déclencher chaque action depuis son contexte, valider son effet et le refus hors contexte. Inclure les actions sans raccourci. |
| FILE | 1 | Projets et arborescence | Partiel | Création, import Fichiers et fournisseurs de documents, sélecteur de dossier, favoris, projets récents, opérations multiples, renommage, déplacement, duplication, suppression réversible, exclusions et surveillance. | Renommer un parent avec onglets ouverts, gérer une collision, annuler, observer une modification externe. Accéder au 513e élément. |
| REM | 1 | Développement distant | Partiel | Serveur headless officiel compatible avec la version du client, installation approuvée, négociation, session persistante, reconnexion, redirections de ports, SSH multi-profils et SFTP en repli explicite. | Sur téléphone physique ouvrir un dépôt du Mac en dehors du dossier de démonstration avec accord. Perdre le réseau, reprendre sans doubler une opération. |
| ENV | 1 | Environnements | À porter | Toolchains, variables, environnements virtuels, conteneurs de développement, hôtes Linux, macOS, Windows et WSL selon les capacités du bureau. | Sélectionner deux environnements pour le même dépôt. Contrôler que diagnostics, tâches et terminal utilisent le bon contexte. |
| NAV | 1 | Navigation | Partiel | Ouverture rapide par nom et chemin, changement d’onglet, aller à la ligne, historique, signets, fil d’Ariane, plan, symboles et hiérarchie des appels. | Depuis une référence aller à la définition, ouvrir une autre vue puis revenir à la position initiale. |
| FIND | 1 | Recherche et remplacement | Partiel | Recherche littérale et regex, casse, mots entiers, sélection, inclusions et exclusions, résultats globaux éditables, remplacement avec aperçu, historique et annulation. | Comparer chemins, nombres et positions avec le bureau. Remplacer sur trois fichiers dont un modifié entre aperçu et validation. |
| PANE | 1 | Fenêtres et vues | Partiel | Plusieurs racines, groupes et fenêtres, séparation, déplacement, épinglage, mode aperçu, onglets récents, zoom de panneau, multibuffers, restauration de disposition. | Afficher deux vues du même fichier, éditer une fois, comparer les deux vues, replier puis déplier sans perte. |
| EDIT | 1 | Édition de texte | Partiel | Sélections et curseurs multiples, déplacements syntaxiques, lignes, commentaires, paires, indentation, collage, historique, pliage, habillage, gouttière et minimap suivant le bureau. | Rejouer une séquence Unicode avec sélections inversées, plis et annulations. Vérifier le fichier et les curseurs. |
| LANG | 2 | Grammaires et langages | Partiel | Tous les langages du catalogue de référence, détection par nom, suffixe, contenu et modeline, injections, sélecteur de langage et requêtes Tree-sitter. | Pour chaque fiche de langage ouvrir un exemple, comparer couleurs, commentaires, indentation, plis et plan. |
| LSP | 2 | Intelligence du code | Partiel | Serveurs locaux compatibles ou sur hôte, complétion, documentation, signatures, survol, définitions, références, renommage, refactorisations, tokens sémantiques, indices, diagnostics, corrections, formatage et schémas JSON. | Comparer une opération de renommage multifichier et une erreur corrigée en Rust, TypeScript et Python, puis décliner par serveur pris en charge. |
| EXT | 2 | Extensions | Partiel | Catalogue, installation, mise à jour, désactivation, désinstallation, restauration hors ligne, extensions de développement, thèmes, icônes, snippets, langages, débogueurs, MCP et serveurs d’agents. | Tester chaque type, versions incompatibles et mises à jour corrompues. Conserver la version fonctionnelle en cas d’échec. |
| SNIP | 2 | Snippets | Partiel | Bibliothèques intégrées, utilisateur et projet, variables, choix, tabulations liées et expansions multicurseurs. | Développer un snippet personnalisé et passer les champs au clavier logiciel puis physique. |
| GIT | 3 | Contrôle de source | Partiel | Plusieurs dépôts, état et diffs dans le code, index par bloc et fichier, historique, graphe, blame, tags, stash, commits signés, hooks, branches, worktrees, conflits et prise en charge des sous-modules selon le bureau. | Préserver un index partiel, changer de branche, résoudre un conflit, vérifier l’arbre et les références avec Git sur un dépôt de test. |
| SYNC | 3 | Remotes Git et forges | À porter | Clone, fetch, pull, push, suivi des branches, remotes, authentification, liens de forge et fonctions de revue disponibles sur la version de référence. | Deux clones et un dépôt nu isolé. Vérifier divergence, refus, réseau coupé, reprise et absence de publication involontaire. |
| MODEL | 3 | Modèles IA | Partiel | Fournisseurs, passerelles, comptes et abonnements autorisés, clés dans le trousseau, modèles locaux et hébergés, streaming, contexte, coûts et erreurs. | Changer de fournisseur et révoquer une clé. Aucun ancien contexte envoyé à un autre fournisseur sans choix explicite. |
| AGENT | 3 | Agent de projet | Partiel | Agent Zed et agents ACP compatibles, profils, fils persistants et parallèles, contexte d’ensemble, pièces jointes, réponses progressives, suivi des modifications et acceptation par bloc. | Rouvrir un fil après interruption, approuver un bloc sur deux fichiers et annuler sans toucher aux modifications initiales. |
| TOOL | 3 | Outils des agents | À porter | MCP, outils intégrés, skills, instructions, recherche web configurée, terminal, tâches, environnement isolé et permissions par action. | Simuler outil autorisé, refusé et annulé, puis reconnexion. Aucun doublon après relance. |
| PRED | 3 | Prédiction et assistance en ligne | À porter | Suggestion au curseur, prédiction d’édition, acceptation partielle, navigation et annulation, exclusions par fichier et fournisseur. | Changer d’onglet pendant une requête. La réponse périmée ne doit modifier aucun texte. |
| TASK | 4 | Exécution et tests | À porter | Tâches globales, de projet et de langage, variables, tests au curseur, annulation et retour aux diagnostics. | Deux dépôts de test avec environnements différents. Vérifier la commande, le répertoire, le code de sortie et le retour à la ligne fautive. |
| DEBUG | 4 | Débogueur | À porter | Adaptateurs DAP, lancement et attachement, points d’arrêt, pas, piles, fils, variables, expressions et console. | Suspendre sur le Mac, inspecter une variable depuis le Duo et reprendre après changement de posture. |
| TERM | 4 | Terminal | À porter | Sessions et onglets PTY, clavier spécial, redimensionnement, défilement, liens, recherche, sélection et reprise. Fournisseur local différé. Réserver le contrat à un hôte distant ou un moteur local interchangeable. | Redimensionner pendant une sortie continue. Vérifier Unicode, Ctrl+C, fermeture, reconnexion et distinction des hôtes. |
| REPL | 4 | REPL et notebooks | À porter | Noyaux, exécution de sélection, cellules, résultats riches, arrêt et redémarrage. | Exécuter trois cellules dans l’ordre demandé, interrompre une boucle et restaurer l’affichage. |
| VIEW | 4 | Prévisualisations | À porter | Markdown, images, SVG, données tabulaires et liens, navigation et actualisation avec le texte. | Afficher côte à côte, modifier puis replier, vérifier synchronisation et absence de chargement externe non autorisé. |
| COLLAB | 5 | Collaboration | À porter | Contacts, canaux, projets partagés, invitations, appels, suivi de participant, présence, rôles et notifications. | Deux identités de test, modification concurrente et retrait d’accès. Vérifier convergence et refus après révocation. |
| ACCOUNT | 5 | Comptes et organisations | À porter | Connexion et déconnexion, droits d’organisation, politiques, accès aux services, limites et accès aux parcours de gestion de compte. | Comptes de test sans achat. Une politique de refus s’applique aux panneaux, raccourcis et appels directs. |
| PREF | 5 | Préférences | Partiel | Réglages JSON et interface, profils, portée utilisateur, projet et langage, migrations, thèmes et icônes, polices, métriques, contraste et densité. | Importer un profil avec surcharge de projet. Vérifier la valeur effective et l’application immédiate au code et aux panneaux. |
| KEYS | 5 | Clavier et modes | Partiel | Raccourcis personnalisés, conflits de contexte, séquences, aide, préréglages d’autres éditeurs, modes Vim et Helix. | Rejouer les liaisons par contexte physique et leur équivalent tactile. Tester au moins une macro, un opérateur et une sélection modale. |
| OS | 5 | Intégration système | À vérifier | Ouverture par URL et association de fichiers, partage, presse-papiers, plusieurs fenêtres, cycle de vie, demande d’accès aux dossiers et équivalents des intentions CLI de l’hôte. | Ouvrir un chemin à une ligne donnée depuis une autre application, revenir après suspension et révoquer l’accès au dossier. |
| OPS | 5 | Livraison et diagnostic | À vérifier | Accueil, aide, compatibilité de version, mise à jour et migration, confidentialité, télémétrie choisie, journaux expurgés, remontée de problème, mesures de fiabilité et inspection de développement. | Mise à niveau et retour avec données de test. Vérifier sauvegarde, démarrage hors ligne, diagnostic sans contenu et compatibilité avec deux versions de serveur. |

### 4.1 Couverture actuelle du port

Le tableau distingue ce qui a été exercé de ce qui reste à livrer ou à vérifier. Les essais utilisent le simulateur et des projets temporaires. « Partiel » indique qu’au moins un parcours existe. « À vérifier » signale une validation insuffisante. Aucune famille n’est déclarée complète. Le [registre interactif](spec/Parite.html) associe chaque ligne à son exigence et aux commandes correspondantes.

| Famille | État actuel | Parcours observé | Prochain écart à traiter |
| --- | --- | --- | --- |
| REC | Partiel | Brouillons, reprise des onglets locaux et SSH, épingles, vues et projets récents. | Reprise après interruption au milieu d’une sauvegarde distante. |
| DOC | Partiel | Écriture avec contrôle du parent et du contenu, conflits et copies de secours. | Fichiers au-delà de 2 Mio et encodages autres que UTF-8. |
| TRUST | Partiel | Vérification de l’empreinte SSH et approbation ponctuelle des outils. | Confiance configurable par dépôt et révocation en cours de session. |
| DUO | Partiel | Répartition des vues testée sur quatre tailles et commandes tactiles. | Rotation pendant un dialogue, VoiceOver et composition multilingue. |
| CMD | Partiel | Palette avec recherche et 126 commandes d’édition, clavier et toucher. | Vérifier les arguments et conditions de chaque commande restante. |
| FILE | Partiel | Créer, renommer, déplacer, dupliquer, annuler et restaurer en local et sur Ce Mac. | Sélection multiple, glisser-déposer et import depuis Fichiers. |
| REM | Partiel | Profils SFTP, service Ce Mac et reprise après renouvellement du profil. | Serveur headless officiel et connexion depuis un téléphone physique. |
| ENV | À porter | — | Choisir les chaînes de compilation et environnements de projet. |
| NAV | Partiel | Ouverture rapide, historique, symboles et navigation entre fichiers. | Hiérarchie des appels et signets. |
| FIND | Partiel | Recherche et remplacement du fichier avec le moteur du bureau, sélections, historique par onglet et multicurseur. Recherche par dossier et remplacement multifichier avec aperçu local et SSH. | Résultats globaux éditables, historique persistant, saisie multiligne et options partagées entre recherches. |
| PANE | Partiel | Deux vues du même document, séparation, zoom, fermeture et réouverture. | Groupes supplémentaires et projets à plusieurs racines. |
| EDIT | Partiel | Curseurs multiples, commandes de sélection et annulations dans Editor. | Rejouer les séquences de sélection inversée avec plis et IME. |
| LANG | Partiel | Grammaires et plans de symboles sur les langages de test. | Contrôler chaque langage du catalogue, ses injections et sa détection. |
| LSP | Partiel | Navigation, renommage, diagnostics et complétion via Ce Mac. Signatures Python, Rust, JavaScript et TypeScript avec surcharges et paramètre actif. Corrections au curseur et indices de type et de paramètre via Ce Mac. Acceptation des éditions proposées pour plusieurs curseurs. Formatage du document et, selon le langage, des sélections. | Refactorisations multifichiers, formatage des seules lignes modifiées, actions de code sur sélection et chargement des indices par zone visible. |
| EXT | Partiel | Catalogue, thèmes, HTML WebAssembly, installation tactile, réactivation et reprise. | Autres extensions exécutables, mises à jour et mode développement. |
| SNIP | Partiel | Extraits JSONC et packs Python, Rust et TypeScript avec tabulations liées. | Vérifier les transformations et variables avancées. |
| GIT | Partiel | Diff, index par bloc, historique, attribution et branches en local et sur le Mac. | Dépôts multiples et opérations avancées sur l’historique. |
| SYNC | Partiel | Clone, fetch, pull et push sur un serveur Git HTTPS temporaire. | Connexion aux forges, demandes de fusion et autres transports. |
| MODEL | Partiel | Qwen local et flux de réponses compatibles Chat Completions. | Matrice des fournisseurs, authentification et politiques d’organisation. |
| AGENT | Partiel | Fils persistants, archivage et revue de modifications multifichiers par bloc. | Profils et agents externes ACP. |
| TOOL | Partiel | Lecture, répertoire et recherche de chemins ou de texte avec accord ou refus. | Serveurs MCP et autorisations par outil et projet. |
| PRED | Partiel | Suggestion dans le texte, alternatives du fichier, acceptation par mot, ligne ou bloc. Qwen sur demande dans le simulateur. | Éditions prédictives de texte existant, saut entre fichiers, autres fournisseurs et configuration des exclusions. |
| TASK | À porter | — | Exécution, interruption et retour vers les erreurs du projet. |
| DEBUG | À porter | — | Session DAP, points d’arrêt, variables et pile. |
| TERM | À porter | — | Fournisseur différé à la demande de l’utilisateur. Prévoir clavier, redimensionnement et reprise. |
| REPL | À porter | — | Exécuter des cellules et reprendre après interruption. |
| VIEW | Partiel | Markdown en direct, tâches et liens internes. Lecteur d’images local et SSH avec zoom, déplacement et ajustement. SVG autonomes et tableaux locaux ou distants. | Images externes des SVG, grandes grilles et tri tactile, images intégrées au Markdown, onglets d’images persistants, synchronisation du défilement. |
| COLLAB | À porter | — | Session partagée avec deux identités et retrait d’accès. |
| ACCOUNT | À porter | — | Comptes, organisations et restrictions de service. |
| PREF | Partiel | Thèmes, extraits et préférence d’ouverture après collage. | Réglages effectifs par projet, profil et langage. |
| KEYS | Partiel | Raccourcis par contexte, Vim et Helix natifs, mouvements, sélections, compteurs, onglets, recherche modale, commandes Ex, marques locales et reprise du mode. | Personnalisation des liaisons, commandes Ex restantes, marques inter-fichiers, recherche multiligne, raccourcis avec modificateurs et validation des claviers physiques. |
| OS | À vérifier | Cycle de vie du simulateur et copie de chemins sous forme de texte. | Ouverture depuis une autre application et révocation d’accès. |
| OPS | À vérifier | Builds ARM64 optimisés et reconstruction du code source depuis le patch. | Migration, mesures de fiabilité et essais de distribution sur appareil. |

### 4.2 Essais par commande sur le Duo

Le [scénario de l’explorateur](test_entry_rename.py), [celui du Markdown](test_markdown_preview.py), [celui du lecteur d’images](test_image_viewer.py), [celui des SVG et tableaux](test_data_preview.py), [celui des signatures](test_signature_help.py), [celui des corrections](test_code_action.py), [celui des indices](test_inlay_hints.py), [celui du formatage](test_format.py), [celui de Vim et Helix](test_modal.py), [celui des commandes Ex](test_ex.py), [celui des prédictions](test_predictions.py) et les [contrôles GPUI](zed/crates/zed_ios/src/workspace_smoke.rs) utilisent les profils local, Ce Mac et SFTP. Pour les signatures, corrections, indices et opérations de formatage de ces tests, seul Ce Mac traite la requête. Les deux autres profils contrôlent l’absence d’appel au serveur. Chaque ligne décrit la variante réellement exercée. L’identifiant de preuve permet de retrouver la séquence dans le journal de validation. Ces fiches couvrent une partie du registre. Leur absence indique qu’aucune fiche n’est encore indexée pour l’action.

| Commande | Geste et contexte | Observation et limites | Preuve |
| --- | --- | --- | --- |
| `project_panel::OpenContextMenu` | Fichiers · ⇧F10 ou … | Le menu apparaît sur la ligne sélectionnée. | ZED_TREE_RENAME_OK |
| `project_panel::NewFile` | Fichiers · ⌘N | Le champ de création apparaît et Échap annule. | ZED_TREE_RENAME_OK |
| `project_panel::NewDirectory` | Fichiers · ⌥⌘N | Le champ de nom de dossier s’ouvre. | ZED_TREE_RENAME_OK |
| `project_panel::Open` | Fichiers · Espace | L’entrée sélectionnée s’ouvre. | ZED_TREE_RENAME_OK |
| `project_panel::Rename` | Fichiers · Entrée, F2 ou Renommer | Le nom est sélectionné sans l’extension d’un fichier. Les brouillons et les vues suivent le déplacement. | ZED_TREE_RENAME_OK |
| `project_panel::Cut` | Fichiers · ⌘X ou Couper | La source reste à sa place jusqu’au collage. Échap annule la coupe. | ZED_TREE_MOVE_OK |
| `project_panel::Copy` | Fichiers · ⌘C ou Copier | Le presse-papiers interne retient la source pour des collages répétés dans le projet. | ZED_TREE_COPY_OK |
| `project_panel::Paste` | Fichiers · ⌘V ou Coller | Le nom est dédoublé et les sous-dossiers sont reproduits. Une erreur de transfert interrompt la copie. | ZED_TREE_COPY_OK |
| `project_panel::Duplicate` | Fichiers · ⌘D ou Dupliquer | Une copie apparaît à côté de la source. La coupe précédente et le texte du presse-papiers système restent disponibles. | ZED_TREE_DUPLICATE_OK |
| `editor::SelectNext` | Éditeur · ⌘D puis ⌘K ⌘D | Deux sélections sur trois occurrences. La seconde passe à la troisième occurrence sans dupliquer de fichier. | ZED_TREE_DUPLICATE_OK |
| `workspace::CopyPath` | Fichiers · ⌥⌘C ou éditeur · ⌘K P | Le presse-papiers contient le chemin du conteneur local ou du serveur SFTP. La racine partagée du Mac reste virtuelle. | ZED_TREE_DUPLICATE_OK |
| `workspace::CopyRelativePath` | Fichiers · ⌥⇧⌘C | Le chemin commence au premier dossier du projet. | ZED_TREE_DUPLICATE_OK |
| `project_panel::NewSearchInDirectory` | Fichiers · ⌥⇧⌘F ou Chercher ici | La recherche cible le dossier ou le parent du fichier. Retirer le périmètre annule l’aperçu de remplacement. | ZED_TREE_SEARCH_OK |
| `project_panel::ExpandSelectedEntry` | Fichiers · → | Le dossier sélectionné devient le dossier courant. Une seule branche est affichée. | ZED_TREE_MOVE_OK |
| `project_panel::CollapseSelectedEntry` | Fichiers · ← | Le panneau remonte d’un niveau et sélectionne le dossier quitté. | ZED_TREE_MOVE_OK |
| `project_panel::SelectParent` | Fichiers · ⌘↑ | Le dossier d’origine est sélectionné dans la liste du parent. | ZED_TREE_MOVE_OK |
| `project_panel::SelectNextDirectory` | Fichiers · ⌥↓ | La sélection avance vers le dossier suivant. | ZED_TREE_MOVE_OK |
| `project_panel::SelectPrevDirectory` | Fichiers · ⌥↑ | La sélection revient au dossier précédent. | ZED_TREE_MOVE_OK |
| `project_panel::Trash` | Fichiers · ⌫, Suppr ou ⌘⌫ | Confirmation systématique en local et sur Ce Mac. L’opération est refusée en SFTP simple. | ZED_TREE_TRASH_OK |
| `project_panel::Undo` | Fichiers · ⌘Z | Retour arrière sur déplacement et renommage. L’annulation d’une copie nécessite une corbeille. | ZED_TREE_MOVE_OK |
| `project_panel::Redo` | Fichiers · ⇧⌘Z | Un déplacement annulé peut être rejoué sans perdre l’onglet ni son épingle. | ZED_TREE_MOVE_OK |
| `buffer_search::Deploy` | Éditeur · ⌥⌘L | Ouvre la recherche dans la sélection initiale. Un curseur seul laisse le formulaire fermé. | ZED_BUFFER_FIND_OK |
| `buffer_search::UseSelectionForFind` | Éditeur · ⌘E | Mémorise le mot sous le curseur pour cet onglet. La barre reste fermée. | ZED_BUFFER_FIND_OK |
| `buffer_search::DeployReplace` | Éditeur · ⌥⌘F | Ouvre les deux champs et place le focus sur le remplacement. | ZED_BUFFER_FIND_OK |
| `search::ToggleSelection` | Recherche · ⌥⌘L | Alterne entre les deux résultats de la sélection initiale et les quatre du fichier. | ZED_BUFFER_FIND_OK |
| `search::ToggleRegex` | Recherche · ⌥⌘X | Interprète les groupes capturés et les assertions arrière. Une expression mal formée signale une erreur. | ZED_BUFFER_FIND_OK |
| `search::ToggleWholeWord` | Recherche · ⌥⌘W | Écarte la correspondance au milieu de xid4. | ZED_BUFFER_FIND_OK |
| `search::ToggleCaseSensitive` | Recherche · ⌥⌘C | Distingue id de ID dans la sélection. | ZED_BUFFER_FIND_OK |
| `search::SelectNextMatch` | Recherche ou éditeur · ⌘G | Passe du dernier résultat au premier ou atteint la prochaine occurrence après ⌘E. | ZED_BUFFER_FIND_OK |
| `search::SelectPreviousMatch` | Recherche ou éditeur · ⇧⌘G | Revient à la précédente occurrence, y compris au-delà du début du document. | ZED_BUFFER_FIND_OK |
| `search::PreviousHistoryQuery` | Champ de recherche · ↑ | Retrouve le motif utilisé avant la modification de la requête. | ZED_BUFFER_FIND_OK |
| `search::NextHistoryQuery` | Champ de recherche · ↓ | Récupère le brouillon en cours, même si sa syntaxe est incomplète. | ZED_BUFFER_FIND_OK |
| `search::ToggleReplace` | Recherche · … puis Remplacer ou ⌥⌘F | Affiche ou replie le champ de remplacement. | ZED_BUFFER_FIND_OK |
| `search::ReplaceNext` | Remplacement · Entrée | Remplace une seule occurrence par une référence accentuée et sélectionne la suivante. | ZED_BUFFER_FIND_OK |
| `search::ReplaceAll` | Remplacement · ⌘Entrée | Applique les captures au brouillon en une transaction. Une annulation restaure le texte, y compris après une assertion arrière. | ZED_BUFFER_FIND_OK |
| `search::SelectAllMatches` | Recherche · ⌥Entrée | Ferme la recherche et conserve les deux sélections dans l’éditeur. | ZED_BUFFER_FIND_OK |
| `markdown::OpenPreview` | Éditeur · ⇧⌘V | Le rendu remplace la source. Il présente le titre, le code et les tâches du guide. | ZED_MARKDOWN_OK |
| `markdown::OpenPreviewToTheSide` | Éditeur · ⌘K puis V | La source reste éditable. Le nouveau titre apparaît dans le rendu sans enregistrer. | ZED_MARKDOWN_OK |
| `markdown::OpenFollowingPreview` | Action GPUI · Suivre les Markdown | Le rendu suit le fichier lié puis le retour à l’onglet initial. | ZED_MARKDOWN_OK |
| `markdown::CloseAndReturnToEditor` | Aperçu · ⇧⌘V | Le focus revient au texte d’origine après annulation de la tâche. | ZED_MARKDOWN_OK |
| `markdown::ScrollUp` | Aperçu · ↑ | La vue remonte après un déplacement vers le bas. | ZED_MARKDOWN_OK |
| `markdown::ScrollDown` | Aperçu · ↓ | La vue descend depuis le début du guide. | ZED_MARKDOWN_OK |
| `markdown::ScrollPageUp` | Aperçu · Page précédente | Le défilement change vers le haut. | ZED_MARKDOWN_OK |
| `markdown::ScrollPageDown` | Aperçu · Page suivante | Le défilement change vers le bas. | ZED_MARKDOWN_OK |
| `markdown::ScrollToTop` | Aperçu · ⌘↑ | La vue remonte depuis la fin. | ZED_MARKDOWN_OK |
| `markdown::ScrollToBottom` | Aperçu · ⌘↓ | La vue descend vers la fin du guide. | ZED_MARKDOWN_OK |
| `markdown::ScrollUpByItem` | Aperçu · ⌥↑ | Remontée par élément, sens du déplacement vérifié. | ZED_MARKDOWN_OK |
| `markdown::ScrollDownByItem` | Aperçu · ⌥↓ | Descente par élément, sens du déplacement vérifié. | ZED_MARKDOWN_OK |
| `image_viewer::FitToView` | Image · Ajuster ou ⇧⌘0 | Centre l’image entière, en conservant ses proportions. Le test vérifie l’échelle réelle dans la surface visible. | ZED_IMAGE_OK |
| `image_viewer::ZoomIn` | Image · + ou ⌘= | Multiplie le zoom par 1,1 dans le scénario. | ZED_IMAGE_OK |
| `image_viewer::ZoomOut` | Image · − ou ⌘− | Annule un incrément de zoom, dans les limites du lecteur. | ZED_IMAGE_OK |
| `image_viewer::ResetZoom` | Image · pourcentage ou ⌘0 | Affiche 100 % et réinitialise le déplacement. | ZED_IMAGE_OK |
| `image_viewer::ZoomToActualSize` | Image · ⌘1 | Revient à 100 % après un geste et interrompt l’inertie du défilement. | ZED_IMAGE_OK |
| `svg::OpenPreview` | SVG · ⇧⌘V | Afficher le dessin, puis revenir au code avec le même raccourci. | ZED_DATA_PREVIEW_OK |
| `svg::OpenPreviewToTheSide` | SVG · ⌘K puis V | Modifier la couleur de fond du brouillon et vérifier les pixels recalculés. | ZED_DATA_PREVIEW_OK |
| `svg::OpenFollowingPreview` | Action GPUI · Suivre les SVG | Ouvrir un autre SVG puis un fichier contenant une image externe. Contrôler le nouveau rendu puis le refus. | ZED_DATA_PREVIEW_OK |
| `tabular_data::OpenPreview` | Données · ⇧⌘V | Vérifier six formats et le retour au code après une erreur JSONL. | ZED_DATA_PREVIEW_OK |
| `tabular_data::OpenPreviewToTheSide` | CSV · ⌘K puis V | Conserver les 30 lignes et 4 colonnes du tableau à côté du code. | ZED_DATA_PREVIEW_OK |
| `tabular_data::MoveFocusedCell` | Tableau · → | Amorcer la sélection dans la première cellule de données. | ZED_DATA_PREVIEW_OK |
| `tabular_data::ExtendSelection` | Tableau · ⇧→ puis ⇧↓ | Comparer le texte tabulé des quatre cellules à la sélection attendue. | ZED_DATA_PREVIEW_OK |
| `tabular_data::ClearSelection` | Tableau · Échap | Vider la sélection en gardant la grille ouverte. | ZED_DATA_PREVIEW_OK |
| `editor::ShowSignatureHelp` | Ce Mac · ⌘I ou Signature de la fonction | Obtenir la signature sous le curseur en TypeScript, JavaScript, Python et Rust. Le brouillon Python renommé est prioritaire. Aucun appel de signature en local ou en SFTP simple. | ZED_SIGNATURE_OK |
| `editor::SignatureHelpNext` | Ce Mac · ↓ ou chevron bas | Dans la bulle TypeScript, afficher la surcharge suivante. Vérifier le retour au début et le maintien du curseur. | ZED_SIGNATURE_OK |
| `editor::SignatureHelpPrevious` | Ce Mac · ↑ ou chevron haut | Revenir à la surcharge précédente par le clavier et le toucher. Les flèches restent libres avec une seule signature. | ZED_SIGNATURE_OK |
| `editor::ToggleAutoSignatureHelp` | Ce Mac · menu du langage puis action GPUI | Activer dans cet éditeur, changer d’argument, vérifier l’indice courant et désactiver. | ZED_SIGNATURE_OK |
| `editor::ToggleCodeActions` | Ce Mac · ⌘. ou Corrections rapides | Ouvrir la liste dans TypeScript après un emoji, la fermer, puis déplacer le curseur pour invalider une nouvelle liste. Aucun envoi en local ou en SFTP simple. | ZED_CODE_ACTION_OK |
| `editor::ConfirmCodeAction` | Ce Mac · toucher ou Entrée | Corriger le nom TypeScript au toucher, annuler puis rétablir. Confirmer au clavier une annotation Python et un type Rust. Vérifier les originaux CRLF. | ZED_CODE_ACTION_OK |
| `editor::ToggleInlayHints` | Ce Mac · ⌃: ou menu du langage | Afficher et masquer types et paramètres. Les indices restent distincts du texte. Vérifier la désactivation pendant une analyse et l’absence de requête sans jumelage. | ZED_INLAY_OK |
| `editor::AcceptInlayHint` | Ce Mac · Accepter les indices sélectionnés | Accepter trois éditions Python à trois curseurs et un type Rust résolu. Annuler et vérifier le retour des indices. Un libellé TypeScript informatif ne modifie rien. | ZED_INLAY_OK |
| `editor::Format` | Ce Mac · ⇧⌘I et commande UIKit | Formater le brouillon TypeScript, répéter sur le texte identique, annuler et rétablir. Ignorer une réponse périmée. Vérifier Rust, Python, l’enregistrement simple, groupé et sans formatage. | ZED_FORMAT_OK |
| `editor::FormatSelections` | Ce Mac · Formater les sélections | Envoyer deux sélections TypeScript après un emoji. Préserver la ligne intermédiaire et annuler les deux corrections ensemble. | ZED_FORMAT_OK |
| `workspace::ToggleVimMode` | Modes Vim et Helix → Activer Vim | Vérifier le mode normal sur un onglet déjà ouvert, sa sauvegarde et sa reprise au prochain lancement. | ZED_MODAL_OK |
| `workspace::ToggleHelixMode` | Modes Vim et Helix → Activer Helix | Passer de Vim à Helix, restaurer le choix à la relance puis désactiver Helix. La saisie de dw insère ensuite les deux lettres. | ZED_MODAL_OK |
| `vim::Number` | Vim · 2 puis dw | Supprimer deux mots, revenir au texte initial et vérifier que le chiffre suivant préfixe une nouvelle commande. | ZED_MODAL_OK |
| `vim::PushDelete` | Vim · d | Le premier appui met le moteur en attente du mouvement. Le texte reste intact. | ZED_MODAL_OK |
| `vim::NextWordStart` | Vim · w après d puis après v | Supprimer le premier mot et son espace ou étendre la sélection visuelle selon le mode. | ZED_MODAL_OK |
| `vim::Undo` | Vim et Helix · u | Rétablir le texte exact après suppression d’un mot, de deux mots et d’une ligne. | ZED_MODAL_OK |
| `vim::InsertBefore` | Vim · i et bouton NORMAL | Entrer en insertion, saisir un emoji et une espace puis annuler l’insertion après le retour au mode normal. | ZED_MODAL_OK |
| `vim::NormalBefore` | Vim et Helix · Échap en insertion | Le clavier UIKit rend le contrôle au mode normal de l’éditeur actif. | ZED_MODAL_OK |
| `vim::ToggleVisual` | Vim · v puis w | Passer au mode visuel et vérifier la sélection du début de la ligne. | ZED_MODAL_OK |
| `vim::SwitchToNormalMode` | Vim · Échap en mode visuel | Quitter la sélection avant d’ouvrir l’onglet suivant. | ZED_MODAL_OK |
| `vim::GoToPreviousTab` | Vim · g puis T | Depuis le second fichier ouvert, revenir à l’onglet précédent et reprendre la saisie clavier. | ZED_MODAL_OK |
| `vim::GoToTab` | Vim · gt puis numéro et gt | Passer à l’onglet suivant puis revenir à un index compté à partir de un. | ZED_MODAL_OK |
| `vim::HelixSelectLine` | Helix · x | Sélectionner la première ligne entière avant la suppression. | ZED_MODAL_OK |
| `vim::HelixDelete` | Helix · d après x | La ligne suivante commence par un caractère accentué. Vérifier son emoji et annuler. | ZED_MODAL_OK |
| `vim::HelixInsert` | Helix · i | Entrer en insertion puis revenir en mode normal par le clavier UIKit. | ZED_MODAL_OK |
| `vim::Search` | Vim · / ou ? puis saisie | Comparer le deuxième résultat de m.t, revenir en arrière avec le motif précédent, annuler une saisie. Dans un fichier de 2 502 lignes vérifier le retour au défilement initial. | ZED_MODAL_SEARCH_OK |
| `vim::SearchSubmit` | Retour, coche tactile et validation par commande GPUI | Vérifier le résultat accentué, refuser une expression incorrecte, annuler la suppression si le curseur ou la révision change pendant la recherche. | ZED_MODAL_SEARCH_OK |
| `vim::MoveToNext` | Vim · * | Depuis « mot », ignorer « motard » et rejoindre le mot entier après l’emoji. | ZED_MODAL_SEARCH_OK |
| `vim::MoveToPrevious` | Vim · # | Revenir au premier mot entier et mémoriser le sens inverse. | ZED_MODAL_SEARCH_OK |
| `vim::MoveToNextMatch` | Vim · n ou 2n | Suivre le sens mémorisé, franchir le bord du fichier et compter deux résultats. Après annulation, réutiliser le dernier motif confirmé. | ZED_MODAL_SEARCH_OK |
| `vim::MoveToPreviousMatch` | Vim · N | Inverser le sens pour un saut et vérifier la position exacte en UTF-16. | ZED_MODAL_SEARCH_OK |
| `vim::HelixSelectNext` | Helix · n | Passer du début de bravo au début de charlie, en sélectionnant les deux caractères du résultat. | ZED_MODAL_SEARCH_OK |
| `vim::HelixSelectPrevious` | Helix · N | Deux retours successifs sélectionnent les deux premières lettres de bravo puis d’alpha. | ZED_MODAL_SEARCH_OK |
| `command_palette::Toggle` | Vim · : | Ouvrir la commande au-dessus du fichier. Vérifier la saisie UIKit, la coche, Retour, Échap et le rappel par la flèche vers le haut. | ZED_EX_OK |
| `vim::CountCommand` | Vim · 2 puis : | Préremplir la ligne courante et la suivante. Vérifier que la substitution avec capture ne remplace que le premier résultat de chacune. | ZED_EX_OK |
| `vim::VisualCommand` | Vim · V puis j et : | Les marques de sélection délimitent deux lignes. Vérifier la substitution globale sur ces deux lignes puis annuler en une fois. | ZED_EX_OK |
| `vim::PushMark` | Vim · ma | Placer une marque sur la deuxième ligne et revenir ensuite à la première. | ZED_EX_OK |
| `vim::PushJump` | Vim · 'a | Revenir à la ligne marquée et contrôler la position UTF-16. | ZED_EX_OK |
| `editor::SortLinesCaseInsensitive` | Vim · :1,2sort i | Trier uniquement les deux premières lignes sans tenir compte de la casse et annuler. | ZED_EX_OK |
| `pane::ActivatePreviousItem` | Vim · :bp | Revenir au document enregistré depuis le deuxième onglet. | ZED_EX_OK |
| `pane::ActivateNextItem` | Vim · :bn | Reprendre la saisie dans l’onglet suivant. | ZED_EX_OK |
| `pane::CloseActiveItem` | Vim · :q | Vérifier que le brouillon exige une décision, annuler puis utiliser :wq et vérifier le fichier après fermeture. | ZED_EX_OK |
| `workspace::Save` | Vim · :w | Enregistrer le résultat de la substitution globale. Comparer les octets du fichier, accents, emoji et fins de ligne CRLF compris. | ZED_EX_OK |
| `editor::ShowEditPrediction` | ⌥Tab dans un fichier texte | Deux fins de bloc sont proposées. Le texte et le fichier sur disque restent intacts avant acceptation. | ZED_PRED_OK |
| `editor::NextEditPrediction` | Chevron droit ou ⌥Tab | Afficher la deuxième proposition et contrôler sa valeur complète après Tab. | ZED_PRED_OK |
| `editor::PreviousEditPrediction` | ⇧⌥Tab | Revenir à la proposition la plus récente après avoir avancé. | ZED_PRED_OK |
| `editor::AcceptNextWordEditPrediction` | Mot ou ⌃⌘→ | Après « if r », n’insérer que « unning ». Le reste demeure en grisé. | ZED_PRED_OK |
| `editor::AcceptNextLineEditPrediction` | Ligne ou ⌃⌘↓ | Compléter la première ligne et son saut de ligne. L’instruction indentée reste en attente. | ZED_PRED_OK |
| `editor::AcceptEditPrediction` | Tout ou Tab | Appliquer la proposition active puis vérifier l’annulation, y compris le résultat de Qwen. | ZED_PRED_OK |
| `editor::ToggleEditPrediction` | ⌃⌘E | Activer le calcul hors ligne pour la saisie suivante. Fermer la proposition avec la croix, couper le calcul et reprendre la saisie. | ZED_PRED_OK |

## 5. Architecture et migration

**Décision proposée.** Garder GPUI et le composant Editor de Zed. Rapprocher progressivement le modèle de documents, projets et actions des crates amont `project`, `workspace`, `remote`, `search`, `language`, `git` et `agent`. Mesurer les dépendances bloquantes sur les deux cibles ARM64 avant de choisir l’adaptateur de chaque service. La façade tactile traduit les intentions en actions partagées. Elle ne contient pas une deuxième implémentation du format Git, de LSP ou d’ACP.

| Responsabilité | Sur le Duo | Sur le Mac ou un hôte autorisé |
| --- | --- | --- |
| Document | Buffer, sélection, rendu, saisie, journal privé, annulation, détection des réponses périmées | Version du fichier sur disque, synchronisation des changements et conflits |
| Projet | Racine locale ou identifiant de session, onglets, cache, index en mode local | Serveur headless Zed, système de fichiers et surveillance, recherche distante, outils et langages du projet |
| Git | Diff et approbation. Dépôt local via moteur embarqué | Opérations sur le dépôt de l’hôte avec son identité et sa politique |
| IA | Fil, pièces jointes choisies, contrôle des données envoyées, décisions et validation des diffs | Modèle ou agent choisi, accès limité aux outils approuvés pour cette session |
| Exécution | Rendu des sorties, terminal, contrôles DAP, annulation et états d’erreur | Processus, outils, environnements et versions spécifiques au projet |

### Invariants transverses

- Ancrer tout ordre au projet, à l’identité de l’hôte et du document, à la révision de base et à un identifiant de requête. Rejeter une réponse destinée à un ancien onglet. Attendre la confirmation avant de retirer l’indicateur de modification.
- Pour chaque mutation distante interrompue, distinguer échec avéré et résultat inconnu. Relire l’état avant toute répétition. Pour un conflit, conserver les deux versions, présenter la différence et proposer une résolution explicite.
- Séparer la confiance de l’hôte SSH, les droits sur le répertoire, la confiance dans son code et les outils délégués. Le refus reste prioritaire après restauration. Les secrets ne vont ni dans les préférences exportables, ni dans les historiques, ni dans les diffusions de diagnostic.
- Aucun repli silencieux sur le Mac de test ou un autre fournisseur. Une modification proposée par IA reste distincte d’une sauvegarde, d’une indexation et d’une publication.
- Le serveur « Ce Mac » actuel est une démonstration en boucle locale sur un dossier isolé. Conserver son confinement. Introduire séparément l’ouverture d’un projet réel via un profil distant vérifié. Afficher hôte, racine et capacités actives avant exécution.
- Migrer avec compatibilité de lecture des réglages et données existants. Écrire un format versionné dans un nouvel emplacement puis valider avant bascule. Conserver un chemin de retour et ne jamais purger la seule copie récupérable.

## 6. Ordre de réalisation

| Lot | Dépendances et résultat démontrable |
| --- | --- |
| 0 · Conserver et commander | Stabiliser documents, reprise, permissions, registre d’actions et postures. Valider les mutations locales et distantes sans perte avant d’élargir l’accès à l’exécution. |
| 1 · Ouvrir et parcourir | Construire le modèle de projet commun et l’adaptateur distant. Valider la recherche, la navigation et plusieurs vues sur le même dépôt depuis deux appareils. |
| 2 · Comprendre le code | Réutiliser le modèle de projet pour LSP et les extensions. Comparer les résultats à versions d’outils identiques. |
| 3 · Modifier et livrer | Réunir Git, IA et permissions sur les révisions du document. Valider agent, revue et synchronisation sans publication réelle. |
| 4 · Exécuter | Outiller le même projet avec tâches, DAP, terminal, REPL et prévisualisations. Le contrat d’exécution peut être préparé en parallèle du lot 2. |
| 5 · Personnaliser, collaborer et distribuer | Étendre les profils et les services de compte. Fermer les écarts restants, contrôler les migrations et la qualité sur matériel. L’accessibilité et la confidentialité sont vérifiées dès le premier lot. |

## 7. Preuves exigées

**Registre.** Associer à chaque commande le nom amont, les arguments, les contextes, l’état de départ, le lot et un cas de test. Joindre les paramètres, raccourcis et pages fonctionnelles sans les réduire à un nombre de boutons. Une action liée à plusieurs touches ne compte qu’une fois dans sa version. Les alias, fonctions sans raccourci et actions propres à une plateforme restent traçables. Un résultat « à vérifier » ne compte jamais comme acquis.

**Niveaux de preuve.** Séparer compilation, présence dans un registre, commande accessible, résultat correct et parité vérifiée. La dernière exige un oracle desktop, une mesure iOS, les deux révisions, la configuration, les effets de bord, les limites et une reproduction. Les écarts propres à une plateforme reçoivent une décision explicite et un parcours équivalent. Les tests d’une version antérieure sont historiques.

**Grille de tests.** Croiser projet local, Mac jumelé et serveur réel, les quatre postures et leurs transitions, clavier masqué, logiciel et matériel, données Unicode, conflit, interruption, faible stockage, raccourci, tactile et accessibilité. Pour une fonctionnalité sans rapport avec un axe, consigner le motif. Utiliser uniquement des projets, identités et dépôts de test pour les mutations.

**Mesures proposées à vérifier sur matériel.** Latence de saisie p95 inférieure à 50 ms pour un fichier courant, première interaction en moins de 2 s sur projet chaud, retour visuel en moins de 100 ms pour une commande longue. Mesurer aussi mémoire, chauffe, énergie, latence en réseau dégradé et temps du dernier point de reprise. Publier modèle, version système, taille du dépôt et méthode avec les chiffres. Ces seuils sont des objectifs de conception.

**Seuils de livraison.** Une bêta sur des données de travail exige la réussite des scénarios de reprise et de projet réel, zéro perte de données reproductible, une revue sans blocage et un retour de version testé. La parité complète exige une décision et une preuve pour chaque famille et chaque entrée applicable, y compris les extensions et les services concernés. Une limitation non résolue conserve le statut ouvert. La signature, la mise à disposition publique et les accès à des systèmes réels suivent des décisions séparées.

## 8. Références locales

- [Entrée du bureau](zed/crates/zed/src/main.rs) et [entrée iOS](zed/crates/zed_ios/src/ios.rs)
- [Manuel du bureau](zed/docs/src/SUMMARY.md), [développement distant](zed/docs/src/remote-development.md) et [préférences](zed/docs/src/reference/all-settings.md)
- [Guide du build](README.md) et [inventaire consultable](spec/Parite.html)

La matrice et l’inventaire servent de référence pour les développements suivants. Les tests ajoutés après le point de départ sont consignés séparément pour garder l’historique vérifiable.

### Critères d’acceptation FILE et REM · Sélecteur de projets récents

**Implémentation partielle.** Le [sélecteur de référence](zed/crates/recent_projects/src/recent_projects.rs) distingue dossiers ouverts, groupes de la fenêtre et projets récents. Sur Duo, proposer **Projets → Projets récents** et la commande `projects::OpenRecent` via ⌥⌘O ou ⌃R lorsque le contexte du clavier le permet. Présenter le sélecteur dans la barre latérale ou en panneau temporaire selon l’espace disponible. Rendre le focus, la position et la sélection à l’éditeur sur annulation.

| Situation à reproduire | Résultat requis |
| --- | --- |
| Deux projets locaux et un projet SSH nommés `clock` | Distinguer les emplacements et l’hôte. Éviter les doublons entre dossiers ouverts et récents. Rechercher par nom et chemin sans contacter les serveurs. |
| Revenir au premier projet local après avoir travaillé dans un second puis quitté l’app | Relire ses fichiers et restaurer ses propres onglets, épingles et volets. Une disposition différente reste disponible pour chaque projet. |
| Choisir un projet distant alors que le Mac est indisponible | Conserver le projet actif, les modifications et le profil. Ne jamais ouvrir ou créer un dossier local homonyme. Proposer de réessayer après reconnexion. |
| Effacer une entrée en haut, au milieu puis en bas d’une liste défilée | Préserver le défilement et une sélection valide, y compris après filtrage. Ne supprimer aucun fichier, profil SSH ou brouillon. Vérifier la disparition de l’entrée après redémarrage. |
| Activer une ligne au toucher ou valider au clavier pendant un changement de posture | Effectuer une seule ouverture. En présence de modifications, permettre de revenir au document sans perte. |
| Demander explicitement une nouvelle fenêtre | Vérifier une fenêtre indépendante sur le bureau. Garder l’écart ouvert sur Duo tant que le port ne sait pas séparer les espaces de travail. |

### Critères d’acceptation FILE · Renommer dans l’explorateur

Le [panneau Projet du bureau](zed/crates/project_panel/src/project_panel.rs) sert de référence pour la sélection, la validation et l’historique. Sur Duo, exposer les commandes sur la ligne sélectionnée et laisser la largeur de l’éditeur inchangée. Le renommage d’un fichier n’implique aucune modification du texte ni des références dans le code.

| Situation à reproduire | Résultat requis |
| --- | --- |
| Toucher **…** sur un dossier, copier le chemin, puis ouvrir le renommage | Copier un chemin relatif à la racine. Sélectionner tout le nom de `src.v1`. Échapper ferme la saisie sans écriture. |
| Appuyer sur F2 ou Entrée sur `東京.test.rs` | Présélectionner `東京.test`. Autoriser la correction de l’extension et actualiser la grammaire après confirmation. |
| Donner à `src.v1` le nom `src.next` avec un brouillon épinglé, un autre volet et un onglet fermé | Conserver les éditeurs, le texte non enregistré, l’historique et la disposition. Réécrire les chemins de reprise et de réouverture. Laisser `src.v1-other` intact. |
| Le nom est pris, le parent a été remplacé, la source a changé d’identité ou la liaison coupe | Ne jamais écraser une destination. Refuser les changements détectables. En cas de perte de réponse après envoi, signaler le doute et demander la vérification des deux noms. |
| Renommer un parent, un enfant puis annuler et rétablir les deux opérations dans Fichiers | Suivre le dossier courant pendant la navigation. Préserver la pile en cas d’échec. Dans l’éditeur, ⌘Z et ⇧⌘Z continuent à agir sur le texte. |
| Refaire le parcours en local, avec Ce Mac et via une connexion SFTP manuelle | Comparer les noms et le contenu sur disque, la copie de reprise avant sauvegarde et les chemins mémorisés après sauvegarde. |

### Critères d’acceptation FILE · Déplacer entre dossiers

Le [comportement de collage du panneau Projet](zed/crates/project_panel/src/project_panel.rs) définit la destination et la génération d’un nom disponible. Couper un élément laisse la source sur disque. Le déplacement prend effet à la confirmation du stockage. Ne jamais convertir un échec en copie suivie d’une suppression.

| Situation à reproduire | Résultat requis |
| --- | --- |
| Couper, presser Échap puis vérifier le dossier | Conserver le nom et les données de départ. Effacer l’opération en attente. Un autre projet ne doit pas recevoir le collage. |
| Couper au clavier, remonter puis sélectionner un dossier voisin | ← ou ⌘↑ retrouve le dossier quitté. ⌥↓ et ⌥↑ changent de dossier sélectionné. → affiche son contenu. ⌘V déplace dans le dossier sélectionné ou dans le dossier courant si la sélection désigne un fichier. |
| Couper un dossier au toucher et tenter de le coller dans un descendant | Refuser le cycle, conserver la source et permettre de corriger la destination sans recommencer. |
| Déplacer `name.py` vers un dossier contenant déjà `name.py` et `name copy.py` | Obtenir `name copy 1.py` et conserver les deux originaux. Pour un dossier, garder le nom entier avant le suffixe. |
| Une cible est créée entre la lecture de la liste et la publication | Refuser l’écrasement. Vérifier la source et la destination. Ne pas avancer dans l’historique si l’opération échoue. |
| Déplacer un fichier épinglé et modifié, annuler, rétablir, enregistrer | Garder le même éditeur. La copie de reprise puis l’écriture doivent viser le bon chemin. Si le parent d’origine a été remplacé, refuser une annulation vers ce parent dès que son identité est disponible. |
| Utiliser Renommer avec un chemin relatif dans un sous-dossier existant | Déplacer et renommer en une opération. Rejeter les chemins absolus, les segments vides, `..`, `.git` et les destinations déjà occupées. |

### Critères d’acceptation FILE · Copie et collage répété

**Implémentation partielle.** L’icône de lien copie un chemin relatif sous forme de texte. La commande `project_panel::Copy` duplique les entrées dans le projet avec Coller. Les [tests du panneau Projet](zed/crates/project_panel/src/project_panel_tests.rs) et sa [gestion du presse-papiers](zed/crates/project_panel/src/project_panel.rs) servent de référence.

| Référence du bureau | Exigence de parité à vérifier sur Duo |
| --- | --- |
| `test_copy_paste` | Copier `one.txt` puis coller deux fois au même niveau. Garder l’original, produire `one copy.txt` puis `one copy 1.txt`. Ouvrir le champ de renommage sur la nouvelle entrée et sélectionner le nom jusqu’à l’extension. Valider sans changement conserve le nom généré. |
| `test_cut_paste` | Déplacer au premier collage, copier au suivant depuis le nouvel emplacement. Vérifier les contenus à chaque emplacement et l’indépendance des deux fichiers. |
| `test_copy_paste_directory` et `test_copy_paste_directory_with_sibling_file` | Reproduire les sous-dossiers, dossiers vides et contenus. Comparer les octets, y compris les ressources binaires. Préserver les voisins. Refuser les cycles et signaler toute entrée impossible à reproduire. |
| `test_copy_paste_nested_and_root_entries` | Si un parent et un descendant sont sélectionnés, ne dupliquer le descendant qu’à l’intérieur de la copie du parent. Vérifier séparément la copie d’une racine. |
| `test_copy_and_cut_write_to_system_clipboard` et `test_paste_external_paths` | Vérifier le contrat entre la sélection interne et les éléments externes fournis par Fichiers. Distinguer une URL locale partageable d’un chemin distant. Conserver une commande explicite pour copier le chemin seul. |
| `test_auto_open_on_paste_when_enabled` et `test_auto_open_on_paste_when_disabled` | Respecter le réglage d’ouverture après collage. Sur collision, garder le focus dans la saisie du nom. |
| Historique, panne et reprise | Annuler et rétablir les créations sans détruire une modification ultérieure. Simuler une coupure SSH au milieu d’une copie et contrôler les originaux, la destination et les éléments temporaires après reconnexion. |

### Critères d’acceptation FILE · Dupliquer directement

**Implémentation partielle.** Dans le [clavier Mac](zed/assets/keymaps/default-macos.json), ⌘D déclenche `project_panel::Duplicate` dans Fichiers. Les [tests du panneau](zed/crates/project_panel/src/project_panel_tests.rs) distinguent cette commande d’une copie suivie d’un collage.

| Scénario | Résultat requis |
| --- | --- |
| Couper un fichier, sélectionner un dossier voisin puis le dupliquer | Créer une copie récursive à côté du dossier. Pouvoir encore coller le fichier coupé vers une autre destination. Le presse-papiers du système reste intact. |
| Dupliquer plusieurs fois une entrée sans changer de dossier | Numéroter les copies en préservant l’extension. Respecter les réglages d’ouverture, la sélection du nom et l’annulation de la création. |
| Sélectionner la racine seule ou ne rien sélectionner | Ne rien créer et ne pas traiter le premier élément par défaut comme une sélection explicite. |
| Saisir ⌘D dans l’éditeur, un filtre et le panneau Projet | Vérifier les contextes GPUI. Préserver la sélection de l’occurrence suivante dans l’éditeur. |
| Simuler une erreur SSH après le début du transfert | Vérifier l’original, le nettoyage des fichiers temporaires, les deux presse-papiers et l’historique. |

### Critères d’acceptation VIEW · SVG et tableaux

Sur chacun des trois profils, ouvrir un fichier source avec des fins de ligne CRLF. Vérifier la commande d’aperçu en plein panneau, le retour au même onglet et la commande de partage de l’espace avec le code. En espace réduit, garder le basculement code / rendu accessible sans ajouter de barre au fichier fermé.

- **SVG.** Comparer les pixels après modification du fond sans sauvegarde. Annuler, activer le suivi, ouvrir un autre SVG puis une référence externe interdite. Vérifier que le dessin précédent disparaît. Le rendu mobile utilise le composant de Zed avec un moteur local limité à 2 048 pixels par côté, 50 000 nœuds XML et les polices embarquées. Les DTD, scripts, éléments `image`, `feImage` et `foreignObject` sont exclus.
- **Tableaux.** Vérifier les dimensions du CSV contenant une virgule entre guillemets. Sélectionner deux lignes et deux colonnes et contrôler la chaîne tabulée. Échap efface la sélection. Ajouter une ligne depuis le code, attendre 31 lignes puis annuler et en retrouver 30. Refaire le contrôle des dimensions en TSV, PSV, SSV, JSONL et NDJSON avec des champs manquants. Sortir d’une erreur de syntaxe JSONL avec le même raccourci. Contrôler les octets source à la fin.
- **Limites.** La grille refuse au-delà de 256 colonnes ou 150 000 cellules, y compris les cellules vides. Les plafonds réduisent le risque de saturation. La fluidité des gros fichiers, les gestes sur les en-têtes et les quatre postures restent à mesurer.

### Critères d’acceptation VIEW · Lecteur d’images

- Depuis Fichiers et l’ouverture rapide, ouvrir une image en local, via Ce Mac et via SFTP manuel. Vérifier le format détecté, les dimensions, le poids et le contenu du premier rendu, avant toute interaction.
- Afficher le fichier entier sans agrandir une petite image. Déplacer la vue au doigt et ajuster le zoom autour du point de pincement. Les cinq commandes de Zed doivent être utilisables sur le clavier externe. Un recentrage arrête l’inertie du geste précédent.
- Déplacer les commandes dans la bande disponible du Duo, sans recouvrir l’heure. Garder une seule série de commandes. À la rotation, recalculer la vue ajustée et préserver un zoom manuel.
- Vérifier les GIF et WebP animés, la transparence et les changements de thème. Tester des fichiers corrompus, tronqués, trop grands et inaccessibles. Le lecteur ne peut ni remplacer un brouillon, ni écrire des pixels dans un fichier texte.
- Fermer puis rouvrir le lecteur. Vérifier la libération de l’image, la désactivation du geste et le retour au bon document. Pour la parité complète, ajouter la conservation des onglets d’images et la prise en compte des changements sur disque.

### Critères d’acceptation VIEW · Aperçu Markdown

- Ouvrir un guide local, puis distant, afficher le rendu seul et revenir au même éditeur. Garder la sélection, les fins de ligne et l’historique.
- Modifier le brouillon en vue partagée. Le rendu doit refléter la dernière version, même après changement d’onglet. Refuser toute interaction issue d’un rendu périmé.
- Toucher le titre, une ancre et une tâche. Vérifier la position source, la section atteinte et l’annulation de la coche. Seul un enregistrement explicite peut modifier le fichier du scénario.
- Suivre un lien relatif encodé dans le projet. Refuser les chemins hors racine et les URL externes. Ne déclencher aucune requête d’image réseau.
- Replier et déplier dans les deux orientations, avec et sans clavier. Garder la source et le rendu accessibles même si un seul tient à l’écran. Distinguer les tests de géométrie des manipulations réelles.

### Critères d’acceptation FIND · Chercher et remplacer dans le fichier

| Situation | Résultat requis |
| --- | --- |
| Ouvrir la recherche avec une sélection active | Conserver ses limites pendant la navigation et les remplacements. Rendre la portée visible et permettre de l’enlever. Une sélection vide ne doit jamais élargir implicitement une demande de remplacement. |
| Changer le motif ou modifier le document pendant une recherche longue | Écarter les résultats du motif, de la version ou de l’onglet précédent. Bloquer les transformations tant que l’index est incomplet. |
| Utiliser une assertion arrière suivie d’une capture puis le remplacement `$1ème` | Reproduire le résultat du moteur de Zed 1.34. Garder les accents et les caractères non BMP. |
| Remplacer toutes les occurrences puis annuler | Modifier seulement le brouillon. Une seule annulation restaure le texte et son état propre. Vérifier les octets du fichier original en local et à distance. |
| Ouvrir les options sur le Duo | Garder les deux flèches accessibles et le menu repliable. Réserver la seconde ligne au remplacement à la demande. |

### Critères d’acceptation FIND · Chercher dans un dossier

| Sélection ou geste | Résultat requis |
| --- | --- |
| Sélectionner un dossier puis déclencher **Chercher ici** ou ⌥⇧⌘F | Reprendre le dossier exact depuis `project_panel::NewSearchInDirectory`. Rendre son chemin visible dans la recherche. Interroger les descendants et les brouillons correspondants. |
| Sélectionner un fichier du projet | Cibler son parent. Depuis un fichier à la racine, retrouver le périmètre du projet entier. |
| Utiliser deux dossiers voisins nommés `zone [a], !b` et `zone [a], !b2` | Limiter la lecture au premier sous-arbre. Combiner les règles d’exclusion héritées et les filtres choisis par l’utilisateur, sans interpréter le nom sélectionné comme un motif. |
| Préparer des remplacements puis retirer la limite de dossier | Abandonner l’aperçu, invalider les réponses en vol et relancer une simple recherche. Ne modifier aucun fichier en élargissant la portée. |

### Critères d’acceptation FILE · Corbeille et historique des créations

**Implémentation partielle.** L’[historique du panneau Projet](zed/crates/project_panel/src/undo.rs) traite une copie comme une création et un déplacement comme un renommage. L’inverse d’une création met l’élément à la corbeille. Le rétablissement restaure ce même élément. Les [tests du bureau](zed/crates/project_panel/src/tests/undo.rs) distinguent cette suite de la suppression définitive et de la restauration Git.

| Situation à reproduire | Résultat requis |
| --- | --- |
| Créer, déplacer, copier, annuler deux fois puis rétablir deux fois | Retirer d’abord la copie, puis inverser le déplacement. Le rétablissement doit retrouver les octets mis à la corbeille, y compris si l’original a changé depuis. |
| Annuler la création d’un fichier dont le texte a été modifié dans deux vues | Identifier le brouillon, permettre l’annulation de la demande et vérifier que le fichier, le texte non enregistré, la sélection et la position dans l’historique sont conservés. Une perte de texte exige un choix explicite. |
| Demander `project_panel::Trash` sur un dossier contenant des fichiers ouverts | Identifier le dossier et les modifications non enregistrées avant confirmation. Restaurer l’arborescence et son contenu. Utiliser une identité de récupération liée au projet et indépendante du nom affiché. |
| Un fichier homonyme apparaît pendant la restauration | Refuser le remplacement. Conserver l’élément récupérable et proposer de résoudre le conflit. Le résultat ne doit modifier aucun autre projet ou profil SSH. |
| Sélectionner une racine, un parent et son enfant dans une opération multiple | Exclure les racines et ne traiter chaque sous-arbre qu’une fois. Pour un succès partiel, signaler les erreurs par entrée et limiter le retour arrière aux changements confirmés. |
| Le stockage distant ne dispose pas d’une corbeille utilisable | Signaler la limite de restauration. Garder `project_panel::Delete` explicitement distinct. Une absence de réponse ne suffit pas pour conclure à une suppression ou à une restauration. |
| Afficher un nom avec espaces, accents, crochets ou signes de mise en forme | Rendre le vrai nom en texte littéral dans le menu, la confirmation et les erreurs. Tester Annuler au toucher, Échap au clavier et un changement de posture pendant la confirmation. |

## 9. Mesure actuelle et historique des essais

L’[inventaire hors ligne](spec/Parite.html) se filtre par lot, famille, nom, version et présence dans le registre. Son [export CSV](spec/actions.csv) conserve les identifiants. Le [mode de génération](spec/README.md) précise les sources et les limites.

| Ensemble observé | Nombre | Lecture |
| --- | ---: | --- |
| Zed 1.34.0 compilé sur le Mac | 1 401 | Référence principale |
| Zed 1.32.0 installé sur le Mac | 1 399 | Compatibilité, dont cinq identifiants absents de la 1.34 |
| Union des deux bureaux | 1 406 | Sept identifiants présents seulement en 1.34 côté bureau |
| Simulateur iOS | 1 039 | 1 034 identifiants partagés avec la 1.34 et cinq propres au port |
| Identifiants 1.34 absents du registre mobile | 367 | Rechercher aussi les adaptations existantes avant de conclure à une fonction manquante |
| Au focus d’un fichier texte | 398 | Actions annoncées dans le contexte GPUI testé. La présence d’un gestionnaire ne garantit pas la parité du résultat. |
| Menu des commandes d’édition | 126 | Identifiants d’édition directement associés aux commandes de la palette. Les boutons de panneaux sont comptés séparément dans leurs parcours. |
| Manuel de la 1.34 | 348 entrées de réglages et 190 pages indexées | Certaines entrées se répètent dans des sections différentes. Le catalogue d’extensions évolue indépendamment. |

**Fiche à renseigner par action.** L’identifiant stable du contrôle est le couple version et nom complet de commande. Pour chaque variante d’arguments et contexte applicable, consigner le projet, le fichier initial, la sélection, la posture, le mode de saisie, l’effet observé sur le bureau, l’effet observé sur iOS, les effets interdits, l’annulation et les pièces de preuve. Conserver séparément les résultats « nominal », « refus » et « interruption ». Les familles proposées automatiquement par espace de noms restent à réviser individuellement. Les actions créées à la volée par une extension ou dépendantes d’un service doivent être ajoutées lors du test du service.

Les chiffres ci-dessus décrivent la dernière mesure. Les notes suivantes conservent les résultats obtenus au moment de chaque livraison.

### Première livraison locale du lot 0

| Contrôle | Résultat dans le simulateur au commit `a965989` | Reste ouvert |
| --- | --- | --- |
| REC · checkpoint | Un journal par document conserve la dernière version écrite en arrière-plan. Enregistrement et abandon nettoient le journal. Une frappe pendant la sauvegarde reste récupérable. | Afficher la révision durable et le retard éventuel. Tester arrêt pendant écriture, mémoire faible et volume plein. |
| REC · reprise | Après arrêt du processus, deux fichiers homonymes, un local et un issu d’un contexte SSH simulé, sont récupérés dans un nouveau projet. Les octets CRLF, LF et Unicode correspondent. L’original modifié reste intact. Un journal corrompu est conservé. | Reconnexion SSH réelle avec conflit, sélection par document, comparaison et fusion, conservation des chemins et des sélections, validation de la protection des sauvegardes système. |
| CMD · inventaire | Les tests du registre et de construction du menu réussissent. Les raccourcis UIKit d’enregistrement, annulation et rétablissement passent sur simulateur. | Vérifier les effets par commande, le focus, les conflits et le matériel. |
| GIT, AGENT, REM, EXT · non-régression | Git local et Mac jumelé de test, appel à un modèle local, SFTP de test, installation et relance hors ligne des thèmes et de HTML, exécution des contrôles HTML. | Les parcours complets de la matrice restent ouverts. Un test de modèle sur un fichier ne valide pas un agent autonome multifichier. |

**Décision de livraison.** Le port reste expérimental pour des données de travail. Le test de reprise utilise le code de l’éditeur et la méthode de récupération du panneau, sans interaction tactile avec le bouton. Les quatre postures, la protection des données sur matériel et le serveur distant complet exigent encore leurs preuves sur ce build.

### Palette de commandes du lot 0 · `ea637b2`

Le tableau précédent garde la mesure initiale de 19 actions. L’[inventaire actuel](spec/Parite.html) retient 126 commandes d’édition, dont 107 accessibles dans sept groupes repliables. Les 295 actions déclarées par GPUI avec le focus dans un fichier texte incluent aussi des opérations liées à des services externes. Un gestionnaire enregistré peut n’avoir aucun effet tant que son service est absent.

| Contrôle | Vérification réalisée | Couverture restante |
| --- | --- | --- |
| CMD · accès | Vérifier les 126 identifiants distincts dans le contexte du fichier texte. Filtrer par nom Zed, libellé et abréviation. Vérifier le groupe de tri et la destination Git. | Effet de chaque commande sur différents langages, en lecture seule et en cas de changement de projet. |
| CMD · parité avec le bureau | Ouvrir trois lignes « bravo », « alpha », « bravo ». Trier sur les trois lignes, passer la première en majuscules ou modifier les deux occurrences de « bravo ». Comparer les résultats au test `test_duo_palette_reference` sur Mac. Annuler sur Duo et vérifier le retour au texte initial. | Mesurer les positions de toutes les sélections et l’historique sur chaque plateforme. Étendre les contrôles aux autres commandes et aux arguments personnalisés. |
| KEYS · navigation | Envoyer ⇧⌘P, ↓, ↑, Entrée et Échap dans la chaîne de réponse UIKit du simulateur. Exécuter après disparition de l’éditeur dans la disposition compacte. Vérifier le retour du focus et la conservation du texte après fermeture. | Clavier physique, composition multilingue et changement de posture en cours de navigation. |
| DUO · ergonomie | Contrôler l’affichage du résultat actif avec le clavier logiciel sur simulateur. Les groupes limitent la hauteur initiale de la liste. | Vérifier les quatre postures sur cette révision, le lecteur d’écran et les tailles de texte agrandies. |

Le filtre inclut aussi des raccourcis vers les panneaux et les opérations sur les fichiers. Le compteur de 126 concerne exclusivement les actions d’édition. Le classement personnalisé par historique, les profils de touches, les commandes avec arguments personnalisés et les intégrations de projet restent ouverts. La parité de la palette et les seuils de livraison demeurent à valider.

### Contrôle de source par bloc · `1c19451`

**Parcours GIT.** Le panneau distingue l’index des modifications sur disque. Un bloc du diff peut être ajouté à l’index ou retiré. La liste est recalculée après l’opération. Le fichier de travail, les blocs non sélectionnés et les autres éléments de l’index doivent rester intacts. Le commit continue de valider la totalité de l’index.

**Frontière de confiance.** L’hôte du dépôt calcule les blocs avec libgit2. La requête indique le chemin, le sens, la révision du dépôt et l’empreinte du bloc. L’hôte reprend le verrou de l’index, vérifie la révision et retrouve les octets à partir du diff recalculé. Aucun contenu de remplacement envoyé par le client n’est utilisé. La publication de l’index passe par un renommage atomique. Un verrou existant laisse l’opération en attente d’une nouvelle tentative manuelle.

**Preuves obtenues.** Sur le simulateur, deux appuis sur les boutons du diff ajoutent puis retirent un bloc. Sur le Duo et via le sous-système SSH du Mac de test, deux blocs du même fichier sont traités séparément. La suite du Mac vérifie avec Git les octets de l’index, l’ancien travail déjà indexé, le contenu du commit, les modes exécutables, les fins de ligne et les décalages après insertion ou suppression. Un verrou existant, un sens inversé ou une empreinte devenue invalide entraînent un refus.

**Limites ouvertes.** Seuls les diffs complets des fichiers texte suivis modifiés sans changement de mode proposent des boutons par bloc. Il reste à couvrir la sélection ligne par ligne, les diffs volumineux, les changements non enregistrés, les conflits, les profils SSH génériques avec serveur distant, les interruptions en cours d’écriture et les quatre postures sur cette révision. La revue de code d’un agent avec acceptation par bloc reste distincte de l’indexation Git.

### Agent · revue de plusieurs fichiers · `0467064`

**Parcours AGENT.** Le fil appartient à l’onglet actif. L’utilisateur peut joindre d’autres onglets ouverts du projet pour une question ou une modification. La sélection est consommée lors de l’envoi. Les quatre derniers échanges accompagnent la requête et peuvent citer les fichiers joints. Le panneau affiche le serveur choisi avant envoi. Un nouveau fil permet de repartir sans historique.

**Contrat de réponse.** Un seul fichier conserve le format bloc de code. Pour plusieurs fichiers, le modèle doit renvoyer du JSON avec un identifiant numérique fourni et le texte du fichier pour chaque changement. L’application rejette les identifiants hors sélection ou répétés, les chemins imposés par la réponse, les réponses interrompues, les remplacements vides et les diffs trop longs. Un fichier omis reste inchangé. Le total des textes envoyés est limité à 32 Kio. Les aperçus acceptent au plus 400 lignes et 64 Kio.

**Décision et récupération.** Les blocs séparés par le diff sont cochés par défaut. Le compteur reste visible pendant la revue. Avant la première édition, vérifier pour chaque fichier retenu l’identité de l’onglet, le chemin, le contenu envoyé, le droit de modification et l’absence de composition en cours. Un échec bloque l’ensemble de la sélection. Appliquer les changements dans une transaction d’édition par fichier. L’utilisateur garde la main sur chaque enregistrement et chaque opération Git. Une annulation porte sur un seul onglet.

| Contrôle | Résultat observé |
| --- | --- |
| Contexte | Sur trois onglets synthétiques ouverts, le fichier actif et le seul fichier joint composent la requête. Le modèle local Qwen renvoie les deux modifications Python attendues. |
| Refus | Un identifiant de proposition périmé, un changement dans le second document, sa protection en écriture ou la réouverture sous le même chemin bloquent l’application. Le premier texte est préservé. |
| Revue tactile | Une proposition de test sur deux fichiers Rust est affichée sur Duo. L’appui sur le premier bloc l’exclut. Après validation, seul le thème change. Annuler restaure le texte initial. |
| Calcul des blocs | Les tests Rust couvrent les lignes répétées, UTF-8, les fins de ligne, des changements séparés dans un fichier et les réponses ambiguës ou non autorisées. |

**État lors de cet essai.** Cette révision ne conserve pas encore les conversations après fermeture et attend la réponse entière. Les sections sur les fils et les réponses progressives décrivent les évolutions suivantes. La modification de documents non ouverts, l’agent ACP, les outils et autorisations, l’annulation groupée, les conflits avec un agent concurrent, les longs contextes et les quatre postures restent à valider. Le test du modèle et le test tactile sont deux scénarios distincts. La capture montre le scénario tactile déterministe.

### Recherche et remplacement dans le projet · `8824405`

**Parcours FIND.** Utiliser le bouton de recherche du panneau Fichiers, la palette ou ⇧⌘F dans l’éditeur. Chercher dans le projet en respectant les règles des fichiers `.gitignore` et `.ignore` sur disque, avec une option pour les inclure. Les onglets ouverts remplacent le texte des chemins rencontrés par celui du brouillon. Une recherche distante utilise une session SFTP et analyse le texte sur le Duo. Les correspondances indiquent chemin, ligne et colonne en caractères Unicode. L’ouverture vérifie l’empreinte du contenu normalisé avant la sélection.

**Remplacement.** Le texte est littéral par défaut. Les regex Rust permettent des groupes capturés. Chaque aperçu montre une occurrence avec son contexte. Cocher les occurrences puis appliquer. Un fichier fermé est lu à nouveau. Pour un onglet présent pendant la recherche, vérifier son identité et son texte. Préparer tous les documents avant la première transaction. Si un fichier n’est plus disponible, a changé ou ne peut pas être modifié, arrêter la sélection entière. Chaque onglet concerné reçoit une seule transaction annulable. L’enregistrement et la vérification des conflits sur disque restent séparés.

| Contrôle | Résultat observé |
| --- | --- |
| Local et SSH | Recherche regex dans deux fichiers sous un sous-dossier temporaire. Vérification des deux chemins, du motif retrouvé et de la ligne 14 dans chaque fichier. |
| Duo compact | Envoi de ⇧⌘F via UIKit. Une requête en cours est remplacée. Un fichier ignoré et un fichier exclu par motif sont écartés. Le résultat du brouillon inclut le texte non enregistré. Un appui sélectionne le bon intervalle UTF-16 après un emoji et une fin de ligne CRLF. Un texte modifié provoque un refus de sélection. |
| Remplacement local | Trois fichiers, quatre occurrences, trois retenues. Une écriture externe sur le dernier fichier bloque toutes les modifications. Au second essai, le bouton Appliquer change les trois onglets et préserve l’occurrence exclue. Vérification de l’annulation par fichier et des octets sur disque. |
| Moteur | Tests Rust des accents, mots entiers, casse, filtres, regex invalide, groupes capturés, remplacement littéral et plafond de résultats. |

**Inventaire.** Le registre du Duo contient désormais 691 actions, dont 296 déclarées avec le focus dans un fichier texte. `zed_mobile::FindProject` s’ajoute aux commandes locales. Les 685 identifiants partagés avec la 1.34 et les 126 commandes d’édition du menu restent inchangés. L’union des trois registres contient 1 412 identifiants.

**Limites à lever.** Comparer directement avec les résultats de Zed sur le même corpus de référence, y compris les regex avancées, la configuration du projet et les chemins ignorés. Tester le remplacement bout en bout sur SSH, la reprise après coupure et les quatre postures. Étendre l’historique des recherches, les sélections et l’annulation groupée. Les limites actuelles du parcours sont documentées dans le guide. Les résultats d’un parcours incomplet sont signalés. Aucun test de cette révision ne certifie la parité complète du moteur.

### Navigation et remplacement distant · `0db2a00`

**Parcours NAV.** Depuis Fichiers ou ⌘P, saisir un nom, des fragments de chemin ou un chemin avec une position. L’index est reconstruit à l’ouverture pour le projet courant en réutilisant les règles d’exclusion et les contrôles de chemin du stockage. Pour SSH, le parcours utilise une seule session SFTP et lit les entrées de dossiers et les règles d’exclusion. Le contenu du fichier cible est chargé à la confirmation si son onglet n’est pas ouvert. La liste donne le nom et le dossier pour distinguer des fichiers homonymes. Une recherche vide privilégie les derniers fichiers consultés.

**Commandes du bureau.** L’interface consomme directement `file_finder::Toggle`, `go_to_line::Toggle`, `pane::GoBack`, `pane::GoForward` et `pane::DeploySearch`. Le sélecteur utilise le classement des chemins de `fuzzy_nucleo` et le parseur `PathWithPosition`. Les positions suivent les caractères de la ligne puis la conversion du buffer vers les octets. L’historique conserve les ancres de la sélection principale pour un document ouvert et les positions de ligne et colonne de secours pour un onglet rouvert.

| Parcours | Vérification réalisée |
| --- | --- |
| ⌘P | Requête abrégée, classement de cinq résultats, homonymes, règle d’exclusion et inclusion explicite, historique, flèches, Échap et Entrée dans la chaîne de réponse UIKit. Réutilisation de l’onglet sans doublon. |
| ⌃G et plages | Colonne après un emoji, déplacement absolu et relatif, sélection des lignes 1 à 2 par suffixe de chemin. Vérification des plages UTF-16 et du texte inchangé. |
| ⌃− et ⌃⇧− | Revenir à la sélection après une insertion de trois caractères en amont. Vérifier son décalage. Annuler l’insertion, avancer, fermer la cible puis revenir dans un nouvel éditeur à la sélection mémorisée. |
| ⇧⌘H | Ouvrir le formulaire de remplacement via UIKit. Confirmer le motif avant le remplacement. Vérifier le refus en cas de conflit puis le choix des occurrences et l’annulation par document. |
| NAV, FIND et REM sur le Mac | Ouvrir avec le sélecteur un fichier du dossier temporaire du Mac. Remplacer par groupe capturé dans ce brouillon et un fichier fermé. Relire les originaux par SFTP avant enregistrement. Enregistrer chaque onglet et contrôler le contenu exact, les accents et les CRLF après relecture. |

**Mesure au commit `0db2a00`.** 690 actions du simulateur, 685 communes avec la 1.34 et 300 annoncées dans le contexte du fichier texte. L’ancien identifiant mobile `zed_mobile::FindProject` a été remplacé par la commande Zed existante `pane::DeploySearch`. L’inventaire contient 1 411 identifiants distincts sur les trois registres. Le menu garde 126 commandes d’édition.

**Reste ouvert.** Tester le clavier physique, les quatre postures, les sélections multiples, le défilement exact au retour, l’historique persistant et la reconnexion en cours de navigation. Le classement limite la liste à 100 fichiers. Le parcours de fichiers conserve les limites de taille des dossiers et de temps de la recherche. Les signets et les références sémantiques restent à couvrir. Le suivi du plan et des symboles figure dans la section suivante. Le contrôle SSH utilise le Mac jumelé de test et ne certifie pas le serveur distant officiel.

### Plan du fichier et symboles du projet · `dafd666`

**Parcours NAV et LANG.** Le menu du langage et la palette donnent accès aux deux commandes. ⇧⌘O reprend le raccourci de Zed pour `outline::Toggle`. La liste de projets reste accessible par Projets. ⌘T utilise `project_symbols::Toggle`. Le sélecteur remplace temporairement l’espace de travail en largeur compacte et s’ouvre dans le volet latéral en largeur suffisante. La ligne sélectionnée occupe la largeur du volet. Le clavier virtuel peut être masqué sans abandonner la liste.

**Contenu attendu.** Le plan reprend les règles `outline.scm` du dépôt pour Rust, JavaScript, TypeScript, TSX, Python, Go, C, JSON, CSS et YAML. HTML dépend des règles de l’extension installée. Le moteur `language::Outline` de Zed filtre les noms et leur contexte. Chaque résultat affiche sa ligne et, dans le projet, son chemin. Une requête vide conserve la hiérarchie. Dans le plan, elle privilégie la déclaration qui contient le curseur. Une requête telle que `Cache chrg` peut faire apparaître le parent et sélectionner directement la méthode.

| Cas | Contrôle sur simulateur |
| --- | --- |
| Plan dans un brouillon Rust | Déclencher ⇧⌘O par UIKit. Vérifier cinq entrées, la profondeur des méthodes, la sélection après filtrage par parent et la position UTF-16 exacte après Entrée. Le fichier sur disque reste inchangé. |
| Projet local | Déclencher ⌘T. Vérifier la priorité du brouillon, l’exclusion via `.ignore` et la présence d’un fichier Python fermé. Toucher la méthode dans la ligne rendue, vérifier le chemin et la position après un emoji. |
| Résultat périmé | Modifier le fichier fermé après indexation. L’app peut ouvrir la nouvelle version, mais doit refuser le saut, indiquer le conflit et ne rien réécrire. |
| Projet du Mac | Sur le serveur QA jumelé, rechercher une fonction accentuée après remplacement dans deux fichiers CRLF, dont un fermé. Contrôler les deux chemins et numéros de ligne obtenus via SFTP. |

**Limites de la recherche.** La lecture SSH transfère le contenu des fichiers admissibles vers le simulateur. L’index est temporaire et sa construction peut s’arrêter à 1 000 fichiers, au seuil de 16 Mio lus, à 10 000 entrées parcourues ou après 15 secondes de parcours. L’extraction est bornée à 12 000 entrées, à 512 Kio de libellés, à une profondeur de 32 et à 1 024 octets par libellé. Le panneau signale une analyse partielle. Le classement filtré retient au plus 100 correspondances avant réinsertion des parents. Les exclusions s’appliquent aux fichiers du projet, y compris les onglets ouverts. Le plan du document peut s’utiliser indépendamment de ce parcours.

**Mesure au commit `dafd666`.** GPUI annonce 302 actions au focus de l’onglet texte du simulateur, dont les deux commandes de navigation, sur 690 enregistrées. La présence d’un gestionnaire ne garantit pas la disponibilité de son contenu pour tous les langages.

**Parité encore ouverte.** Comparer chaque grammaire sur un corpus partagé avec le bureau. Vérifier le classement sur les grands dépôts, l’aperçu au survol de la sélection, la restauration au repli et les quatre postures. La recherche structurelle actuelle ne couvre ni les données de `workspace/symbol` fournies par les serveurs de langage ni la résolution des références, des définitions et des appels. Tester ces fonctions sur des symboles homonymes dans des modules distincts et des dépendances externes.

### Navigation sémantique du Mac jumelé · `56eaf0c`

**Périmètre NAV, LSP et REM.** Depuis un fichier du profil Ce Mac, sélectionner un identifiant ou y placer le curseur. L’action utilise la position de la sélection principale. Le serveur installé par Zed Desktop reçoit une requête LSP sur une copie de travail temporaire. BasedPyright 1.40.2 traite Python et vtsls 0.3.0 traite TypeScript et JavaScript. Le service utilise Node 26.14.0 dans la configuration vérifiée. Le plan du fichier et le sélecteur ⌘T continuent de fonctionner indépendamment de ce service.

| Commande Zed | Critère contrôlé |
| --- | --- |
| `editor::GoToDefinition` | Déclencher F12 sur l’usage ajouté à un brouillon Python après un emoji. Ouvrir la fonction d’un second fichier en CRLF, placer le curseur sur son nom et revenir à la position exacte du brouillon. |
| `editor::FindAllReferences` | Déclencher ⌥⇧F12. Retrouver la déclaration, deux imports et deux appels dans trois fichiers. Ignorer une fonction homonyme sans lien. Filtrer par chemin et texte, ouvrir la cible et vérifier que seul le nom est sélectionné. Relire le fichier d’origine inchangé via SFTP. |
| `editor::GoToTypeDefinition` | Déclencher ⌘F12 pour une instance TypeScript. Le nom global `Cache` est également déclaré dans les bibliothèques du navigateur. Vérifier la mention de réponse partielle et la présence du seul résultat du projet. Confirmer le choix et contrôler la position. Le test du Mac vérifie aussi le cas où le type exporté appartient au seul module local. |
| `editor::GoToImplementation` | Déclencher ⇧F12 sur le type TypeScript, vérifier l’arrivée sur le nom de la classe concrète. |
| `editor::Hover` | Envoyer l’action GPUI depuis l’éditeur TypeScript. Contrôler le contenu renvoyé pour la classe et le texte du document intact. Vérifier aussi la signature Python sur le Mac. |

**Transport et données.** Le client appelle le sous-système SSH `zed-navigation` sur la session jumelée. Le Mac vérifie l’identité du projet et limite les méthodes aux opérations intégrées. Les cinq commandes de navigation du tableau sont complétées par le renommage décrit ci-dessous. Les onglets ouverts du même groupe sont envoyés au Mac pour superposer les modifications non enregistrées. Les fichiers fermés sont lus sur le Mac. Les tests vérifient le refus des chemins hors du dossier, des liens, des requêtes arbitraires et de l’exécution par shell. L’application contrôle le chemin, l’empreinte du texte normalisé et les bornes UTF-8 d’une destination avant de déplacer le curseur. Une réponse arrivée après fermeture du panneau ne doit pas rouvrir le document.

**Limites mesurables.** Requête de 4 Mio, réponse de 2 Mio, 300 emplacements au plus. Une analyse à la fois, délai de 16 secondes sur le Mac. Le parcours admet au plus 10 000 entrées, 1 000 sources de la même famille, 2 Mio par fichier et 16 Mio au total. Les fichiers cachés, les liens, les configurations et les dépendances installées du projet sont exclus de la copie. Le parcours ne lit pas les règles `.gitignore`. Les répertoires `node_modules`, `target`, `venv` et `__pycache__` sont exclus. Le projet TypeScript reçoit une configuration temporaire commune. Ce mode peut omettre des symboles ou résoudre différemment des alias et dépendances.

**Écarts à suivre.** Le profil de test est limité à la boucle locale Mac et simulateur. La navigation sémantique des projets iPhone et des profils SSH génériques reste ouverte. Le cas Rust sur Ce Mac est détaillé plus bas. Vérifier JavaScript, JSX et TSX séparément. Poursuivre les essais de clavier physique et de posture, les dossiers volumineux, les sessions persistantes, les interruptions, la prise en charge des configurations et l’intégration avec le serveur distant officiel. Complétion, diagnostics en continu et corrections de code restent dans le lot LSP. Les diagnostics à la demande sont détaillés plus bas. Le renommage fait l’objet du suivi suivant.

### Renommage multifichier et enregistrement groupé · `22752de`

**Parcours LSP.** F2 ou `editor::Rename` lance `textDocument/prepareRename` depuis la sélection principale du fichier sur Ce Mac. L’app sélectionne le nom indiqué par le serveur. Saisir un nouveau nom, puis demander un aperçu. Le Mac revalide le symbole et demande `textDocument/rename`. Les éditions du serveur sont présentées par chemin et par ligne, y compris les alias et propriétés abrégées. Modifier le nom invalide l’aperçu. Annuler abandonne la proposition. **Renommer** applique les modifications dans les brouillons, sans sauvegarde implicite.

**Intégrité.** L’app accepte les éditions de texte LSP au format `changes` ou `documentChanges`. Les opérations de création, de déplacement et de suppression de fichier sont exclues. Une réponse partielle, un emplacement hors projet, un chevauchement, une plage invalide ou un volume dépassant 12 fichiers ou 300 modifications font échouer le renommage. Le client relit les fichiers fermés, compare les empreintes des contenus et contrôle les plages et droits des éditeurs avant modification. Le contrôle des fichiers ouverts porte sur le texte de l’onglet. La vérification de leur version sur disque a lieu à l’enregistrement.

**Historique.** Les transactions d’édition natives sont liées par identifiant de document et identifiant de transaction. ⌘Z et ⇧⌘Z agissent ensemble sur tous les onglets tant que la transaction est au sommet de chaque historique et que tous les éditeurs sont disponibles. Sinon, le traitement habituel de l’onglet actif reprend. Au plus 32 groupes sont mémorisés dans la session du projet.

**Parcours DOC.** ⌥⌘S ou `workspace::SaveAll` prend un instantané des onglets modifiés du projet, contrôle tous les originaux, puis écrit chaque fichier dans l’ordre des onglets. Les contrôles de contenu, de dossier et de permissions sont renouvelés à l’écriture. Une interruption après la première écriture peut laisser un lot partiellement enregistré. Seules les versions confirmées sont marquées comme enregistrées. Les autres brouillons doivent rester visibles et disponibles à la reprise.

| Essai | Résultat vérifié |
| --- | --- |
| Python sur Duo et Ce Mac | F2 depuis un brouillon après un emoji. Cinq modifications sur trois fichiers. Un homonyme dans un quatrième fichier reste intact. Modifier un fichier fermé après l’aperçu, vérifier le refus sans nouvelle modification puis recalculer. Toucher Renommer et vérifier les textes des trois onglets après annulation, rétablissement et nouvelle annulation. |
| TypeScript sur Duo | Envoyer `editor::Rename` puis `editor::ConfirmRename` depuis GPUI. Vérifier deux modifications proposées par vtsls, invalider l’aperçu en changeant le nom puis annuler sans toucher au document. |
| Serveur du Mac | Vérifier le renommage Python vers un nom accentué, l’alias local TypeScript, la conservation de la clé d’objet abrégée, les identifiants invalides et le refus des réponses incomplètes ou ambiguës. |
| Enregistrement SSH | Relire les originaux avant enregistrement, rétablir les modifications, envoyer ⌥⌘S dans UIKit. Relire les quatre fichiers et comparer contenu, fins de ligne et absence de modification de l’homonyme. |
| Enregistrement local | Simuler un conflit sur le deuxième fichier, vérifier que les deux originaux sont intacts, puis modifier le brouillon en cours de transfert. Contrôler que la dernière saisie reste à enregistrer, réessayer et relire le résultat CRLF et UTF-8. |

**Mesure au commit `22752de`.** 306 gestionnaires annoncés au focus texte sur 690 actions enregistrées. Les ajouts sont `workspace::Save`, `workspace::SaveAll`, `workspace::SaveAs` et `workspace::SaveWithoutFormat`. Les actions de renommage figuraient déjà dans le registre. Le nouveau parcours les rend utilisables dans le contexte jumelé testé.

**Reste ouvert.** Tester les profils SFTP ordinaires pour l’enregistrement groupé, les permissions changeant pendant les écritures, l’interruption réseau en milieu de lot et les quatre postures du Duo. Vérifier les configurations complexes, les projets Rust à plusieurs crates interdépendantes, les refactorisations avec déplacement de fichier et le comportement de l’historique après fermeture d’un onglet. Le renommage reste limité au sous-ensemble de sources accessible aux serveurs du Mac.

### Rust sur Ce Mac et indentation · `7783687`

**Périmètre.** Les six commandes de navigation et de renommage partagent les mêmes menus et raccourcis que pour TypeScript. Sur un fichier `.rs` du projet jumelé, le Mac lance le binaire rust-analyzer 0.3.3146 installé par Zed et attend la fin de son indexation. La liste de résultats et l’aperçu de renommage indiquent le périmètre des modules locaux.

**Construction du projet.** À partir des sources retenues et des onglets ouverts, le Mac génère un `rust-project.json` éphémère. Le service lit les noms, éditions et chemins de cibles des manifestes `Cargo.toml` admissibles jusqu’à 128 Kio. Les chemins déclarés ne peuvent sélectionner que des sources déjà admises. Un exécutable peut référencer la bibliothèque de son propre paquet. En complément, le service détecte les racines usuelles et prend le fichier actif comme racine en l’absence de racine parente. L’édition de repli est 2024. Les manifestes et la configuration du dépôt ne sont pas transmis à rust-analyzer. Le profil de bac à sable de macOS limite la lecture des fichiers du projet à la copie de travail et interdit le lancement de Cargo, rustc et des macros procédurales.

| Essai | Résultat vérifié |
| --- | --- |
| Duo et Mac jumelé | Insérer un appel contenant un emoji, vérifier l’indentation du brouillon, envoyer F12 et contrôler le curseur dans un second module CRLF. Revenir au point d’appel. Vérifier deux références. Utiliser F2, contrôler les deux modifications proposées puis confirmer et comparer les deux brouillons. Une fonction homonyme et son appel restent intacts. |
| Serveur par SSH | Lire la documentation et les références avec un manifeste non analysable. Contrôler une bibliothèque dont la racine est `src/clock.rs`, un réexport, la définition de type depuis l’exécutable et l’implémentation d’un trait. Exclure les sources de `target` et les liens vers l’extérieur. |
| Éditeur | Charger les requêtes `indents.scm` du dépôt pour Rust, JavaScript, TypeScript, TSX, Python, Go, C, JSON et CSS. Les dix grammaires embarquées, dont YAML, chargent également les règles `textobjects.scm`. Le parcours Rust vérifie la conservation des quatre espaces avant l’appel. |

**Limites.** La résolution ne couvre pas le graphe complet d’un workspace Cargo, la bibliothèque standard, les fonctionnalités conditionnelles du build ni les sources générées. Un renommage public peut laisser des usages dans d’autres crates. Le typage, les implémentations et le survol Rust sont vérifiés sur le serveur. Les trois parcours correspondants restent à rejouer dans l’interface du Duo. La vérification de l’indentation reste à étendre aux autres langages et postures.

### Diagnostics du fichier actif sur Ce Mac · `920a5f4`

**Parcours LSP.** Ouvrir un fichier avec le profil SSH jumelé. Demander **Diagnostics du fichier** dans la palette ou le menu du langage. L’action GPUI correspondante est `diagnostics::DeployCurrentFile`. La réponse apparaît dans le panneau rétractable existant. Les erreurs précèdent avertissements, informations et suggestions. Chaque entrée donne une ligne, une gravité, le producteur, le code éventuel, le message et un extrait de source. L’ouverture laisse le clavier fermé. Toucher le filtre pour chercher dans le chemin, le code, la catégorie, le message et la ligne de source. Sélectionner une entrée rejoint la plage d’origine.

**Éditeur.** Les annotations utilisent `language::DiagnosticSet` et le tampon de Zed. Les plages UTF-16 sont contrôlées après conversion en octets UTF-8. L’éditeur souligne un caractère voisin pour représenter une insertion de longueur nulle quand la ligne le permet. Le panneau conserve le point exact renvoyé par le serveur. F8 sans annotation lance l’analyse. Ensuite F8 et ⇧F8 utilisent la navigation native, qui écarte notamment les indications de code superflu. L’action `editor::ToggleInlineDiagnostics` est accessible depuis la palette du fichier jumelé.

**Gestion des résultats.** Une seule opération d’analyse à la fois sur le Mac. Les onglets de même famille remplacent en mémoire le contenu des fichiers correspondants de la copie temporaire. Une réponse arrivée après fermeture du panneau, déplacement du curseur ou modification des brouillons examinés est écartée. Modifier le contenu d’un onglet retire les annotations des fichiers ouverts du même groupe. Un nouveau contrôle explicite les recalcule. Au-delà de 300 éléments, la liste signale une réponse partielle. Les messages sont limités à 2 048 caractères chacun.

| Serveur | Comportement contrôlé |
| --- | --- |
| BasedPyright | Attendre la publication du fichier actif. Ignorer une publication pour un autre fichier ou une autre version. Vérifier la plage d’une affectation invalide dans un brouillon Python. |
| vtsls | Lancer les passes syntaxique, sémantique et de suggestions avec des commandes TypeScript fixes. Vérifier qu’une première publication vide ne masque pas les erreurs. Contrôler aussi un type importé d’un deuxième onglet non enregistré. Le client SSH ne peut pas fournir de commande arbitraire. |
| rust-analyzer | Attendre la fin de l’indexation avant d’ouvrir le fichier puis demander `textDocument/diagnostic`. Vérifier une incompatibilité de types et une erreur de syntaxe dont la plage est vide. |

**Essai sur Duo.** Dans un brouillon TypeScript, contrôler deux erreurs 2322 au-dessus de trois suggestions et les annotations natives. Vérifier l’absence de focus dans le filtre à l’ouverture. Toucher le filtre, vérifier la cible UIKit et chercher `prix 2322`. Toucher le résultat, vérifier la sélection après un emoji puis avancer deux fois avec F8 et revenir avec ⇧F8. Remplacer le contenu par du code valide. Vérifier l’invalidation, relancer l’action GPUI et contrôler une réponse vide sans échec. Vérifier aussi les plages natives des diagnostics Python et Rust dans deux autres onglets.

**Mesure.** Le simulateur enregistre 691 actions, dont 686 identifiants communs avec la version 1.34.0. Il en manque 715 dans le registre mobile. Au focus d’un document texte, 307 actions sont annoncées. Ces mesures décrivent la disponibilité des commandes. Chaque comportement reste à valider séparément.

**Reste ouvert.** Analyse continue et diagnostics de projet, synchronisation des modifications externes, corrections rapides, contrôle de l’affichage en ligne dans toutes les postures, vérification séparée de JavaScript, JSX et TSX, prise en charge des autres hôtes SSH et des projets locaux. Les diagnostics Rust restent limités au graphe local décrit ci-dessus.

### Critères d’acceptation LSP · corrections et indices

Les quatre actions ci-dessous sont enregistrées dans le binaire. L’ouverture et la confirmation de la liste sont partiellement couvertes sur le Duo plié. Les indices sont testés avec un et trois curseurs. Il reste à comparer les actions sur sélection, l’indicateur de ligne, les modifications multifichiers et les indices après changement de posture du téléphone. Comparer les résultats au bureau avec le même serveur, les mêmes fichiers et la même sélection. Inclure un caractère hors du plan multilingue de base avant la sélection pour vérifier les positions UTF-16.

| Commande et contexte | Geste et résultat attendus | Cas d’échec et retour |
| --- | --- | --- |
| `editor::ToggleCodeActions` dans un diagnostic | ⌘. ou le menu du langage ouvre la liste native sur la plage sélectionnée. Comparer les titres, le type d’action et la proposition préférée. Répéter depuis l’indicateur de ligne et la palette. | Une seconde invocation ou Échap ferme la liste. Une réponse arrivée après changement d’onglet ne doit pas l’ouvrir dans le nouvel éditeur. |
| `editor::ConfirmCodeAction` dans la liste | Entrée utilise la ligne sélectionnée. Le toucher cible la ligne indiquée par `item_ix`. Tester une correction locale, un import et une refactorisation sur deux fichiers. Résoudre les actions différées avec le même serveur. Comparer le diff et l’annulation. | Refuser un indice hors limites, un fichier en lecture seule ou une révision obsolète. Aucun brouillon ne doit être partiellement modifié. Distinguer une édition, une commande serveur et une tâche. |
| `editor::ToggleInlayHints` dans une vue de code | Afficher les indices de type et de paramètre aux mêmes positions que le bureau. Faire défiler, replier le Duo puis désactiver. Vérifier la disparition des indices dans la vue visée et la conservation des octets du document. | Le copier-coller, la recherche et la sauvegarde ne doivent pas inclure les annotations visuelles. Écarter les réponses périmées après modification ou déconnexion. |
| `editor::AcceptInlayHint` sur un indice modifiable | Pour une sélection puis plusieurs curseurs, résoudre les éditions proposées, appliquer le texte et annuler. Comparer contenu et curseurs au bureau. | Un indice sans édition possible demeure informatif. Vérifier les réponses vides, les plages en conflit et les réponses reçues après annulation. |

Références dans la révision du port — [Fournisseur et validation des corrections](zed/crates/editor/src/code_actions.rs), [affichage et acceptation des indices](zed/crates/editor/src/inlays/inlay_hints.rs).

### Critères d’acceptation LSP · formatage

Le [gestionnaire de Zed](zed/crates/editor/src/editor.rs) demande un projet pour formater. Dans le port actuel, l’éditeur de texte s’ouvre sur un tampon autonome. L’enregistrement de `editor::Format` au focus texte ne prouve donc pas que le serveur a reçu une demande. Le [port Duo](zed/crates/zed_ios/src/formatting.rs) intercepte les commandes de formatage du tampon autonome et envoie le brouillon au [service du Mac jumelé](paired_format.py). Le [formateur HTML](zed/crates/zed_ios/src/html.rs) suit son propre parcours.

| Commande | Critères de parité avec le bureau |
| --- | --- |
| `editor::Format` · ⇧⌘I | Utiliser le brouillon complet et les options effectives d’indentation du langage. Une seule transaction doit regrouper les changements. Vérifier la position du curseur, le défilement, le retour arrière et l’absence d’écriture automatique. Si le texte reste identique, préserver la pile de rétablissement. |
| `editor::FormatSelections` | Déterminer la disponibilité à partir du fournisseur de formatage par plage du tampon sélectionné. Comparer un curseur seul, une sélection inversée puis deux sélections après un emoji. Tester le découpage par tampon, les conflits entre éditions et l’absence de modifications hors cible sur le fichier témoin. |
| `workspace::Save` et `workspace::SaveWithoutFormat` | Comparer les modes manuel, à l’enregistrement et sur les lignes modifiées. Contrôler les espaces finaux, le dernier saut de ligne et les fins de ligne CRLF. Pour la sauvegarde sans formatage, vérifier l’absence de requête de formatage. Simuler une modification concurrente et un dépassement de délai. Préserver le brouillon le plus récent. |

**Références.** Les [tests du bureau](zed/crates/editor/src/editor_tests.rs) couvrent entre autres la lecture seule, l’absence du fournisseur de plages, la surcharge de la tabulation, les délais et l’annulation. Le filtre `cargo test --locked -p editor --features util/debug-embed --lib format_` a exécuté 40 tests sur le Mac. Dans les versions installées, vtsls annonce les deux capacités, rust-analyzer le document entier et basedpyright aucune des deux. Deux essais identiques sur un fichier TypeScript temporaire ont donné cinq éditions sur deux lignes pour le document et deux éditions sur la deuxième ligne pour sa sélection. Le fichier sur disque est resté intact. Le script de mesure est fourni dans l’archive des sources sous `logs/format-probe.py`. Ces mesures concernent le service Mac. Les [essais sur Duo](zed/crates/zed_ios/src/format_smoke.rs) contrôlent séparément le parcours iOS.

### Complétion native dans l’éditeur · `28e1005`

**Contrat d’interaction.** Les commandes restent dans le menu du langage et la palette. Le panneau se positionne près du curseur et se ferme après sélection ou avec Échap. Il garde des lignes de 44 points et limite sa largeur à celle de l’éditeur avec une marge de 16 points, jusqu’à 360 points. Il ne doit pas recouvrir l’horloge, les commandes latérales ou le clavier. L’utilisateur peut continuer à écrire pour filtrer les propositions. La validation par Entrée ou au toucher doit former une modification annulable sans enregistrer le fichier.

| Parcours | Accès et données | Contrôle effectué |
| --- | --- | --- |
| Mots du fichier | `editor::ShowWordCompletions`, ⌃⇧Espace. Recherche native dans le tampon, sans requête SSH. | Sur Duo, compléter `cafe` en `cafetière` après un emoji, valider par UIKit, annuler, vérifier le fichier original. |
| TypeScript sur Ce Mac | `editor::ShowCompletions`, ⌃Espace, puis accès automatique par point. | Sur Duo, importer un objet depuis un autre fichier. Contrôler le menu, les flèches et Échap. Continuer la saisie jusqu’à `panier.mont`, toucher le résultat et vérifier `panier.montant` puis l’annulation. Le test SSH séparé remplace la définition importée par un brouillon. |
| Python sur Ce Mac | BasedPyright sur le contenu modifié. | Sur Duo, compléter le nom de méthode dans un appel après un emoji et annuler. |
| Rust sur Ce Mac | rust-analyzer sur le graphe local. | Sur Duo, compléter une méthode en `Cart.price(n)`, contrôler la sélection exacte de `n` puis annuler. |
| JavaScript sur Ce Mac | vtsls avec la configuration du service jumelé. | Requête SSH et vérification de la plage de remplacement. Reste à tester dans le menu du Duo. |

**Traitement.** Le fournisseur GPUI utilise le tampon et les ancres de Zed. Après un point ou un double deux-points, une demande automatique attend 240 ms avant de solliciter le Mac. Les requêtes d’un même éditeur sont sérialisées. Avant d’afficher les résultats, le port vérifie le document actif, la version du tampon, le curseur et les brouillons de la famille de langages. Le service SSH limite la réponse à 300 suggestions et environ 1,9 Mo. Il conserve un remplacement par proposition et filtre les commandes et modifications annexes. Une suggestion peut insérer un extrait à paramètres. Les essais du service couvrent aussi les limites de taille de liste, les positions UTF-16 invalides et le rejet d’opérations annexes.

**Écarts à vérifier.** Les sessions de langage démarrent à chaque demande. Mesurer la latence sur un vrai réseau et dans un grand dépôt. Tester un changement de fichier ou de posture pendant une demande, la composition de texte, le défilement d’une longue liste, les touches physiques réservées par iOS, JSX et TSX, les quatre postures et VoiceOver. Imports automatiques, documentation détaillée à la demande et choix explicite entre insertion et remplacement restent ouverts. Le registre de commandes reste identique. Ce lot rend utilisables des actions déjà enregistrées.

### Bibliothèque d’extraits · `ac1acd9`

**Accès.** Depuis un fichier ouvert, choisir **Extraits de code…** dans le menu du langage ou dans la palette. La commande GPUI `snippets::ConfigureSnippets` rejoint le même écran. Les paramètres et la liste remplacent temporairement l’éditeur. Le filtre cherche les mots saisis dans les noms, préfixes et descriptions. Aucun bouton permanent supplémentaire dans l’en-tête. Le clavier propose ⇥ puis ⇤ pendant la saisie des champs. Les deux commandes UIKit Tab et ⇧Tab ne sont installées que dans un extrait actif. Le retour au document conserve ses sélections.

**Bibliothèque personnelle.** La portée globale est `snippets.json`. Le langage utilise le nom de portée Zed, par exemple `typescript.json`. Un fichier sans langage utilise `plaintext.json`. Les fichiers sont stockés sous `Library/Application Support/Zed/snippets` dans le conteneur iOS. Ils ne font pas partie des onglets transmis aux serveurs de langage. Le texte effectivement inséré dans un document distant suit les règles de ce document. L’éditeur d’extraits accepte le JSON avec commentaires, les listes de préfixes et les corps sur plusieurs lignes. Avant une écriture atomique, vérifier le format avec le fournisseur d’extraits de Zed et comparer la version lue à l’ouverture. Une erreur laisse l’éditeur de configuration ouvert. Limites par fichier de 256 Kio et 512 extraits, par préfixe de 128 octets et par corps de 128 signes dollar.

**Projet.** Une activation explicite lit le contenu courant d’un fichier `.zed/snippets/<portée>.json` ouvert dans le projet. Un nouveau projet démarre avec la bibliothèque personnelle. Une entrée personnelle garde la priorité sur un extrait de projet de même nom. Dans une même bibliothèque, la portée du langage prévaut sur la portée globale. La configuration du projet ne déclenche aucune exécution.

**Insertion.** Le port utilise le moteur de correspondance des préfixes de Zed et l’action d’insertion native pour la liste. Une correspondance sur les deux premières lettres peut ouvrir automatiquement le menu. Le moteur gère les plages liées, les choix, plusieurs curseurs et la position finale. Correction partagée avec le bureau pour une position finale vide directement après un champ, comme `$1$0`. La saisie dans le champ déplace désormais le curseur final sans sélectionner le texte ajouté.

**Vérifications.** Sur le simulateur, ouvrir par l’action GPUI, rejeter un JSON cassé et un extrait de 129 marqueurs, enregistrer deux portées puis les relire dans une nouvelle bibliothèque. Vérifier la séparation Rust et TypeScript. Taper `dec` après un commentaire avec emoji, valider la proposition, modifier un champ lié et parcourir les champs dans les deux sens via UIKit et les commandes tactiles. Contrôler le texte après le dernier point-virgule. Insérer une note sur deux occurrences et annuler. Filtrer avec `NIV`, toucher le résultat et choisir `warn`. Vérifier l’original sur disque. Activer et désactiver la portée projet. Sur Mac, les 30 tests ciblés de l’éditeur couvrent notamment les choix, l’indentation, le tri, la complétion mixte et la position finale adjacente.

**Reste ouvert.** Bibliothèques intégrées et extensions de snippets, variables nommées, actualisation automatique des fichiers de projet, ouverture du dossier dans Fichiers et reprise d’un brouillon de configuration après arrêt brutal. Vérifier le parcours sur SSH, les quatre postures, le clavier physique et VoiceOver. Le compte des identifiants absents du registre mobile passe à 714. Chaque commande enregistrée conserve ses propres critères de validation.

### Extensions d’extraits · `b874e62`

**Accès.** Dans Extensions, choisir Extraits puis Installer. Afficher la portée et le nombre d’extraits sous chaque extension dépliée. Dans un fichier modifiable, proposer Insérer… pour chaque portée. L’insertion explicite doit rester possible dans un texte brut et ne doit changer ni le langage du document ni les propositions automatiques des autres fichiers. Le filtre se trouve dans le panneau existant.

**Cycle de vie.** Le catalogue initial fusionne thèmes, HTML et extraits compatibles par identifiant. En cas d’échec du service d’extraits, afficher une erreur sans perdre les thèmes déjà chargés. Reconstituer la bibliothèque depuis les archives au démarrage, sans téléchargement. Conserver localement l’état désactivé d’un paquet d’extraits seul. Retirer un paquet actif ou inactif sans toucher aux autres sources. Dans la bibliothèque filtrée par langage, les noms personnels ont priorité sur les noms du projet puis sur ceux des extensions. Deux extensions peuvent proposer un même titre avec des préfixes différents.

**Critères vérifiés.** Installer depuis le catalogue Python Snippets 0.1.3 (44 extraits), Rust Snippets 0.1.0 (39) et TypeScript Snippets 0.1.0 (204). Utiliser le filtre et le bouton Installer au toucher pour Python. Insérer `ifm` par complétion, parcourir les champs et obtenir `from pathlib import Path`. Insérer puis annuler `let vec = vec![];` en Rust et `console.log()` dans TypeScript puis en texte brut. Désactiver Python, vérifier au lancement suivant que Rust reste disponible, réactiver Python, désinstaller les six extensions, dont Rust désactivé, puis réinstaller et relancer. Vérifier également Catppuccin, Tokyo Night et le module HTML.

**Complétion sur le Mac jumelé.** Pour une demande après `.` ou `::`, ne conserver que les extraits dont la correspondance inclut le séparateur. Les mots du tampon restent disponibles si le serveur ne donne aucune suggestion. Installer un extrait générique `print` et compléter `Cart().pri` dans un fichier qui importe `Cart` et ne contient pas le mot `price`. Attendre `Cart().price`, puis annuler. Répéter avec le symbole dans le fichier, puis vérifier les paramètres de la méthode Rust. Le raccourci de complétion lexicale reste indépendant.

**Qualité des données.** Refuser un chemin absent, répété ou imbriqué, un JSON non valide, une bibliothèque vide, des fichiers d’extraits non déclarés, un budget dépassé et une extension d’extraits déclarant une bibliothèque exécutable. Tester les deux formes du manifeste, un chemin seul et une liste, avec la portée globale. La fiche du catalogue fournit une première indication de compatibilité. Seule la validation de l’archive confirme que le contenu est utilisable.

**Reste ouvert.** Tester d’autres structures de paquets, les mises à jour et les extensions mixtes contenant un moteur exécutable. Vérifier les quatre postures, le lecteur d’écran, le clavier physique et les grosses bibliothèques sur appareil. La bibliothèque intégrée du bureau, les variables nommées et l’actualisation automatique des extraits de projet restent à porter. EXT et SNIP restent partiels.

**Reproductibilité.** Les premiers essais en charge ont dépassé les attentes de recherche et de stockage du simulateur. Une relance complète avec le même binaire a franchi ces étapes. Le lanceur laisse jusqu’à trois minutes à la suite intégrée. Les délais internes des opérations et les contrôles du résultat restent inchangés. La latence sous pression mémoire reste à mesurer sur appareil.

### Historique Git et révisions · `076c23e`

**Accès.** Depuis Git, ouvrir Historique pour le dépôt ou Ce fichier pour le chemin actif. Dans l’éditeur, la commande GPUI `git::FileHistory` du bureau et le menu du langage donnent accès à ce dernier parcours. Le port expose aussi `git_graph::Open` dans le contexte du fichier, `git_graph::FocusSearch` dans la liste et `git_graph::CopyCommitSha` dans une révision. Aucun bouton supplémentaire dans la barre d’édition. Le panneau s’ouvre sur le côté si la largeur le permet et prend la place du fichier en mode compact.

**Lecture.** À partir de HEAD, parcourir les commits par ordre topologique et temporel. Suivre les liens entre les parents à travers les pages. Pour une fusion, proposer un diff par parent. Pour le premier commit, comparer à l’arbre vide. Toucher une ligne de commit pour ouvrir son message et ses chemins, puis un chemin pour lire le diff. Revenir successivement au commit, à sa page puis à l’état Git. Copier le SHA complet depuis le détail. Le graphe représente les commits accessibles depuis HEAD. En recherche ou sur un seul chemin, retirer les traits pour éviter de présenter deux résultats comme directement reliés.

**Filtrage.** Rechercher sans distinction de casse, par mots cumulés sur le message, l’auteur et l’identifiant. Conserver la portée du chemin et la page quand on revient du détail. Un chemin intervient si son contenu ou son mode diffère d’au moins un parent. Le filtre de chemin est littéral et ne suit pas les renommages. Les bornes sont de 256 octets pour la recherche, 4 096 caractères pour le message, 4 096 commits parcourus, 24 résultats et 48 chemins par page. Les diffs respectent les limites d’aperçu Git existantes. Au-delà de six colonnes, conserver les résultats sans tracé.

**Contrôles.** Le client local et le service typé du Mac jumelé utilisent libgit2. N’accepter que les identifiants présents sur la page accessible et les fichiers du parent et de la page choisis. Refuser une révision périmée. Dans les deux transports, lire un commit initial UTF-8 alors que le même fichier comporte deux blocs de travail dont un indexé. Contrôler que le diff de révision les ignore et que l’index reste utilisable. Les tests Mac comparent aussi le journal et les lignes du diff avec Git en ligne de commande sur un nom avec espaces, crochets et emoji. Les tests Rust couvrent notamment une fusion, les liens entre pages, une suppression et un commit isolé.

**Simulateur.** Ouvrir un fichier avec le clavier prêt, déclencher `git::FileHistory`, toucher le premier commit et son chemin, contrôler la modification de la limite de 30 à 40, revenir au graphe et rechercher `DUO seuil`. Vérifier les deux résultats, le texte du document, le fichier sur disque et les octets de l’index. Le banc de test attend maintenant jusqu’à environ dix secondes pour les opérations de stockage et de recherche de projet, sans modifier les délais du produit.

**Ouvert.** Branches hors de la lignée de HEAD, tags, historique au-delà d’un renommage, graphe complet sur les grands dépôts et navigation clavier dans les colonnes. Vérifier la copie dans le presse-papiers, les fusions au toucher, les quatre postures et VoiceOver. Le panneau d’historique nécessite une version à jour du service Git sur le Mac. Les profils SFTP seuls conservent leurs capacités précédentes.

### Attribution Git dans l’éditeur · `7abf335`

**Parcours.** Dans le menu du langage, ouvrir **Git du fichier…**. Activer la marge avec `git::Blame` et le détail du curseur avec `editor::ToggleGitBlameInline`. Les deux réglages sont indépendants par onglet. La première ligne visible d’un groupe porte le nom et le SHA court. Les suivantes gardent le trait coloré et la cible tactile. Si la date, l’auteur et le résumé dépassent de la zone de texte, les afficher sous le document. Toucher une annotation pour ouvrir le commit dans l’historique puis choisir un chemin pour consulter le diff. Sans affichage permanent, `editor::BlameHover` donne un aperçu et `editor::OpenGitBlameCommit` ouvre directement le commit.

**Données.** Lire HEAD dans le dépôt local ou sur le Mac jumelé. Le service libgit2 retourne les empreintes des lignes validées et les métadonnées des commits. Cette opération n’envoie pas le brouillon au Mac. Le Duo compare les lignes sur un instantané versionné, en traitant CRLF et LF comme équivalents. Le moteur `editor::GitBlame` suit les insertions et invalide les lignes touchées. Après une pause de frappe de 280 ms, recalculer la correspondance depuis les données en mémoire. Écarter les réponses périmées, ne rien attribuer aux lignes sans correspondance et permettre le retour à l’état initial après annulation. Après un commit de l’application, fermer les annotations. Après une modification externe, utiliser **Actualiser les auteurs**.

**Contrôles.** Comparer les identifiants ligne par ligne avec `git blame --line-porcelain` sur un fichier contenant accents, emoji et fins de ligne CRLF. Vérifier les changements indexés et non indexés et refuser les chemins hors dépôt, les liens symboliques et les objets non accessibles depuis HEAD. Sur le simulateur, déclencher les deux modes avec les actions GPUI, insérer une ligne avec emoji, vérifier le décalage, annuler, toucher la marge et lire le bon commit. Vérifier que les octets du fichier et de l’index restent identiques. Les tests SSH contrôlent le calcul et l’accès à la révision sur le Mac. La capture montre le repli du détail sur une fenêtre étroite.

**Limites.** Fichier ordinaire UTF-8 suivi et non vide dans HEAD, au plus 512 Kio, 12 000 lignes et 4 096 blocs. La réponse doit tenir dans la limite de 2 Mio du service. L’historique permet d’ouvrir les commits dans les 4 096 révisions parcourues. Il reste à prendre en charge `editor::BlameRevision` et `editor::BlamePreviousRevision`, les liens de forge et les réglages avancés. Les lignes répétées et les gros remaniements peuvent produire une correspondance différente de Git. Vérifier encore les quatre postures, le clavier matériel, VoiceOver et un iPhone physique. Le service nécessite le binaire Git du Mac à jour. Un simple profil SFTP ne fournit pas ces commandes.

### Branches et suivi distant · `834e5b8`

**Sélecteur.** Comme le sélecteur de Zed desktop, `git::Branch`, `git::Switch` et `git::CheckoutBranch` ouvrent une même vue. Y accéder depuis Git ou la palette. Rechercher par mots sans distinction de casse, parcourir les résultats par pages de 32, distinguer la branche active, le résumé, le SHA court et l’éventuel suivi. Les commandes `branch_picker::ShowAllBranches`, `ShowLocalBranches`, `ShowRemoteBranches` et `CycleBranchFilter` ciblent cette vue. `git::CopyBranchName` copie la branche active et `git::RenameBranch` accepte aussi une branche nommée. La création et le renommage remplacent les espaces par des tirets, comme Zed.

**Suivi.** Le sélecteur lit les références locales et celles de suivi distant sans contacter la forge. Le bouton de création d’une ligne distante propose un nom local. Après confirmation, créer une branche sur le commit choisi, configurer son amont et la présenter dans les résultats locaux. Pour modifier le dossier de travail, toucher ensuite le nom de la branche. Refuser les doublons, les cibles déplacées et les distants sans configuration correspondante. Une erreur de configuration après création peut laisser une branche locale sans suivi. Vérifier le résultat avant une nouvelle tentative.

**Bascule.** Comparer la révision du dépôt et le commit de la cible. Verrouiller HEAD et les deux références pendant l’opération. Refuser les chemins modifiés, indexés ou en brouillon que la bascule remplacerait. Ne pas écraser un fichier ignoré. Conserver les changements indépendants. Extraire avec libgit2 en mode sûr puis activer la nouvelle référence. Invalider les résultats de recherche, les diagnostics et les annotations Git. Relire les onglets touchés et restaurer la sélection principale dans les limites du nouveau texte. Si le document est devenu indisponible, fermer son onglet propre. Conserver toute frappe arrivée pendant la lecture et avertir l’utilisateur.

**Contrôles.** Dans un dépôt temporaire sur le Duo et sur le Mac jumelé, créer et renommer une branche, refuser une bascule avec brouillon en conflit, revenir sur la branche principale puis retrouver la version UTF-8 modifiée. Sur le simulateur, déclencher Switch, filtrer, toucher main, comparer la sélection et les textes en mémoire et sur disque, configurer un suivi puis renommer la branche sans l’activer. Sur le Mac, vérifier avec Git CLI le contenu de HEAD, le statut, l’amont, les noms Unicode et le refus des collisions. Les tests Rust vérifient la conservation simultanée de deux versions distinctes d’un autre fichier dans l’index et sur disque.

**Limites.** Au plus 32 768 références par portée, 8 192 chemins modifiés et 512 Kio de noms dans la différence. Les opérations sur les fichiers et sur HEAD sont successives. Après une interruption ou une défaillance d’écriture, contrôler Git avant de poursuivre. Restent notamment les worktrees liés, la suppression de branches, les conflits interactifs, la synchronisation avec les forges, la restauration complète du défilement et des sélections multiples, et les vérifications sur les quatre postures et le téléphone physique.

### Transferts Git HTTPS · `26c292b`

**Accès.** Depuis Git → Distants, afficher l’adresse, la branche source, la destination et les écarts connus. Comparer le commit courant à la référence de suivi locale. Accepter une URL HTTPS sans identifiants ni paramètres pour `git::CreateRemote`. Les commandes `git::Fetch`, `git::FetchFrom`, `git::Pull`, `git::Push` et `git::PushTo` présentent le choix du distant et l’action correspondante. Lorsqu’une branche suit un autre nom sur le distant choisi, utiliser ce nom. Sinon, proposer le nom de la branche locale. Le choix du distant ne lance aucun transfert.

**Réseau.** Utiliser le protocole Git HTTP intelligent. Libgit2 assure la négociation des objets et la gestion du dépôt. Le transport Reqwest et Rustls vérifie le certificat et refuse les redirections. Le champ masqué accepte un identifiant et un jeton séparés par un deux-points pour une seule opération. Le champ est remplacé à la fermeture du formulaire. Le profil Ce Mac transmet ces données au service jumelé par SSH. Les essais utilisent exclusivement des données synthétiques et un certificat éphémère limité à la boucle locale du banc de test.

**Récupération et intégration.** Mettre à jour uniquement les références de suivi des branches du distant sélectionné. Ne pas modifier le dossier de travail lors d’une récupération. Pour une intégration, vérifier la branche annoncée, relire la révision du dépôt après le transfert et appliquer une avance rapide avec les protections du changement de branche. Conserver les changements locaux indépendants et les brouillons. Laisser la branche locale intacte en cas de divergence ou de conflit. Les références de suivi peuvent déjà avoir été mises à jour.

**Envoi.** Afficher le commit et la destination avant confirmation. La touche Retour dans le champ d’accès ne déclenche pas la publication. Vérifier la révision locale, l’adresse, le nom de branche et le dernier commit distant connu lors de la négociation. Refuser les réécritures d’historique et les références inattendues. Attendre la confirmation du serveur avant de mettre à jour le suivi local. En cas de perte de connexion après l’envoi, contrôler la forge avant une nouvelle tentative.

**Épreuves.** Utiliser deux copies de travail et un dépôt nu isolé. Tester les refus de certificat, d’accès et de destination modifiée, une coupure suivie d’une reprise, la divergence, un brouillon en conflit et la concordance avec Git CLI. Sur le Duo, vérifier les transferts authentifiés locaux et via le Mac jumelé. Tester la création d’un distant, la confirmation explicite, le toucher du bouton de récupération et le passage de la valeur 40 à 55 seulement après intégration du commit créé par le second intervenant.

**Limites.** Au plus 64 distants, annonces UTF-8 de 4 Mio, 64 Mio par flux, 100 000 objets reçus, délai HTTP de 12 secondes par requête et délai du service Git jumelé de 15 secondes par opération. Restent le clonage, les URL de forge SSH, les fournisseurs de connexion, les adresses de publication distinctes, le rebase, les fusions, la résolution des conflits et la gestion avancée des distants. La validation ne couvre ni une forge publique, ni les quatre postures, ni un iPhone physique.

### Clonage HTTPS sur l’iPhone

**Portée du commit `a08c165`.** La commande `git::Clone`, la palette et le bouton **Projets → Cloner** ouvrent le même parcours. Le formulaire dédié remplace la liste des projets pendant la saisie. Sa dernière étape affiche l’adresse et la destination modifiables, un champ masqué facultatif et une seule action de confirmation. Le bouton d’annulation du transfert doit rester accessible même lorsque la barre supérieure est large.

**Comparaison avec le bureau.** L’action de référence ouvre `GitCloneModal` dans `crates/git_ui/src/git_ui.rs`. La fonction `clone_and_open` de `crates/git_ui/src/clone.rs` déduit le nom, fait choisir un emplacement et propose d’ajouter le dépôt au projet ou d’en ouvrir un nouveau lorsqu’un arbre de travail existe déjà. Le Duo crée pour l’instant un projet distinct dans son stockage local. Le choix du dossier parent, l’ajout au projet courant et l’ouverture dans une autre fenêtre restent à porter.

**Garde-fous.** Demander d’enregistrer les onglets modifiés avant de commencer. Refuser les URL contenant un identifiant ou des paramètres. Ne conserver ni le jeton dans la configuration Git ni le champ rempli après un refus. Préparer le clone dans le répertoire privé de l’application, hors des projets. Vérifier les chemins et le commit extrait puis installer le dossier par renommage exclusif, sans écraser un homonyme apparu entre-temps. Si un onglet est modifié pendant le téléchargement, garder l’éditeur courant et annoncer le projet disponible. L’annulation est coopérative jusqu’à la phase d’installation.

**Vérifications.** Un serveur temporaire sur la boucle locale dessert des dépôts Git par HTTPS avec et sans authentification. Sur Mac, comparer la copie au client Git pour la branche par défaut `release/duo`, son suivi, `origin/HEAD`, la branche secondaire, le tag, les deux commits, le mode exécutable et l’état propre. Vérifier aussi les octets UTF-8 et CRLF, le dépôt vide sur `main` sans commit, les collisions de casse, les liens refusés et l’absence du jeton dans la configuration.

Sur le simulateur Duo, déclencher l’action depuis un éditeur, toucher **Cloner** dans Projets, contrôler le nom suggéré, refuser un nom occupé, provoquer un refus d’accès, vérifier le champ vidé et annuler une tentative. Après un nouvel essai authentifié, vérifier la liste du projet, la branche, les deux commits, l’état propre et le texte de `src/demo.rs` dans l’éditeur. Revenir au projet d’origine et comparer son fichier octet par octet. La preuve automatisée porte le marqueur `ZED_IOS_CLONE_TOUCH_OK`.

**Limites.** Transfert HTTPS de 64 Mio par flux, 100 000 objets reçus, délai de 12 secondes par requête. Pour l’arbre extrait, plafond de 30 000 entrées, 256 Mio cumulés de contenu des fichiers, 48 niveaux, 511 entrées à la racine et 512 dans chaque autre dossier. Le clone refuse les sous-modules et les liens sauf vers un fichier ordinaire voisin directement suivi. Les URL SSH de forge, les fournisseurs de connexion, la reprise après interruption forcée et le clonage sur un hôte jumelé restent ouverts. La validation concerne un simulateur en portrait et un serveur de test. Vérifier aussi les quatre postures, les changements de posture au clavier, une forge de référence et le téléphone physique.

### Indexation Git depuis l’éditeur et par lot · `d391b9e`

**Parcours.** La palette et **Git du fichier…** permettent de choisir `git::StageFile`, `git::UnstageFile` et `git::OpenFileDiff`. Le fichier actif sert de cible depuis l’éditeur. Pour un autre fichier, toucher sa ligne dans Git pour lire son diff ou son bouton + ou − pour modifier l’index. Un fichier présent dans les deux sections a deux comparaisons distinctes. **Index** compare le dernier commit et l’index. **Modifications** compare l’index et le fichier sur disque. La commande de revue ouvre d’abord les changements non indexés lorsqu’ils existent. Un bouton dans le diff permet de changer de comparaison.

**Opérations groupées.** Comme `change_all_files_stage` dans `crates/git_ui/src/git_panel.rs`, `git::StageAll` et `git::UnstageAll` portent sur le dépôt actif. Dans le panneau mobile, présenter une action groupée seulement si la section a plusieurs lignes. Conserver les commandes de palette. Dans l’éditeur, ⌘Y et ⇧⌘Y ciblent le fichier, ⌃⌘Y et ⌃⇧⌘Y le dépôt. Le contexte des touches diffère du bureau, où la liste Git propose une sélection de lignes et où l’éditeur de diff propose des raccourcis propres aux blocs.

**Résultat attendu.** Indexer toutes les versions enregistrées affichées dans Git, y compris les ajouts et suppressions. Remplacer les sélections partielles sur les fichiers concernés. En sens inverse, restaurer les entrées du dernier commit ou vider l’index avant le premier commit. Conserver les fichiers de travail. Un brouillon empêche l’indexation groupée et le fichier actif reste visible si la demande provient de l’éditeur.

**Intégrité.** Réserver `.git/index.lock` sans remplacer un verrou existant, vérifier la révision, appliquer les changements dans un index temporaire et revérifier avec une seconde ouverture du dépôt avant le renommage final. Les fichiers, blocs et lots partagent cette procédure. Un refus avant le renommage conserve l’ancien index. L’écriture d’objets Git peut avoir laissé des objets non référencés. Le verrou ne suspend pas les modifications d’autres logiciels sur le dossier de travail. En cas d’interruption, actualiser Git avant de poursuivre.

**Tests.** Confronter les arbres produits à `git add --all` et à l’arbre de HEAD. Vérifier la branche sans commit, les fichiers ignorés, le mode exécutable, Unicode, CRLF, le binaire, une suppression, un remplacement fichier/dossier et un changement déjà partiellement indexé. Provoquer une erreur sur le dernier fichier, une révision périmée, un verrou concurrent et une écriture en cours d’opération. Comparer les octets de l’index avant et après refus. Depuis le Duo, vérifier le lot en local et via SSH vers **Ce Mac**. Tester sur le projet local les quatre raccourcis GPUI, le toucher des deux actions groupées, le passage entre les deux diffs, les trois fichiers conservés et le refus avec un brouillon.

**Limites.** Les commandes traitent les chemins présentés par le moteur mobile. Les fichiers ignorés et liens symboliques non suivis sont exclus. L’indexation refuse les fichiers non ordinaires ou supérieurs à 2 Mio. La vue Git accepte jusqu’à 512 entrées de statut. Restent notamment la sélection de plusieurs lignes arbitraires dans le panneau, l’indexation d’une plage de lignes dans un bloc, la revue sur plusieurs dépôts, les conflits, les sous-modules et les essais sur clavier physique et dans les quatre postures.

### Conversations de l’agent · `1641caa`

**Accès.** `agent::ToggleFocus` ouvre ou ferme le panneau. Le bouton + démarre un nouveau fil avec `agent::NewThread`. L’horloge bascule entre le fil et son historique, via `agents_sidebar::ToggleThreadHistory`. La loupe ouvre le filtre `agents_sidebar::FocusSidebarFilter`. Retrouver ces commandes dans la palette. Le panneau propose les fils récents et archivés, avec le titre, le nombre d’échanges, la date et le fichier d’origine. La recherche porte sur une sous-chaîne du titre, du chemin ou des échanges, sans distinction de casse. Les résultats sont triés du plus récent au plus ancien et paginés par 20.

**Sélection et reprise.** Toucher un résultat pour charger ses échanges dans l’onglet actif. Empêcher l’ouverture du même fil dans deux onglets à la fois. Ne restaurer ni sélection de pièces jointes, ni requête en cours, ni proposition modifiable. Signaler un changement de fichier. Attendre une nouvelle demande explicite avant d’envoyer le fichier actif, les pièces jointes choisies et les quatre derniers échanges au serveur sélectionné. Conserver jusqu’à 100 échanges par fil, six visibles initialement.

**Gestion.** Le menu ⋯ de la conversation ouverte regroupe `agent::RenameSelectedThread`, `agent::ArchiveSelectedThread`, `agent::RemoveSelectedThread` et `agent::CopyThreadToClipboard`. Une conversation archivée se consulte en lecture seule jusqu’à sa restauration. La suppression exige une confirmation distincte. La touche Retour ne confirme pas la suppression. La copie JSON contient le titre, le chemin initial et les échanges. Le format interne de débogage de Zed desktop et l’import de fils d’autres canaux restent à vérifier séparément.

**Conservation et confidentialité.** Les fils sont enregistrés par défaut sur l’iPhone avec la bibliothèque SQLite `sqlez` de Zed. La base est extérieure aux projets, de mode 0600, sans chiffrement applicatif supplémentaire. Elle contient les questions, réponses et données de recherche. Une réponse peut reproduire des extraits de code. Une proposition de modification est représentée par son état dans l’historique. Choisir **Nouveau fil temporaire** avant un échange pour éviter sa persistance locale. La politique de conservation du fournisseur est indépendante.

**Isolation.** La clé de recherche combine l’identité du projet, l’URL complète du fournisseur et le modèle. Pour les fichiers locaux, utiliser le nom et l’identité du dossier. Pour **Ce Mac**, conserver l’identité du jumelage à travers les renouvellements du port. Pour un profil SSH manuel, utiliser l’hôte, le port, l’utilisateur, le chemin canonique et l’empreinte approuvée. Un changement de contexte fait apparaître un historique distinct. Les écritures sont ordonnées en arrière-plan et vérifient le numéro de révision afin qu’une écriture périmée ne ressuscite pas une conversation supprimée.

**Épreuves.** Sur le simulateur, obtenir une réponse de Qwen à partir de `calcul.py`, renommer le fil, en créer un second avec six échanges de test, fermer et rouvrir le fichier. Toucher l’horloge, rechercher « VÉRIFIER », choisir le premier fil et contrôler la réponse. Archiver puis restaurer. Vérifier le refus de la suppression par Retour, l’annulation, la suppression confirmée, le fil temporaire, la séparation entre modèles et la conservation du fichier original. Comparer les espaces de stockage du jumelage et d’un accès SSH manuel au même serveur de test. Pour la reprise, enregistrer un échange synthétique, terminer le processus, relancer et contrôler la réponse Unicode, l’absence de modifications et le mode du fichier.

**Écarts.** Le Duo nécessite encore un onglet ouvert pour consulter les fils. Fermer l’onglet arrête la demande en cours. La reprise des pièces jointes et des propositions, le transfert des fils desktop, la recherche de correspondances dans le texte affiché, les profils d’agents ACP, les outils MCP et la validation de ce panneau dans les quatre postures restent ouverts.

### Agent · lecture progressive et arrêt · `af352bb`

**Interaction.** Une seule demande est active par onglet. Le panneau affiche le fichier, la consigne et la réponse en cours. L’action **Arrêter** reste au-dessus du texte défilant. Le panneau compact conserve une cible clavier distincte du document pendant la génération pour traiter **Échap**. Quand le panneau et l’éditeur sont côte à côte, le clavier de l’éditeur garde sa fonction. Pour **Modifier**, seul le volume reçu progresse. Le diff exige une réponse valide et complète.

**Transport.** Le client demande par défaut un flux de Chat Completions. Afficher les nouveaux fragments textuels au plus 20 fois par seconde, sans attendre la fin d’une ligne de code. Traiter les commentaires SSE, les événements multilignes, les fins de ligne LF, CRLF et CR, les caractères UTF-8 découpés et le récapitulatif facultatif d’utilisation. Exiger une réponse unique, l’arrêt normal du modèle et le marqueur `[DONE]` avant de valider un flux. Refuser les fragments destinés à des outils, les refus structurés, les réponses vides, les erreurs et les coupures. Plafonner le texte à 32 Kio, chaque événement à 256 Kio et le flux à 2 Mio. Délai de connexion de 8 s, requête totale de 90 s.

**Compatibilité.** Accepter le JSON complet avec arrêt normal quand le fournisseur répond sans SSE. La préférence locale **Réponses progressives** permet de demander explicitement `stream: false`. Effectuer un seul envoi, y compris si le fournisseur refuse le protocole. Le compagnon local utilise les fragments produits par MLX.

**Reprise.** L’arrêt ferme la requête même pendant l’attente des en-têtes HTTP. Un identifiant par envoi protège la demande suivante des résultats tardifs. Ne conserver ni réponse partielle ni proposition incomplète dans SQLite. Après erreur ou arrêt, **Revoir la demande** préremplit la consigne dans le même onglet. Attendre la confirmation et reconstruire le contexte avec les fichiers actuels. Les pièces jointes doivent être sélectionnées à nouveau. L’arrêt ne retire pas les données déjà envoyées au serveur.

**Épreuves.** Le simulateur Duo interroge Qwen pour une question puis des modifications sur un et plusieurs fichiers. Un serveur HTTP local distinct fournit le scénario reproductible de la capture. Il attend la fermeture effective de la première connexion après le toucher sur **Arrêter** avant d’accepter la relance. Toucher **Revoir la demande**, contrôler le formulaire, envoyer et relire le seul échange terminé dans SQLite. Interrompre ensuite une proposition de code valide après `stop` et avant `[DONE]`. Vérifier le refus du diff et l’intégrité du fichier et du brouillon. Annuler une nouvelle requête avec **Échap** avant les en-têtes puis vérifier la fermeture de cette connexion et le contexte transmis en mode JSON.

**Limites.** La fermeture HTTP ne garantit pas l’arrêt du calcul chez le fournisseur. Le texte en attente ne survit pas à la fermeture de l’onglet. La prise en charge d’ACP, des outils, des identifiants de fournisseur, des longues conversations et la vérification des quatre postures restent ouvertes. Les tests de référence du bureau couvrent l’éditeur. Ils ne mesurent pas la parité avec son agent.

### Agent · outils de lecture et autorisations ponctuelles · `1451afe`

**Périmètre.** Les outils de référence sont [list_directory](zed/crates/agent/src/tools/list_directory_tool.rs) et [read_file](zed/crates/agent/src/tools/read_file_tool.rs). Sur Duo, activer **Agent → ⋯ → Explorer le projet** dans le fil ouvert. Par défaut, le modèle reçoit seulement la demande, le fichier actif, les pièces jointes sélectionnées et le contexte récent du fil. Une réponse qui tente d’appeler un outil alors que l’option est désactivée échoue. La réouverture d’un fil réinitialise cette option.

**Décision et contenu.** Afficher l’opération, le chemin, la plage, le projet et l’adresse du modèle. La lecture supplémentaire commence seulement avec **Aperçu**. Donner la priorité au texte de l’onglet ouvert, sinon utiliser le stockage local ou SSH avec les vérifications du projet en cours. Afficher la copie numérotée ou la liste de noms. **Partager une fois** transmet cette copie, y compris si le fichier vient de changer. **Refuser** transmet uniquement un refus pour l’appel concerné. **Arrêter** interrompt la demande. Les données déjà envoyées peuvent être conservées par le fournisseur. En mode compact, limiter `agent::AllowOnce` (⌘Y) à l’aperçu chargé et `agent::RejectOnce` (⌥⌘Z) à la demande affichée. Dans l’éditeur, préserver la commande Git de ⌘Y.

**Portée.** Utiliser les chemins relatifs à la racine ouverte et `.` pour la liste de premier niveau. Exclure les chemins absolus, remontées, noms cachés et composants ambigus. Pour la lecture, les lignes commencent à 1 et les bornes sont inclusives. Refuser les plages invalides ou trop grandes. Limiter chaque résultat à 8 Kio et signaler les listes tronquées. Les outils ne peuvent ni écrire, ni exécuter des commandes. Pour **Modifier**, conserver les cibles du premier envoi, vérifier les brouillons, proposer un diff et attendre **Appliquer**.

**Protocole.** Dans Chat Completions, annoncer les deux schémas avec `parallel_tool_calls: false`. Valider les fragments SSE ou le JSON complet, l’identifiant, le nom, les arguments et le motif de fin. Autoriser quatre appels successifs au maximum. Chaque décision est liée à une demande unique. Vérifier de nouveau projet, fournisseur et modèle avant partage. Renvoyer le résultat sous le même identifiant et reprendre la génération. Les accords, refus et chemins restent consultables en mémoire dans **Accès de la dernière demande** jusqu’au prochain envoi. Les messages techniques et aperçus ne sont pas ajoutés à SQLite. Le texte final enregistré peut citer les données fournies.

**Essais.** Sur Duo, le serveur de test demande une liste puis une ligne du fichier `lib/a.py`. Changer le fichier entre aperçu et partage. Vérifier le contenu réellement transmis et rejeter un appel sur `lib/private.py`. Contrôler les décisions par toucher et clavier, le refus d’un appel sans activation, le blocage d’un accord sans aperçu et d’une décision périmée. En mode JSON, partager le contenu d’un onglet en mémoire, refuser un second fichier, appliquer une proposition et annuler sans toucher au disque. Vérifier séparément les lectures SSH et le rejet d’une mauvaise empreinte. Avec Qwen sur le Mac, ouvrir `start.py` contenant `x = 2`, demander « Read demo.py », approuver l’aperçu et retrouver 7 dans la réponse.

**Limites.** Le compagnon MLX effectue une sélection d’outil distincte de la réponse textuelle, une fois par demande, sur la dernière partie de la consigne. Il écarte un chemin absent de ce texte. Qwen 0.5B peut choisir le mauvais outil, ignorer la demande ou répondre incorrectement. Restent notamment les profils de permissions, ACP, MCP, les outils de recherche et d’écriture, la reprise des opérations en cours, le contrôle dans les quatre postures et les essais sur appareil.

### Agent · recherche de chemins et de code · `f00fea3`

**Référence.** [Recherche par chemin](zed/crates/agent/src/tools/find_path_tool.rs) et [recherche de code](zed/crates/agent/src/tools/grep_tool.rs). Avec l’exploration activée, le client annonce quatre outils de lecture. Les appels `find_path` et `grep` passent par le même contrôle d’accès que la lecture d’un fichier. Les noms d’outils ne créent pas de nouvelles commandes GPUI.

**Chemins.** Appliquer le `PathMatcher` du bureau au chemin relatif et au chemin préfixé par le nom du projet ouvert. Accepter le motif `glob`, trier, dédupliquer et renvoyer au plus 50 entrées par page. Identifier les dossiers par un slash final. Le parcours ne lit aucun contenu de fichier pour ce mode, à l’exception des règles d’exclusion.

**Code.** Rechercher l’expression `regex` sans distinction de casse par défaut, avec `case_sensitive` et un filtre `include_pattern` facultatifs. Privilégier les tampons des fichiers rencontrés pendant la visite. Conserver l’instantané qui a produit chaque correspondance. Pour les langages pris en charge, utiliser le tampon et l’arbre syntaxique de Zed, les symboles parents et le début du plus petit ancêtre contenant les lignes complètes, jusqu’à dix lignes après son début par défaut. À défaut, prendre deux lignes voisines de chaque côté. Exposer `max_ancestor_lines` et `context_lines`, de 0 à 100. Regrouper les extraits qui se chevauchent et présenter au plus 20 extraits par page.

**Autorisation et navigation.** Démarrer la recherche avec **Aperçu**. Afficher le chemin, la position, les symboles et le code sous forme de texte. Garder **Partager une fois** et **Refuser** accessibles pendant le défilement. Le refus d’une page n’ajoute aucun lien. Dans **Accès de la dernière demande**, créer les liens à partir des résultats partagés produits par Zed. Un lien de chemin ouvre le fichier. Un lien de code sélectionne la première correspondance du groupe après comparaison de l’empreinte du contenu. Ignorer les liens inventés par le modèle. Annuler la visite du projet quand la demande est abandonnée.

**Confidentialité et limites.** Le parcours local et SSH suit les règles `.gitignore` et `.ignore`. Les outils excluent les composants cachés et certains noms privés par défaut, dont `secrets.yml` et les suffixes `.pem`, `.key`, `.cert` et `.crt`. Ces exclusions ne détectent pas tous les secrets et ne concernent pas les documents joints manuellement ou le fichier actif. Le visiteur limite le parcours à 10 000 entrées, 64 Mio parcourus et 15 secondes entre contrôles. La recherche de code conserve au plus 500 occurrences et 16 Mio de sources. Signaler les visites partielles. Les pages sont limitées à 8 Kio. `offset` désigne la première entrée ou le premier groupe à partir de zéro. Une nouvelle page refait la recherche et nécessite une nouvelle autorisation.

**Épreuves.** Comparer au cas `test_grep_function_body` du bureau. Utiliser un fichier Rust contenant un brouillon différent du disque, une fonction imbriquée et des fichiers ignorés, cachés et privés. Sur le simulateur, partager la liste et l’extrait des lignes 10 à 14, refuser un troisième résultat et contrôler les messages reçus par le serveur. Déplier les accès et toucher le lien pour sélectionner le texte correspondant dans le brouillon. Avec Qwen, chercher `DuoSample` et vérifier la présence de 617 dans le résultat puis la réponse. Vérifier séparément les deux opérations et l’annulation via SSH. Les seize tests de référence du bureau se trouvent dans `agent::tools::find_path_tool` et `agent::tools::grep_tool`.

**Écarts.** Le Duo travaille dans une seule racine. Il ne reprend pas encore les réglages personnalisés de fichiers privés par arborescence, les liens ACP persistants ou toutes les variantes du moteur d’expressions du bureau. Le compagnon local accepte `/grep` et `/find_path` pour imposer le motif sans dépendre du choix de Qwen. Il ne demande qu’une page par envoi. Le modèle peut citer un chemin erroné. Les autres postures du panneau et un téléphone physique restent à contrôler.

### Deux volets d’édition du Duo · `769a3d7`

**Périmètre PANE.** Le [gestionnaire de volets](zed/crates/zed_ios/src/panes.rs) utilise les actions [Pane](zed/crates/workspace/src/pane.rs) et [Workspace](zed/crates/workspace/src/workspace.rs) du bureau. Le menu du langage regroupe les actions dans **Volets…**. Les commandes disponibles dépendent des fichiers ouverts et de la présence du second volet. La recherche d’actions accepte les noms des commandes. Le registre passe de 336 à 362 actions déclarées au focus d’un texte. Les 26 entrées supplémentaires sont vérifiées dans l’inventaire par famille. L’action paramétrée `workspace::ActivatePane` est également exercée avec ⌘1 et ⌘2, sans la compter dans les 26.

**Même fichier.** `Editor::clone` crée une seconde vue du même multibuffer. Les deux vues partagent le texte, la modification en attente et l’enregistrement. Conserver l’identité de l’éditeur du document pour les écritures, l’agent et les diagnostics. Au changement de vue, échanger les sélections ancrées et le défilement. Le premier toucher dans le volet inactif l’active. L’édition se fait ensuite dans cette vue.

**Comparaison.** Ouvrir un autre fichier remplace le volet actif. Déplacer un onglet vers un nouveau volet place l’onglet précédent dans l’autre vue, ou le suivant pour le premier onglet. Permuter inverse les positions. Réunir garde les onglets, y compris les brouillons. Fermer un fichier modifié garde la confirmation existante. Lors du remplacement des éditeurs après un changement de branche, retrouver la seconde vue par son chemin dans le même projet ou réunir les vues si le chemin disparaît.

**Espace utile.** Mesurer le rectangle de l’éditeur après déduction des panneaux, de la zone sûre, des barres et du clavier. Autoriser les colonnes dès 548 × 150 points, les rangées dès 480 × 396 points, ou 320 × 396 sur demande explicite de superposition. Revenir au seul volet actif si le rectangle devient insuffisant. La poignée centrale accepte le glissement avec une cible tactile de 44 points au centre. Conserver le rapport choisi et le borner à la place disponible. Le zoom masque la seconde vue. Le changement de vue reste possible en mode agrandi.

**Vérification.** Mesurer sur le simulateur les rectangles produits par GPUI pour cinq étapes successives. Passer de 828 × 504 en colonnes à 624 × 802 en rangées, 376 × 526 en vue unique, 638 × 294 puis 828 × 504 en colonnes. Contrôler ensuite les deux sélections et l’enregistrement du texte modifié sur disque. Sur le Duo simulé de 466 × 678 points, masquer le clavier, afficher deux fichiers Rust superposés, déplacer la poignée au toucher, rééquilibrer, activer le fichier voisin, agrandir, permuter, réunir, déplacer puis fermer. Les sept tests de référence du bureau couvrent navigation, dernière vue, tailles, zoom et réunion.

**Écarts.** Ces essais imposent des dimensions à la zone GPUI. Il reste à répéter les gestes matériels de repli et de rotation pendant la composition et le défilement. Cette version est limitée à deux vues, sans volet vide autonome, arbre de groupes imbriqués ni restauration des séparations au redémarrage. L’indépendance des plis de code, des extraits en cours et de l’historique de sélection entre deux vues du même fichier reste à valider.

### Onglets et restauration des volets · `473d62a`

**Périmètre PANE.** Le [gestionnaire de session](zed/crates/zed_ios/src/tab_session.rs) ajoute l’épinglage, le déplacement, le changement d’onglet, le retour au dernier fichier actif et les commandes de fermeture de [Zed](zed/crates/workspace/src/pane.rs). Les actions accessibles dépendent du document et de ses voisins. Les regrouper dans **Onglets…** et les proposer dans la recherche des commandes. L’inventaire passe de 362 à 378 actions déclarées au focus d’un texte. Les 16 entrées ajoutées apparaissent dans le filtre PANE. L’action paramétrée `pane::ActivateItem` est également exercée avec ⌃2, hors de ce total.

**Identité et navigation.** Placer les épingles au début de la barre. Un déplacement d’onglet garde le même éditeur actif et reste dans le groupe épinglé ou ordinaire. Toucher la punaise détache l’onglet. ⌘W sur une épingle déplace le focus sur le premier onglet ordinaire disponible. ⌃Tab et ⌃⇧Tab bouclent aux extrémités, sauf si l’action désactive `wrap_around`. **Dernier fichier actif** alterne entre les deux derniers éditeurs encore ouverts. ⇧⌘E lit le dossier parent du fichier actif et défile jusqu’à sa ligne. Ignorer la réponse si le fichier actif a changé pendant la lecture.

**Fermeture.** Cibler les onglets par identité. Proposer les autres onglets, les onglets de gauche, ceux de droite, les fichiers sans modification ou toute la barre. Préserver les épingles par défaut. Interroger l’utilisateur pour chaque modification avant de fermer les onglets propres. Une annulation, un conflit, une erreur ou une nouvelle modification pendant l’écriture interrompt la suite. Les étapes déjà terminées restent acquises. La fermeture simple et les groupes emploient le même dialogue. Les intentions de sauvegarde autres que la fermeture standard restent à prendre en charge pour ces actions.

**Réouverture.** Retenir en mémoire au plus 100 chemins fermés, avec position et index. Effacer cet historique en changeant de projet. ⇧⌘T relit le contenu actuel depuis le stockage du projet puis restitue le rang lorsque possible. Après fermeture du dernier fichier, proposer la réouverture depuis **Fichiers**. Ne jamais réécrire de texte abandonné.

**Reprise locale.** Le dernier projet local conserve douze chemins au plus, avec priorité aux deux vues affichées. Pour chaque chemin, retenir la position de lecture, les épingles et jusqu’à 64 sélections orientées, y compris la plus récente. Pour une double vue, retenir la direction, le rapport de taille, le zoom, le côté actif et le fichier voisin. Deux vues du même fichier ont leurs propres sélections et positions. Les chemins locaux sont relus selon les règles de stockage existantes. Recréer les ancres dans le nouveau texte en bornant lignes et colonnes aux limites UTF-8. Revenir à un seul volet si le second fichier manque. Une disposition illisible reste sans effet sur les réglages SSH. Regrouper les changements rapides avant écriture. Un arrêt brutal peut précéder le dernier point de reprise.

**Vérifications.** Comparer 19 tests du bureau relatifs aux onglets et aux volets. Sur Duo, détacher au toucher, protéger une épingle, permuter, passer d’un bord à l’autre, rouvrir après réécriture externe et révéler le dernier fichier d’un dossier de 41 entrées. Simuler une annulation, un conflit, une sauvegarde et un abandon sur plusieurs fichiers. Le [test de reprise](recovery-test.sh) ferme le processus entre cinq lancements avec des réglages isolés. Il part de l’ancien format, vérifie deux vues du même fichier puis deux fichiers différents, les sélections multiples, la position de lecture, un fichier absent, une ligne raccourcie à un emoji et une disposition mal formée. Vérifier également l’absence de contenu source dans la disposition.

**Écarts.** La reprise automatique porte sur le dernier projet local. La reprise SSH explicite est décrite ci-dessous. Les fenêtres multiples, les groupes imbriqués, la prévisualisation d’un onglet, le glisser-déposer des onglets et la restauration des plis restent ouverts. La réouverture d’onglets fermés reste limitée à la session courante.

### Reprise explicite des onglets SSH · `5c5834d`

**Périmètre REM et PANE.** Le [gestionnaire de reprise SSH](zed/crates/zed_ios/src/remote_session.rs) distingue deux intentions dans un même panneau. Toucher un profil ouvre le dossier. Toucher **Reprendre** relit la dernière série de fichiers ouverts sur ce profil. Le bouton indique le nombre de chemins mémorisés et le nom du fichier actif. Il disparaît pour le projet déjà ouvert avec des onglets. La commande `projects::OpenRemote` ouvre **SSH** avec ⌃⌘O. Avec ⌃⇧⌘O, elle affiche le dossier courant d’une connexion existante ou le panneau des serveurs. Le registre des actions déclarées au focus d’un texte passe de 378 à 379.

**Persistance.** Conserver la reprise locale au démarrage sans lancer de connexion SSH. Dans les réglages privés, conserver les 16 dernières dispositions distantes avec au plus 12 chemins relatifs chacune. Conserver onglet actif, épingles, sélections, défilement et double vue selon les règles de la reprise locale. Les noms de fichiers sont lisibles dans les réglages. La disposition exclut texte, identifiants de connexion en clair et clés privées. Les brouillons ont leur propre journal. Fermer le dernier onglet ou supprimer le profil enregistré efface sa disposition.

**Contrôle de la destination.** Pour un profil classique, lier la disposition à l’utilisateur, l’hôte, le port, la racine configurée et l’empreinte approuvée. Pour **Ce Mac**, accepter un nouveau jumelage valide pour le même identifiant de projet. Dans les deux cas, vérifier la clé d’hôte puis la racine résolue avant de transmettre les chemins. Grouper la lecture des documents dans une connexion SFTP. Contrôler à nouveau la racine pendant et après les lectures. Réutiliser les contrôles de lecture, de droits et d’identité du dossier parent applicables à un fichier ouvert individuellement. La liste du dossier peut nécessiter une autre connexion.

**Reprise partielle.** Signaler les fichiers inaccessibles et afficher les autres. Si le fichier actif a disparu, sélectionner le premier disponible. Conserver le projet en cours si tous les fichiers manquent, si le serveur ne répond plus pendant la lecture ou si une modification locale survient pendant le transfert. Aucun enregistrement à distance ne découle de la reprise.

**Vérification.** Le [test sur Duo](remote-resume-test.sh) pilote [deux serveurs de test](test_remote_resume.py) et douze lancements séparés. Il vérifie la rotation du jumelage, un autre projet, une entrée de reprise mal formée, une racine modifiée avant tout envoi de chemin, la commande clavier et le toucher de **Reprendre**, une saisie concurrente, la fermeture du dernier fichier, l’absence de tous les fichiers, la reprise sur profil classique, le refus d’une clé différente et le retrait du profil. Dans les deux modes, modifier un fichier et en supprimer un autre pendant l’arrêt. Vérifier le texte relu, l’épingle, la sélection, la disposition et l’accès au dossier courant.

**Écarts REM.** Le test emploie la boucle locale du Mac avec un Duo simulé. La reprise des services du serveur distant officiel de Zed, les tunnels, la continuité d’un processus distant, la reconnexion après une coupure réseau sur appareil physique et la fusion de brouillons restent à vérifier ou à développer.

### Projets récents et dispositions indépendantes · `bf33129`

**Périmètre FILE et REM.** Le [sélecteur de projets](zed/crates/zed_ios/src/recents.rs) est disponible depuis Projets, la palette et les raccourcis ⌥⌘O et ⌃R de `projects::OpenRecent`. Afficher jusqu’à 32 projets mémorisés dans l’ordre de dernière utilisation et masquer celui déjà ouvert. Distinguer une source locale d’un serveur SSH même quand leurs noms sont identiques. Filtrer avec la recherche approximative de Zed sur le nom et les détails affichés. La liste lit les profils enregistrés, importés et jumelés sans établir de connexion au serveur.

**Commandes du sélecteur.** Utiliser les flèches pour naviguer, Entrée pour ouvrir et Échap pour revenir. Avec **…** ou ⌘K, ouvrir le menu de `recent_projects::ToggleActionsMenu`. Il propose les projets de l’iPhone et les serveurs SSH. Échap ferme d’abord le menu. Le raccourci ⇧Retour arrière de `recent_projects::RemoveSelected` a priorité sur la commande de suppression de texte dans ce sélecteur. La croix et le raccourci retirent une entrée de l’historique sans effacer les fichiers, les brouillons ou le profil SSH. Conserver la sélection et la position de défilement dans les limites de la liste raccourcie.

**Stockage et reprise.** Conserver les anciens champs du dernier projet local pour le démarrage, puis ranger ses chemins et sa disposition dans son entrée quand un autre projet local prend sa place. Réutiliser la vérification d’identité du dossier par volume et numéro de fichier pour refuser une substitution sous un même nom. Les anciennes données sans cette identité sont relues à partir du nom avant leur premier point de reprise avec cette version. Après remplacement d’un dossier, retirer son ancienne entrée et ouvrir le dossier depuis Projets. Les serveurs restent associés à leur identifiant de session. La suppression d’une entrée SSH laisse la reprise du panneau SSH disponible. La suppression du profil enregistré retire les deux références.

**Comparaison.** Les 46 tests de la crate [recent_projects](zed/crates/recent_projects/src/recent_projects.rs) servent de référence sur le Mac. Les [essais sur Duo](test_remote_resume.py) ajoutent six lancements au test SSH. Vérifier deux projets locaux et un serveur temporaire dont le nom est identique à celui du deuxième projet. Rouvrir les deux fichiers homonymes `src/total.rs` après modification externe. Vérifier le texte, l’onglet actif, les épingles, les sélections et l’orientation propre à chaque projet. Tester la recherche approximative, les raccourcis des deux contextes, la navigation UIKit, le toucher, une saisie concurrente, un dossier remplacé et une perte du serveur. Dans une liste filtrée de 24 projets, retirer successivement la première ligne, une ligne au milieu et la dernière au clavier sans modifier la requête. Vérifier aussi le retrait au toucher et les données conservées après relance.

**Écarts.** Le conteneur actuel ne peut pas héberger deux dossiers locaux distincts du même nom au premier niveau. L’import de racines externes, les groupes de projets, l’ajout de plusieurs dossiers au même espace, les fenêtres indépendantes et la bascule de posture pendant la validation restent ouverts. La vérification des raccourcis utilise le simulateur et les événements GPUI et UIKit. Elle ne couvre pas un clavier matériel sur téléphone physique.

### Renommer des fichiers et des dossiers dans Fichiers · `d37cc21`

**Parcours.** Le [menu de ligne](zed/crates/zed_ios/src/view.rs) s’ouvre sous le fichier ou le dossier. Le [contrôleur de renommage](zed/crates/zed_ios/src/entry_rename.rs) utilise la sélection du composant Editor et les raccourcis du contexte GPUI `ProjectPanel`. Les sept actions enregistrées sont `Rename`, `OpenContextMenu`, `NewFile`, `NewDirectory`, `Open`, `Undo` et `Redo`. L’historique des renommages garde au maximum 100 opérations par projet actif. Un changement de projet ou de branche réinitialise cet historique.

**Stockage.** Pour un élément local, vérifier le parent, le type, le volume, le numéro de fichier et la date de création. Le service [Ce Mac](mac_login.py) fournit une empreinte de l’entrée et du parent. Ces deux chemins demandent un renommage exclusif à Darwin. Le [client SFTP](zed/crates/zed_ios/src/ssh.rs) utilise le renommage standard v3 et contrôle le chemin canonique, les attributs de la source et l’absence de cible. Si un enfant change de nom, le client actualise les attributs du parent dans l’historique uniquement si le relevé précédent concorde. Le Mac appairé utilise directement l’identité stable du dossier.

**Données ouvertes.** Attendre la confirmation du stockage pour mettre à jour les chemins. Garder les vues et les buffers, les épingles, les brouillons, les positions de navigation et les onglets fermés. Invalider les résultats de recherche, l’attribution des lignes, la vue Git et les diagnostics concernés. Le changement d’extension recharge le langage et les extraits. Suspendre le renommage en présence d’une demande ou d’une proposition d’agent à traiter.

**Focus clavier.** Le [test UIKit](zed/crates/zed_ios/src/workspace_smoke.rs) de `a5c9402` exige que le panneau Fichiers prenne le focus et que le document masqué reste inchangé lorsqu’une suppression antérieure arrive en retard.

**Essais.** Le [scénario Duo](entry-rename-test.sh) et le [contrôle sur disque](test_entry_rename.py) utilisent trois projets temporaires. Vérifier la saisie Unicode, l’annulation par Échap, les commandes de création, le menu tactile, les collisions, les deux annulations puis les deux rétablissements après changement de dossier, le passage de Rust à Python, la sauvegarde et la réouverture. [Trois essais du serveur](test_mac_login.py) couvrent le remplacement de la source ou du parent, la création concurrente de la cible et l’identité d’un enfant après aller-retour du dossier. Neuf tests du panneau Projet du bureau servent de référence.

**Écarts à cette révision.** Le renommage restait dans le même dossier. Le déplacement entre dossiers est décrit ci-dessous. Le renommage de la racine, la mise à jour des imports par serveur de langage, le déplacement collectif et les changements portant uniquement sur la casse d’un nom déjà occupé sur un volume insensible à la casse restent ouverts. Un enregistrement atomique peut changer l’identité du fichier et empêcher un retour arrière. Les métadonnées SFTP ordinaires ne distinguent pas deux objets de mêmes attributs. Les essais du profil manuel utilisent un serveur local de test et ne couvrent pas tous les serveurs tiers.

### Déplacement dans un projet · `f1ff180`

**Périmètre.** Le [panneau Fichiers](zed/crates/zed_ios/src/view.rs) propose **Couper** au toucher et ⌘X au clavier. Pendant le choix de destination, **Coller ici** et le nom de la source occupent la ligne d’ouverture et de recherche. La croix annule. Le menu d’un dossier propose aussi **Coller** dans ce dossier. Le [contrôleur](zed/crates/zed_ios/src/entry_rename.rs) relie sept commandes du contexte `project_panel` au parcours mobile. Ce sont `Cut`, `Paste`, `ExpandSelectedEntry`, `CollapseSelectedEntry`, `SelectParent`, `SelectNextDirectory` et `SelectPrevDirectory`. Les flèches horizontales changent le dossier affiché sur Duo. L’arborescence dépliable du bureau reste à reproduire.

**Transaction.** Le [choix du nom](zed/crates/zed_ios/src/storage.rs) réserve les noms existants et les chemins des onglets ouverts. Le collage génère un suffixe en cas de collision. Un chemin explicite ou un retour arrière exige le nom exact. Le [stockage local](zed/crates/zed_ios/src/storage_local.rs) passe les descripteurs des deux dossiers à `renameatx_np` en mode exclusif. Le [client SFTP](zed/crates/zed_ios/src/ssh.rs) vérifie la racine et les deux dossiers, puis demande un renommage v3 sans remplacement. Il actualise les attributs des deux parents dans l’historique quand il dispose des relevés correspondants. Pour Ce Mac, les identités viennent du service appairé. Un fichier ouvert reçoit son nouveau parent pour les sauvegardes. Les onglets sous un dossier déplacé conservent leurs parents immédiats.

**Vérifications.** Le [scénario du simulateur](zed/crates/zed_ios/src/workspace_smoke.rs) déplace un fichier Unicode renommé en Python en présence de deux homonymes, annule et rétablit le déplacement, vérifie le brouillon puis enregistre. Il déplace ensuite un dossier contenant deux onglets et teste la saisie d’un chemin relatif dans Renommer. Le [contrôle final](test_entry_rename.py) compare le contenu sur disque et les quatre onglets mémorisés avec trois configurations de stockage. Les [tests du serveur](test_mac_login.py) remplacent le dossier de destination ou créent une cible concurrente. La suite complète de référence du panneau Projet passe sur le bureau avec 152 tests. Ce nombre inclut les 21 cas ciblés de navigation et de déplacement. Plusieurs comportements restent à porter.

**Écarts à cette révision.** Une seule sélection par opération. À cette étape, le premier collage consommait la coupe. Le collage répété est décrit ci-dessous. Restent à couvrir le presse-papiers de fichiers partagé avec d’autres apps, les déplacements entre racines, le glisser-déposer, les opérations multiples et la suppression réversible. L’essai du profil manuel passe par un serveur de test en boucle locale. Il n’établit pas le comportement de tous les serveurs SFTP.

### Copier et répéter un collage dans le même projet · `cbee7e7`

**Comportement livré.** Dans le [menu de ligne](zed/crates/zed_ios/src/view.rs), **Copier** et ⌘C sélectionnent l’entrée du projet. Le lien copie son chemin relatif sous forme de texte. Après un déplacement, le [presse-papiers de Fichiers](zed/crates/zed_ios/src/entry_rename.rs) suit le nouvel emplacement et passe en mode copie. Dans le dossier affiché, une collision déclenche le renommage du nouvel élément. Le nom de fichier est sélectionné sans son extension. Pour un dossier, la sélection inclut les points. Échap ferme cette saisie en conservant la copie. Le réglage **Ouvrir après collage** ouvre par défaut un nouvel onglet pour un fichier texte compatible. Une modification du réglage est enregistrée dans le profil iOS.

**Intégrité.** L’[inventaire récursif](zed/crates/zed_ios/src/entry_copy.rs) décrit des chemins relatifs validés, des dossiers et des octets. La lecture prend les données enregistrées. Les vues ouvertes, les épingles et les modifications de l’original restent indépendantes de la copie. Le [stockage local](zed/crates/zed_ios/src/storage_local.rs) et le [client SFTP](zed/crates/zed_ios/src/ssh.rs) préparent un élément temporaire exclusif dans le dossier cible. Ils relisent la source et le résultat avant publication et refusent de remplacer une entrée concurrente. Le [service Ce Mac](mac_login.py) distingue l’énumération ordinaire de l’énumération stricte utilisée pour copier. Un lien ou un dépôt imbriqué détecté empêche de publier un résultat partiel.

**Essais.** Sur le [Duo de test](test_entry_rename.py), vérifier un collage répété après déplacement, le nom de deux copies successives, la sélection de saisie, l’ouverture automatique activée puis désactivée, les chemins mémorisés et la copie dans un autre dossier. Comparer les 84 736 octets d’une ressource binaire, vérifier un dossier vide et le bit d’exécution d’un script, modifier la copie puis comparer l’original. Refaire en local, via Ce Mac et via une connexion SFTP manuelle. Sur les deux parcours SSH, rejeter le deuxième bloc d’écriture d’un fichier, puis vérifier les originaux, l’absence de destination et l’absence de résidu créé par l’essai. Les [tests du serveur](test_mac_login.py) couvrent aussi le remplacement d’un élément temporaire juste avant sa publication ou son retrait.

**Limites.** La copie traite une sélection, au plus 512 éléments, 16 Mio au total et 48 niveaux sous la racine. Elle conserve le contenu et l’exécution par le propriétaire. Les ACL, attributs étendus et permissions de groupe ne sont pas reproduits. Les métadonnées Finder `.DS_Store` sont omises. Un serveur SFTP tiers ne révèle pas forcément toutes les entrées. La coupure complète du transport peut laisser une copie temporaire à examiner. La panne simulée porte sur une écriture explicitement refusée. L’historique de Fichiers porte encore sur les déplacements et les renommages. L’annulation d’une création, la copie interprojets, le presse-papiers de fichiers iOS et les opérations sur sélection multiple restent ouverts.

### Corbeille et historique des créations · `3b23963`

**Actions.** Le [panneau Fichiers](zed/crates/zed_ios/src/view.rs) propose **Mettre à la corbeille** dans le menu d’une ligne, ou ⌘⌫ avec le focus dans le panneau. Le dialogue affiche le chemin complet relatif au projet. Il garde l’entrée visible derrière lui. La confirmation reste obligatoire sur Duo. Un fichier modifié bloque la mise à la corbeille de ce fichier ou de son dossier. L’utilisateur peut annuler puis enregistrer. L’en-tête du panneau donne accès aux éléments récupérables par date et chemin.

**Identité et reprise.** Chaque mise à la corbeille reçoit un identifiant unique. Le [stockage iOS](zed/crates/zed_ios/src/storage_local.rs) et le [service Mac](mac_login.py) conservent les éléments déplacés dans leur propre répertoire privé hors du projet. La liste est relue depuis ce stockage, indépendamment de la pile d’annulation. Le déplacement exige une entrée identifiée et la restauration exige le parent d’origine. Un renommage exclusif protège tout homonyme. La restauration ne reconstitue jamais une copie depuis sa source actuelle. Le [contrôleur](zed/crates/zed_ios/src/trash.rs) actualise l’historique à la confirmation du stockage. Une erreur de transport impose de vérifier le répertoire et la corbeille.

**Vérifications.** Le [scénario Duo](test_entry_rename.py) exécute la séquence sur un projet local et sur une copie de travail temporaire du Mac. Il annule une copie, change l’original, place un homonyme au chemin de la copie, vérifie le refus de restauration puis le contenu restauré. Il restaure un dossier binaire après remise à zéro de l’historique en mémoire. Il teste la création d’un dossier et d’un fichier `[été] test.md`, le refus en présence d’un brouillon, l’annulation par Échap, l’enregistrement puis ⌘Z et ⇧⌘Z. Les [tests du service SSH](test_mac_login.py) couvrent aussi la substitution d’un parent, les liens, les chemins invalides et la falsification du chemin de restauration. Un test dédié interrompt la connexion après le déplacement mais avant l’accusé de réception. Il relance le service pour un autre projet, vérifie l’isolation puis restaure le fichier depuis le projet initial.

**Limites.** La corbeille Zed exige le même volume que le projet. Un serveur SFTP simple ne fournit pas le service `zed-trash`. Les fichiers restent stockés jusqu’à leur restauration. Aucune purge automatique ni suppression définitive. Une entrée par opération. Restent à valider la réaction de l’interface Duo à une coupure SSH au moment de la réponse, une relance complète de l’app avec corbeille non vide, les changements de posture pendant le dialogue et les opérations sur sélection multiple. L’annulation d’un déplacement peut échouer après remplacement physique du fichier lors d’un enregistrement.

### Duplication, chemins et recherche ciblée · `5222cfb`

**Fichiers.** Le [menu de l’entrée](zed/crates/zed_ios/src/view.rs) propose **Dupliquer** et **Chercher ici** au toucher. Le [contrôleur](zed/crates/zed_ios/src/entry_rename.rs) partage le transfert vérifié de Copier avec Dupliquer. La destination est le dossier courant. Le presse-papiers de fichiers et le texte du presse-papiers iOS restent indépendants. Les [raccourcis GPUI](zed/crates/zed_ios/src/ios.rs) dirigent ⌘D vers l’éditeur de code ou la ligne active de Fichiers selon le focus. Une ligne absente ne déclenche pas une opération sur le premier fichier.

**Recherche.** La [requête](zed/crates/zed_ios/src/project_search.rs) conserve le chemin littéral séparément des filtres. Le parcours des ancêtres charge les règles d’exclusion et écarte les dossiers voisins. La croix retire la limite de dossier et [invalide l’aperçu](zed/crates/zed_ios/src/project_find.rs) avant de chercher à nouveau. Le remplacement doit être demandé explicitement sur le nouveau périmètre.

**Essais.** Contrôler les chemins copiés, les deux sélections dans le code, la saisie dans le champ de recherche et les raccourcis de Fichiers. Provoquer une erreur de transfert et vérifier que la coupe précédente reste utilisable après plusieurs duplications. Vérifier les octets, les scripts exécutables, les dossiers vides, les noms numérotés et le refus d’agir en l’absence de sélection. Refaire la recherche depuis un dossier, un fichier et la racine. Comparer les deux résultats ciblés aux quatre résultats globaux. Les [tests du Duo](test_entry_rename.py) contrôlent le contenu sur disque et la reprise de la coupe sur les trois profils.

**Limites.** La duplication porte sur une entrée à la fois, avec les mêmes plafonds que la copie. Le chemin absolu SSH est relatif à l’espace de noms du serveur SFTP. Le service Ce Mac expose le projet à la racine `/`. Une URL de partage pour Fichiers, la sélection multiple et le transfert entre projets restent à intégrer.

### Icône de l’app sur le Duo

Le [processus de compilation](package.sh) utilise le fichier SVG officiel du dépôt Zed comme calque sur un fond opaque. Le système gère la forme de l’icône. La ressource macOS contenait une seconde tuile, des marges et une ombre, visibles sous forme d’un contour blanc sur le Duo.

Le [contrôle des ressources](test-icon.sh) vérifie le catalogue, sa déclaration dans Info.plist et les rendus compilés pour le simulateur et pour iPhoneOS. Le symbole blanc mesure 104 × 104 pixels sur 120 × 120, avec 8 pixels de marge de chaque côté.

Sur le Duo plié en portrait, le [comparatif avec repères](revue/icone/index.html) montre le passage de 146 à 158 pixels sur 180, après un [cadrage intermédiaire à 154](revue/icone/logo-after.png). Les captures en [mode clair](revue/icone/logo-158.png) et [mode sombre](revue/icone/logo-sombre.png) donnent quatre marges de 11 pixels. Une variante à 160 pixels touchait les coins arrondis. Pour détecter ce défaut, `./test-icon.sh accueil.png` mesure aussi la somme minimale des distances d’un pixel blanc aux deux bords adjacents. Sur cette grille, la limite admise est de 30 pixels, contre 28 pour la variante rejetée. Le contrôle compare le dessin installé à la ressource compilée avec une tolérance de 5 % pour le changement de résolution. Les apparences teintées et l’affichage sur appareil physique restent à contrôler.

### Recherche et remplacement du fichier · `248d011`

Le fichier actif passe par [SearchQuery de Zed](zed/crates/project/src/search.rs) sur un instantané du tampon, y compris pour un brouillon SSH. Les [options et contrôles de taille](zed/crates/zed_ios/src/buffer_find.rs) s’appliquent avant la transaction d’édition. La [barre de recherche](zed/crates/zed_ios/src/search.rs) conserve des ancres pour délimiter le texte initialement sélectionné. Elle recalcule les positions après une modification. La saisie, les options et les requêtes récentes restent propres à l’onglet. Les opérations du panneau de recherche globale gardent leur moteur et leur aperçu distincts.

**Essai reproductible.** Sur le simulateur de validation, exécuter `./entry-rename-test.sh` après installation du paquet optimisé. Dans chaque profil, ouvrir `identifiants.txt`, limiter la recherche à la première ligne et vérifier que le compteur passe de quatre à deux occurrences après filtrage de la casse et des mots entiers. Basculer vers le document entier, puis rétablir les deux occurrences. Vérifier la saisie erronée, l’historique, le passage par le menu tactile, les remplacements successifs et leur annulation. Le scénario vérifie aussi la navigation vers un mot situé après un emoji et une assertion arrière suivie d’une capture. Le processus hôte relit le fichier original avant de produire `ZED_BUFFER_FIND_OK` pour chaque profil.

**Bornes actuelles.** Les champs acceptent une ligne et 1 024 octets par motif ou remplacement. Les opérations de sélection et de remplacement groupées acceptent jusqu’à 10 000 résultats. Le brouillon final est limité à 2 Mio. La taille du fichier multipliée par le nombre de signes dollar du remplacement regex est bornée à 16 Mio pour limiter les expansions. Au-delà de 8 Kio, la recherche se fait en arrière-plan. L’historique des 50 requêtes récentes est en mémoire et disparaît à la fermeture de l’onglet. Les résultats globaux éditables, la persistance de l’historique, la saisie multiligne et le surlignage simultané de toutes les occurrences restent à réaliser.

### Aperçu Markdown · `133078c`

**Fonctionnement.** [Le panneau GPUI](zed/crates/zed_ios/src/preview.rs) associe au document actif une entité `Markdown` et le rendu `MarkdownElement` de Zed. Les commandes viennent de `markdown_preview`. Les grammaires Markdown et Markdown inline permettent les injections dans la source. Le registre de langues sert aussi à colorer les blocs de code. Le menu du document regroupe les trois modes d’ouverture. Le panneau peut occuper temporairement l’espace du partage habituel, sans créer de fichier. Il se ferme au changement d’onglet sauf en mode suivi. Sa réouverture après redémarrage reste à faire.

**Intégrité.** L’identité du rendu et le texte analysé sont comparés au brouillon avant d’appliquer une interaction différée. Une case modifie la plage correspondante dans l’éditeur, avec annulation. Le [résolveur de liens](zed/crates/zed_ios/src/markdown_link.rs) décode les noms et les ancres et refuse les cibles externes, absolues ou hors projet. Le chargement des images locales ou réseau reste désactivé.

**Validation.** Exécuter `./markdown-test.sh` sur le Duo QA. Le [scénario](test_markdown_preview.py) ouvre un guide local, puis deux projets de test sur SSH en boucle locale, via Ce Mac et via SFTP manuel. Il vérifie le changement de titre en direct, le retour au code, les déplacements du rendu dans les deux sens, les appuis sur le titre, le lien interne et la case, l’annulation, le rejet d’une interaction périmée et le suivi de `notes%20duo.md#annexe`. Il relit les originaux, fins de ligne CRLF comprises, avant d’émettre `ZED_MARKDOWN_OK`.

**Portée des mesures.** Les événements GPUI et captures proviennent du simulateur en portrait. Le calcul du partage est vérifié sur six surfaces utiles en points. Il empile à 340 × 510 et 570 × 767, juxtapose à 660 × 212 et 855 × 490, et bascule en panneau unique à 340 × 230 et 680 × 140. Les rotations et le pliage en cours de saisie restent à vérifier en conditions réelles. Le test des flèches mesure le sens du défilement, sans comparaison pixel par pixel avec le bureau.

### Lecteur d’images · `e728150`

**Parcours.** Le [lecteur](zed/crates/zed_ios/src/picture.rs) ouvre une image en lecture seule depuis Fichiers et l’ouverture rapide. Un chemin d’image ne crée aucun éditeur texte. La vue occupe temporairement l’espace de travail. Elle désactive les commandes de modification, installe un geste de pincement UIKit et le retire à la fermeture. Elle demande également à GPUI de libérer l’image. Les cinq commandes, l’échelle initiale, les incréments et le calcul du zoom autour d’un point proviennent du [lecteur de Zed](zed/crates/image_viewer/src/viewport.rs). Un retour à 100 % interrompt l’inertie du dernier glissement.

**Données.** Le lecteur ouvre les fichiers locaux via le descripteur du dossier. Les deux parcours SSH valident le chemin canonique du projet, et Ce Mac vérifie aussi l’identité du parent. La lecture binaire et le [décodage](zed/crates/zed_ios/src/raster.rs) ont lieu hors de l’interface. Les plafonds du lecteur sont de 16 Mio sur disque, 4 096 pixels par côté, 48 Mio de pixels RGBA cumulés et 240 trames. Ces plafonds ne modifient pas la limite du texte. Les tests Rust vérifient les sept formats fixes, une animation GIF à deux trames avec ses délais, les canaux de couleur, les dimensions et les rejets.

**Preuves.** Le [scénario sur simulateur](zed/crates/zed_ios/src/picture_smoke.rs) ouvre la capture PNG de Zed sous le nom `Écran.PNG` depuis un brouillon modifié. Il vérifie la zone réellement dessinée, les cinq commandes au clavier, quatre boutons au toucher, le rappel UIKit avec une échelle de 1,5, le glissement, le recentrage, la fermeture, la réouverture par recherche de fichier et deux erreurs de lecture. Le [contrôle hôte](test_image_viewer.py) relit les originaux pour chaque profil, local, Ce Mac et SFTP manuel sur un serveur de test en boucle locale. Il émet `ZED_IMAGE_OK` par profil. Le [test visuel](image-test.sh) compare les captures locales avant interaction et à taille réelle. Il rejette une première vue vide ou deux rendus identiques avant d’émettre `ZED_IMAGE_PIXELS_OK`.

**Portée.** Sur le simulateur Duo, la surface réelle testée est en portrait avec bande à droite. Cinq configurations calculées vérifient le placement en bas, dans le titre, à gauche, à droite ou en haut. Le pincement est testé par invocation du rappel UIKit. La détection physique à deux doigts, les transitions réelles de pliage et de rotation, WebP animé à l’écran, la restauration des onglets d’images, le rechargement automatique et le réglage de l’unité de taille restent à vérifier ou à porter.

### SVG et données tabulaires · `f8589f2`

**Intégration.** Les commandes de l’éditeur ouvrent les composants `SvgPreviewView` et `TabularDataPreviewPane` de Zed sur le tampon actif. Le choix du format vient du chemin local ou SSH, même quand l’éditeur du Duo n’a pas d’objet fichier du bureau. Les raccourcis d’aperçu sont limités au type de document. Quand le rendu a le focus, la fermeture rend le focus à la source et conserve l’onglet. La grille échantillonne au plus 64 lignes pour ajuster ses colonnes sur iOS.

**Inventaire.** Le registre gagne 15 identifiants. Six concernent les aperçus et neuf viennent du sélecteur `picker` chargé avec leurs dépendances. Les neuf commandes du sélecteur n’ont pas été exercées. Deux commandes SVG déjà enregistrées sont maintenant reliées à l’éditeur. Les huit fiches de la section 4.2 distinguent les comportements testés des identifiants enregistrés.

**Essai sur Duo plié en portrait.** Le [scénario GPUI](zed/crates/zed_ios/src/data_smoke.rs) contrôle les pixels du SVG avant et après édition, le suivi d’un autre fichier et le refus d’une image externe. Sur le CSV, il touche la première cellule, étend la sélection au clavier après réinitialisation et vérifie le texte destiné à la copie. Le test préserve le presse-papiers du Mac. L’ajout d’une ligne puis son annulation passent de 30 à 31 puis à 30 lignes. Les trois profils conservent les octets d’origine. La liaison Ce Mac et le serveur SFTP sont des sessions SSH temporaires en boucle locale. Ces essais ne mesurent ni la latence sur réseau mobile ni les changements de posture pendant l’édition.

**Reproduction.** Exécuter [data-preview-test.sh](data-preview-test.sh) sur le Duo QA. Les lanceurs de prévisualisation prennent le verrou commun avant de réinstaller l’application, car une réinstallation peut déplacer le conteneur pendant un autre essai.

### Signatures des fonctions · `f05080b`

**Parcours.** Le menu du langage, la palette et ⌘I demandent `textDocument/signatureHelp` à travers le sous-système SSH de Ce Mac. L’éditeur utilise le même composant de signature que Zed Desktop. Il conserve la coloration, le gras du paramètre courant, l’aide du paramètre et celle de la fonction. Sur iOS, les commandes tactiles mesurent 44 points de côté. La rangée de navigation apparaît seulement quand plusieurs signatures sont disponibles. La croix reste accessible avec une seule signature.

**Contrat du fournisseur.** Un éditeur rattaché à un projet Zed continue d’utiliser son service de langage habituel. Dans un onglet jumelé du Duo, les suggestions et les signatures partagent une file de requêtes. Le Mac reçoit la position en octets et les brouillons ouverts de la même famille. Il convertit la position en UTF-16 et analyse une copie temporaire. Les indices du libellé restent en UTF-16 jusqu’à leur conversion par Zed. La réponse ne contient que les libellés, les paramètres, les indices courants et la documentation en texte simple. Limites de 256 signatures, 256 paramètres par signature et 16 384 caractères par libellé ou champ documentaire. Les limites générales du service SSH s’appliquent aussi.

**Validité.** Juste avant l’envoi et au retour, vérifier l’éditeur actif, le focus, la position, la version du tampon et l’absence de composition en cours. Au retour, comparer aussi les empreintes des brouillons de la famille et le nom du serveur. À la fermeture de la bulle, annuler l’attente dans l’éditeur. L’opération déjà lancée conserve sa place dans la file jusqu’à sa fin. Le choix de l’aide automatique est propre à l’éditeur courant.

**Essais reproductibles.** [signature-test.sh](signature-test.sh) ouvre les projets temporaires sur le Duo plié en portrait. Le [scénario](zed/crates/zed_ios/src/signature_smoke.rs) teste les deux surcharges TypeScript, les flèches UIKit et GPUI, le toucher, le passage du deuxième paramètre au premier, la fermeture et la réponse périmée après déplacement du curseur. Il vérifie la priorité du brouillon Python et les appels JavaScript et Rust après un emoji. Le [contrôle SSH](test_signature_help.py) observe le retour effectif des serveurs, l’absence d’appel pour les profils non jumelés et la conservation des octets CRLF. Les [tests du Mac](test_mac_login.py) couvrent aussi un import non sauvegardé, une réponse vide et les limites de format.

**À vérifier.** Tester les quatre postures pendant que la bulle est ouverte, la composition avec un clavier logiciel sur appareil physique, les très longues signatures et la reprise après interruption de réseau. Le Mac redémarre le serveur de langage pour chaque requête. La latence de l’aide automatique sur un grand projet reste à mesurer.

### Corrections rapides au curseur · `cc03a9f`

**Parcours.** Dans un document compatible ouvert via Ce Mac, choisir **Corrections rapides** dans le menu du langage ou appuyer sur ⌘. La liste de Zed s’ouvre au curseur. Chaque ligne tactile mesure au moins 44 points et la largeur reste dans les limites de l’éditeur. Toucher une ligne ou confirmer avec Entrée applique l’ensemble de ses éditions en une transaction. ⌘Z annule cette transaction. L’écriture du fichier exige toujours un enregistrement.

**Fournisseur.** Le [fournisseur iOS](zed/crates/zed_ios/src/fixes.rs) partage avec les signatures et la complétion la file de requêtes vers Ce Mac. L’ouverture est explicite. Un simple déplacement du curseur ne lance aucun serveur. Le [service SSH](paired_lsp.py) recueille les diagnostics qui recouvrent le curseur, demande `textDocument/codeAction` et résout les propositions différées dans la même session. Il examine au maximum 40 actions et 100 éditions par action. Il accepte les insertions, suppressions et remplacements dans le seul document actif. Il ignore les opérations de fichiers, les changements annotés, les plages en conflit et les versions incompatibles. Aucun appel de commande renvoyé par le serveur n’est exécuté. Pour vtsls, une correction avec suivi `_typescript.applyCodeActionCommand` exige une édition textuelle explicite et une cible unique, sans commande déléguée.

**Intégrité.** L’éditeur utilise une clé opaque à usage unique pour retrouver la proposition confirmée. Il contrôle de nouveau le brouillon, le curseur, le focus, les empreintes des onglets du même langage, les droits d’écriture et la composition en cours. Les positions UTF-16 du serveur deviennent des offsets UTF-8. Les limites de caractères sont vérifiées avant la transaction.

**Essais.** [code-action-test.sh](code-action-test.sh) exerce le Duo plié en portrait. Le [scénario GPUI](zed/crates/zed_ios/src/fix_smoke.rs) corrige `amunt` après un emoji au toucher, annule et rétablit, puis vérifie la fermeture lors d’un déplacement du curseur. Il confirme au clavier une annotation de diagnostic Python et un type Rust. Le [contrôle SSH](test_code_action.py) compare les fichiers CRLF originaux octet par octet et vérifie l’absence de requête de correction en local et en SFTP simple. Les [tests du service](test_mac_login.py) couvrent en plus un import TypeScript, la suppression de texte et le refus de modifications mixtes.

**Reste à valider ou à porter.** Sélection étendue, indicateur de ligne, plusieurs documents, actions de commande, vue du diff avant confirmation, gestes dans les trois autres postures, clavier physique et appareil réel. Les titres proviennent des serveurs et peuvent être en anglais.

### Indices de type et de paramètre · `c874cfc`

**Parcours.** Le menu du langage et ⌃: activent ou masquent les indices dans l’éditeur actif d’un projet Ce Mac. L’affichage est désactivé à l’ouverture. Les caractères ajoutés à l’écran suivent le texte lorsque les lignes se replient. Quand le serveur fournit des éditions, **Accepter les indices sélectionnés** applique celles que recouvrent les sélections ou les curseurs. Les libellés sans édition restent informatifs. ⌘Z annule l’ensemble en une seule fois.

**Rendu et cohérence.** Le [fournisseur iOS](zed/crates/zed_ios/src/hints.rs) utilise la même file SSH que les suggestions. Le Mac traite `textDocument/inlayHint` sur le brouillon de l’onglet et résout les éditions différées avant la fermeture du serveur. Le [convertisseur de Zed](zed/crates/project/src/lsp_command.rs) fournit les ancres et les espacements. La [couche d’affichage de l’éditeur](zed/crates/editor/src/inlays/paired_hints.rs) maintient les indices en dehors du texte. Sur iOS, le rendu ajuste les couleurs trop faibles avec le calcul de contraste APCA de Zed et une cible de 45. La teinte dépend du thème.

Une édition invalide les indices des onglets du même serveur. Après 650 ms sans autre modification, l’éditeur actif redemande les indices s’ils restent activés. La fermeture de la vue ou la désactivation annule l’attente. Le résultat doit correspondre au document actif, à sa version et aux empreintes des brouillons de la même famille. L’acceptation vérifie à nouveau la version, les droits d’écriture, la visibilité, les plages en conflit et la composition en cours. Les libellés ne servent jamais à fabriquer une édition.

**Essais reproductibles.** [inlay-test.sh](inlay-test.sh) exerce les profils local, Ce Mac et SFTP. Sur le Duo plié en portrait, le [scénario](zed/crates/zed_ios/src/hint_smoke.rs) vérifie que le type et les noms de paramètres TypeScript restent dans l’affichage après un emoji. Il impose successivement les dimensions GPUI 376 × 526, 638 × 294, 624 × 802, 828 × 504 puis 376 × 526. À chaque étape, il mesure les bornes, contrôle les libellés et compare le texte transmis au système de saisie avec la source initiale. Il copie ensuite le document et compare le presse-papiers à la source. Il désactive les indices pendant une requête, accepte trois éditions Python à trois curseurs, annule et attend le rafraîchissement. Il accepte aussi un type Rust obtenu par résolution. Les originaux CRLF restent inchangés. Aucun appel de ce type ne part du projet local ou SFTP simple. Les [tests du Mac](test_mac_login.py) couvrent en plus JavaScript, les coordonnées UTF-16 invalides, les commandes et les éditions qui se chevauchent.

**Limites.** La demande couvre le document entier, avec au plus 512 indices examinés, 128 résolutions différées et 32 éditions par indice. Les liens, commandes et infobulles des libellés ne sont pas transmis. Vérifier encore le défilement dans les grands fichiers, le chargement à la demande par zone visible, les volets miroirs, le double toucher sur appareil et les transitions de posture du système. La matrice GPUI teste les dimensions utiles de la vue, sans manipuler la charnière.

### Formatage à la demande et à l’enregistrement · `8882113`

**Parcours.** Dans un document compatible de Ce Mac, ouvrir le menu du langage puis choisir **Formater le fichier** (⇧⌘I) ou **Formater les sélections**. Le résultat manuel modifie le brouillon et le point de l’onglet signale la modification. Aucune barre supplémentaire ne décale le code. **Formater à l’enregistrement** vaut pour l’onglet jusqu’à sa fermeture et reste désactivé par défaut. La commande **Enregistrer sans formater** court-circuite ce choix. **Tout enregistrer** attend les résultats des onglets modifiés concernés avant de lancer les écritures habituelles.

**Traitement.** Le [service du Mac](paired_format.py) utilise vtsls pour JavaScript et TypeScript, Ruff 0.17.6 pour Python et rustfmt pour le document Rust entier. Le [client Duo](zed/crates/zed_ios/src/formatting.rs) reprend les options d’indentation de Zed. Les sélections sont converties des offsets UTF-8 du brouillon aux coordonnées UTF-16 du protocole. Les formateurs en ligne de commande reçoivent le texte sur leur entrée standard dans un répertoire temporaire isolé. Le protocole ne propose aucun champ de commande à lancer. Le Mac traite une demande à la fois, accepte une demande en attente pendant trois secondes au plus et refuse les suivantes. Le délai global de 16 secondes s’applique à chaque demande, attente comprise.

**Protection du brouillon.** Pour chaque résultat, le client contrôle le serveur et l’empreinte SHA-256 du texte d’entrée. Il calcule ensuite les différences avec le moteur du tampon de Zed. Il revalide le projet, l’onglet actif, les versions, les sélections ciblées, la saisie en cours et les droits avant toute édition. Une réponse périmée ou une erreur empêche l’application du lot et l’enregistrement demandé. Chaque tampon modifié reçoit une transaction annulable. Une nouvelle demande sans différence laisse l’historique intact. Les écritures gardent les contrôles de conflit du stockage. Une erreur de stockage après le début des écritures peut laisser des fichiers déjà enregistrés.

**Validation.** [format-test.sh](format-test.sh) exerce le profil Ce Mac et contrôle l’absence de requête sur les profils local et SFTP. Le [scénario iOS](zed/crates/zed_ios/src/format_smoke.rs) teste les commandes clavier UIKit et GPUI, deux sélections après un emoji, un second formatage sans différence, l’annulation et le rétablissement. Une modification pendant le calcul fait échouer la demande. Le scénario vérifie aussi rustfmt, l’enregistrement Python simple et groupé, le contournement du formatage et les octets CRLF sur disque. Les [tests du Mac](test_mac_login.py) couvrent en plus les requêtes concurrentes, les plages Python, le rejet des options invalides et le chevauchement des éditions. Le contrôle complémentaire `logs/fm-options.py` de l’archive vérifie les tabulations et trois espaces en JavaScript, Python et Rust, puis le refus d’une syntaxe invalide en Python et Rust.

**Limites.** La sélection est limitée à 64 plages. Un outil peut reformater toute l’instruction. Le formatage des lignes modifiées uniquement, les commandes personnalisées, la configuration de formateur du dépôt et la persistance du choix par langage restent à porter. La limite de réponse est de 2 Mio après encodage JSON. Les essais de formatage sur le simulateur Duo couvrent le portrait plié. Il reste à vérifier les changements de posture pendant une demande et l’appareil physique.

### Vim et Helix · `9fe781f`

**Choix du mode.** Dans le menu du langage, **Modes Vim et Helix…** regroupe les deux commandes du bureau. Le réglage est commun aux onglets, conservé sur l’iPhone et désactivé par défaut. Activer un moteur désactive l’autre. Les champs de formulaire restent des éditeurs à une ligne. Le changement de mode attend la fin d’une composition en cours. L’indicateur de la rangée d’onglets passe dans l’en-tête quand cette rangée est masquée. Toucher **NORMAL** entre en insertion. Toucher **INSERT** équivaut à Échap. Le clavier physique conserve aussi Échap pour fermer les suggestions avant de quitter le mode.

**Moteur.** Les [réglages du Duo](zed/crates/zed_ios/src/modal.rs) configurent les paramètres Vim et Helix de Zed. Les [liaisons du bureau](zed/assets/keymaps/vim.json) sont chargées quand un des deux modes est actif. Le [module de Zed](zed/crates/vim/src/vim.rs) attache son état à chaque éditeur compatible. Les mouvements, compteurs, opérateurs, sélections et transactions passent par ses gestionnaires. Les actions de changement d’onglet ciblent les onglets du Duo. La recherche mobile partage désormais les définitions de commandes de la bibliothèque de recherche du bureau.

**Entrée iOS.** UIKit exige une sélection et un éditeur acceptant la saisie pour conserver le clavier. Le [gestionnaire de texte](zed/crates/editor/src/input.rs) continue de fournir cette sélection pendant le mode normal, tout en maintenant la barrière entre commande et modification. Le [pont de saisie](zed/crates/vim/src/ios.rs) envoie les caractères de commande au moteur de raccourcis GPUI après revalidation du focus. Il ne rejoue pas un texte de plusieurs caractères comme une macro. Une saisie attendue par un opérateur suit le traitement du moteur. Le mode insertion garde la saisie de texte Unicode. Les résultats d’une autocorrection portant sur une plage existante sont ignorés en mode commande.

**Essais.** [modal-test.sh](modal-test.sh) enchaîne trois lancements avec des projets jetables. Le [banc d’essai](test_modal.py) transmet le seul réglage de mode enregistré au lancement suivant. Le [scénario sur simulateur](zed/crates/zed_ios/src/modal_smoke.rs) utilise la méthode `insertText:` du composant UIKit actif, des raccourcis GPUI, le bouton tactile et Échap. Il teste la suppression d’un ou deux mots, les retours arrière, une insertion avec emoji, le mode visuel et le passage entre onglets avec ou sans compteur. Il vérifie la sélection puis la suppression d’une ligne dans Helix, la reprise des modes et le retour à l’édition standard. Les originaux CRLF et le second fichier restent intacts dans les trois projets. La suite `cargo test --locked -p vim --features util/debug-embed --lib` a aussi exécuté 594 tests sur Mac.

**Limites.** La mesure du focus texte de la section 9 correspond au mode standard. Les 262 commandes `vim::` sont inscrites au registre et aucune ne s’annonce dans ce contexte. Les deux commandes d’activation restent disponibles. Les commandes déclarées dans le registre ne sont pas toutes disponibles selon le mode et le contexte. Restent notamment les commandes Ex, la recherche modale, les raccourcis personnalisés, la validation des registres et macros, les touches mortes et les combinaisons Ctrl ou Option sur un clavier physique. Les tests de ce lot utilisent le Duo plié en portrait. Il reste à rejouer les gestes pendant les transitions entre écrans et avec des méthodes de saisie multilingues.

### Recherche Vim et Helix · `b0163c4`

**Intégration.** En l’absence du panneau de bureau, les [actions de recherche de Vim](zed/crates/vim/src/normal/search.rs) transmettent au [Duo](zed/crates/zed_ios/src/modal_find.rs) le sens de recherche, le compteur et les options de l’action. La détection du mot est commune au bureau et au Duo. Le moteur de recherche de Zed parcourt un instantané du brouillon local, Mac ou SFTP. Le formulaire ne fait aucun appel au serveur. En validant, le [moteur modal](zed/crates/vim/src/ios.rs) reçoit la cible sous forme d’ancres. Vim réutilise son moteur de mouvements et d’opérateurs. Helix sélectionne le résultat.

**Interface.** Le champ, le sens, le rang et la coche occupent une rangée temporaire. La frappe montre la cible et fait défiler le texte si nécessaire. Échap ou **Annuler** ferme le champ et restitue le défilement sans changer la sélection. La validation conserve le motif et ses options dans l’onglet. Un champ vide reprend le motif précédent. Le contrôle `n` poursuit dans le sens de la dernière recherche Vim confirmée, `N` l’inverse pour un saut. Le calcul du [rang](zed/crates/zed_ios/src/buffer_find.rs) boucle dans les deux sens et réduit le compteur modulo le nombre de correspondances.

**Validation.** Pour un instantané de plus de 8 192 octets, la recherche se fait en arrière-plan. La saisie diffère l’aperçu de 80 ms. La validation lance le calcul sans délai. Avant de déplacer le curseur ou d’exécuter un opérateur, vérifier le focus, le document, le mode, la révision, les sélections et l’absence d’un autre opérateur. Un changement de cible invalide la commande. L’annulation abandonne le travail restant.

**Reproduction.** Sur un Duo QA plié en portrait, exécuter `./modal-test.sh vim.png helix.png recherche.png`. Le [scénario](zed/crates/zed_ios/src/modal_smoke.rs) utilise la saisie UIKit, un toucher sur la coche, les touches GPUI et la commande de validation. Les fichiers jetables contiennent « mot » et « motard », des accents, un emoji et un fichier de 2 502 lignes en CRLF. Vérifier le retour à l’origine du défilement, l’annulation de la suppression, le refus d’une révision ou sélection obsolète et la position UTF-16 du dernier résultat. Le [pilote](test_modal.py) compare les fichiers sur disque après chaque exécution.

**Écarts à vérifier.** Les commandes Ex, les variantes de recherche sur plusieurs sélections ou en bloc, la reprise entre onglets et les macros restent à comparer au bureau. La prévisualisation colore la cible active. Le champ reprend les limites de la recherche dans un fichier, soit un motif sur une ligne de 1 024 octets maximum. Il reste à tester les transitions de posture pendant une recherche et le clavier externe sur appareil.

**Comparaison avec le bureau.** Les tests de référence sont [test_search, test_d_search, test_backwards_n et test_v_search](zed/crates/vim/src/normal/search.rs) et [test_helix_select_next_match](zed/crates/vim/src/helix.rs). L’index affiche les raccourcis Helix dans les contextes qui lui sont réservés et garde la condition GPUI complète dans le détail de chaque commande.

**Contrôle de la disposition · `f58dff5`.** Sur le simulateur avec le clavier logiciel, une première mesure de 382 × 281 points ne suffit pas pour l’affichage Markdown superposé en deux vues. Le [scénario Markdown](zed/crates/zed_ios/src/workspace_smoke.rs) attend désormais le retour de la place nécessaire après la fermeture du clavier, puis exige une vue partagée. Avec le clavier ouvert, le bouton en forme d’œil permet de passer du texte à l’aperçu. Ce second commit ne touche que les tests du simulateur.

### Commandes Ex et marques Vim · `8c7fb16`

**Parcours.** Dans un document texte, activer Vim dans le menu du langage puis taper `:` en mode normal. La commande remplace temporairement les actions de l’en-tête. Le contenu du rail reste accessible. Le [guide des commandes](README.md#commandes-vim-sur-le-duo) donne les touches, les plages et le comportement de la confirmation.

**Répartition.** Le [module Vim](zed/crates/vim/src/ios_ex.rs) résout les plages, marques, options et actions à partir du code du bureau. Le [module mobile](zed/crates/zed_ios/src/ex.rs) prend en charge le champ UIKit, les requêtes de sauvegarde et de fermeture, les trois panneaux et la revue des remplacements. Chaque onglet garde son historique en mémoire. Les marques locales suivent les modifications du document par ancrage. La palette d’actions reste disponible hors de cette ligne.

**Édition.** Calculer les correspondances sur une copie immuable du document. Sans option globale, ne retenir que la première occurrence de chaque ligne, sauf si `gdefault` inverse ce choix. Le drapeau `n` compte sans écrire. Avec `c`, différer toutes les écritures jusqu’à la fin des décisions. Échap abandonne aussi les choix précédents. Si le texte ou la sélection change, refuser les résultats devenus obsolètes. Les modifications validées forment une seule opération annulable. Refuser les fichiers en lecture seule et tout résultat au-delà de la taille autorisée.

**Essais reproductibles.** Après compilation, lancer `./ex-test.sh commande.png confirmation.png`. Le [pilote](test_ex.py) prépare des projets temporaires sur les profils local, Ce Mac et SFTP. Le [scénario GPUI](zed/crates/zed_ios/src/ex_smoke.rs) contrôle les positions UTF-16, le rappel, les marques, les plages, la casse, les captures, le remplacement par un espace, le tri, la confirmation tactile, l’annulation, le changement de révision, les panneaux et les onglets. Après `:w` et `:wq`, le pilote relit les octets, y compris les caractères accentués, l’emoji et les CRLF. Les dix entrées `ZED_EX_OK` de la section 4.2 décrivent des gestes de ce scénario, et non dix suites indépendantes.

**Limites.** Commande sur une ligne de 4 096 octets au maximum. Motif et remplacement limités à 1 024 octets chacun. Limite de 10 000 remplacements par opération. Pas de shell, d’écriture partielle, de fermeture forcée ni de marques inter-fichiers. Les options de substitution acceptées sont `g`, `i`, `I`, `n` et `c`. Le test porte sur le Duo plié en portrait. Il reste à comparer les autres commandes Ex, la saisie avec clavier physique et les changements de posture pendant une revue. La présence d’une action dans le registre GPUI ne suffit pas à valider son comportement.

### Prédictions dans Editor · `b25f0e6`

**Parcours.** Dans le menu du langage, choisir **Prédictions…**. Le [guide](README.md#prédictions-dans-léditeur) décrit la saisie et les raccourcis. Le [délégué du port](zed/crates/zed_ios/src/predictions.rs) implémente `EditPredictionDelegate`. Le moteur du bureau présente le texte grisé et effectue les insertions, l’acceptation partielle et l’annulation. Le port conserve la suite uniquement si les caractères ajoutés correspondent au début de la proposition, avec le même préfixe et le même suffixe.

**Sources.** Le [calcul local](zed/crates/zed_ios/src/prediction_text.rs) cherche jusqu’à six suites distinctes dans les lignes précédentes de l’onglet. Il traite les blocs indentés, évite de répéter le texte après le curseur et attend au moins 220 ms après une frappe automatique. La [requête Qwen](agent_local.py) est une action explicite du simulateur vers le service sur la boucle locale. Le client ignore les proxys, refuse les redirections et ne transmet ni chemin, ni historique de discussion, ni autres fichiers. Un extrait du brouillon quitte le simulateur pour le Mac, même si le document vient d’un serveur SSH. La sélection des chemins exclus est fixe. Elle complète les exclusions par défaut du bureau pour les documents iOS sans objet de fichier Zed.

**Validité.** Vérifier la révision du buffer, la position du curseur et la génération de la requête avant de présenter la réponse. Abandonner la requête quand le document perd le focus. Ne pas interrompre le calcul hors ligne si le menu de complétion apparaît momentanément pendant la frappe. L’éditeur garde la priorité pour les complétions et les extraits. Fermer une prédiction ne doit pas modifier le document. Un déplacement du fichier ou d’un dossier parent retire le fournisseur attaché à l’onglet.

**Reproduction.** Avec `./agent-local.sh` actif, lancer `./prediction-test.sh texte.png modele.png`. Le [pilote](test_predictions.py) vérifie que les fichiers du projet temporaire conservent leurs octets CRLF et UTF-8. Le [scénario](zed/crates/zed_ios/src/prediction_smoke.rs) ouvre le document, vérifie deux propositions, la navigation, la saisie UIKit, l’acceptation progressive, l’annulation, la désactivation, une réponse Qwen après changement d’onglet et une demande sur un fichier exclu. Sur le modèle de test, la suite acceptée de `def add(a, b):` puis `return ` est `a + b`. Cette observation ne mesure pas la qualité du modèle sur d’autres programmes. Les sept fiches `ZED_PRED_OK` partagent le même scénario.

**Écarts.** Le déclenchement automatique utilise le contenu du fichier uniquement. Qwen est réservé à la boucle locale du simulateur. Les remplacements de code existant, les prédictions de la prochaine position d’édition, la navigation inter-fichiers, les réglages personnalisés par projet, les services commerciaux et la validation sur appareil restent ouverts. Les touches de ce scénario sont injectées dans GPUI. Il reste à vérifier leur interception par iOS avec un clavier physique.
