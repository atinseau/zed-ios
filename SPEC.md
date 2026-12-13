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

## 9. Mesure actuelle et historique des essais

L’[inventaire hors ligne](spec/Parite.html) se filtre par lot, famille, nom, version et présence dans le registre. Son [export CSV](spec/actions.csv) conserve les identifiants. Le [mode de génération](spec/README.md) précise les sources et les limites.

| Ensemble observé | Nombre | Lecture |
| --- | ---: | --- |
| Zed 1.34.0 compilé sur le Mac | 1 401 | Référence principale |
| Zed 1.32.0 installé sur le Mac | 1 399 | Compatibilité, dont cinq identifiants absents de la 1.34 |
| Union des deux bureaux | 1 406 | Sept identifiants présents seulement en 1.34 côté bureau |
| Simulateur iOS | 705 | 700 identifiants partagés avec la 1.34 et cinq propres au port |
| Identifiants 1.34 absents du registre mobile | 701 | Rechercher aussi les adaptations existantes avant de conclure à une fonction manquante |
| Au focus d’un fichier texte | 336 | Actions annoncées dans le contexte GPUI testé. La présence d’un gestionnaire ne garantit pas la parité du résultat. |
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

**Reste à valider.** Le fil ne survit pas à la fermeture de l’onglet. La modification de documents non ouverts, l’agent ACP, les outils et autorisations, les réponses progressives, l’annulation groupée, les conflits avec un agent concurrent, les longs contextes et les quatre postures sur cette révision restent ouverts. Le test du modèle et le test tactile sont deux scénarios distincts. La capture montre le scénario tactile déterministe.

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

**Écarts.** Le Duo nécessite encore un onglet ouvert pour consulter les fils. Une requête en cours peut perdre sa réponse à la fermeture de l’onglet. La reprise des pièces jointes et des propositions, le transfert des fils desktop, la recherche de correspondances dans le texte affiché, les profils d’agents ACP, les outils MCP, la diffusion progressive et la validation de ce panneau dans les quatre postures restent ouverts.
