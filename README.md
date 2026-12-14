# Zed sur iPhone Duo

Ce port iOS indépendant utilise le composant Rust `editor::Editor`, les buffers, les commandes, les grammaires et le rendu GPUI de [Zed 07bdb60](https://github.com/zed-industries/zed/tree/07bdb60c87f89c437caf2064da241397e8ed1c3a). Le point d’entrée iOS et les panneaux pour le Duo vivent dans [crates/zed_ios](zed/crates/zed_ios). Les sources restent sur la branche locale `ios/duo`.

[Déplié en paysage](captures/duo-ouvert-paysage.png) · [Déplié en portrait](captures/duo-ouvert-portrait.png) · [Plié en paysage](captures/duo-plie-paysage.png) · [Plié en portrait](captures/duo-plie-portrait.png)

[Spécification de parité](SPEC.md) · [Inventaire interactif](spec/Parite.html) · [Actions CSV](spec/actions.csv)

## Utilisation

Dans Device Hub, sélectionner **Zed – iPhone Duo** puis **Zed**. L'ancienne application Zed Lab conserve ses données dans un autre conteneur. Le projet local `clock` présent sur ce simulateur contient une copie des sources de la crate de Zed. Une installation neuve démarre avec la liste de projets vide.

- **Projets → Nouveau projet** crée un dossier dans Documents. Sur iOS, les projets sont accessibles dans Fichiers sous Sur mon iPhone → Zed. Utiliser **+** et l’icône du dossier pour créer des fichiers et des sous-dossiers.
- **Projets → Projets récents** (⌥⌘O ou ⌃R) retrouve les derniers dossiers locaux et SSH. Chercher par nom, chemin ou serveur. Toucher une ligne ou utiliser les flèches et Entrée pour reprendre le projet. L’icône du dossier désigne l’iPhone, celle du serveur désigne SSH. Le bouton **…** (⌘K) ouvre le choix entre les projets de l’iPhone et les serveurs SSH.
- **Retirer des récents** avec la croix d’une ligne ou ⇧Retour arrière laisse les fichiers et les profils SSH intacts. Le dossier local perd sa disposition enregistrée. Pour un serveur, le bouton **Reprendre** reste disponible dans **SSH**. L’historique retient jusqu’à 32 projets, dont le dernier projet local. Zed masque le projet en cours.
- **Fichiers** affiche le dossier courant. La flèche remonte d’un niveau. Un point marque les onglets modifiés. Enregistrer avant de quitter. Une relance restaure jusqu’à douze onglets du dernier projet local à partir des fichiers enregistrés. Si iOS interrompt Zed, ouvrir **Projets → Récupérer les brouillons**. Le bouton apparaît quand des points de reprise d’une session précédente existent.
- **Fichiers → … → Ouvrir…** donne accès aux onglets permanents ou temporaires, à la comparaison avec le fichier actif et à l’aperçu Markdown ou SVG selon le fichier. **Ouvrir à droite** et **Ouvrir en bas** gardent les deux fichiers visibles lorsque l’espace le permet. Les deux vues partagent les modifications si vous choisissez le même fichier.
- Toucher le nom du fichier ouvre un onglet permanent. **Espace** ouvre un onglet temporaire en italique. La première modification ou l’épinglage garde l’onglet. Une nouvelle ouverture temporaire peut remplacer le précédent après une lecture réussie.
- **Page précédente** et **Page suivante** déplacent la sélection d’une demi-page dans Fichiers. En mode Vim, utiliser **Ctrl+U** et **Ctrl+D**, puis **zt**, **zz** ou **zb** pour placer la sélection en haut, au centre ou en bas. **v** et **o** ouvrent un volet, **t** et **Entrée** gardent l’onglet.
- **Fichiers → … → Renommer** modifie le nom dans son dossier. L’icône de lien place le chemin relatif dans le presse-papiers. En mode standard dans Fichiers, utiliser les flèches puis Entrée ou F2 pour renommer et ⇧F10 pour le menu. Le nom est sélectionné jusqu’à la dernière extension. Pour un dossier, la sélection inclut les points.
- **Fichiers → … → Dupliquer** ou ⌘D crée une copie à côté de l’entrée. Une coupe en attente et le texte du presse-papiers restent disponibles. Échap garde le nom proposé. Dans le code, ⌘D ajoute l’occurrence suivante et ⌘K puis ⌘D passe la dernière occurrence sélectionnée.
- **Chemin relatif** ou ⌥⇧⌘C copie le chemin depuis la racine du projet. ⌥⌘C copie le chemin absolu dans le conteneur iOS ou le chemin SFTP connu du serveur. Dans l’éditeur, ⌘K puis P copie celui du document actif. Sur **Ce Mac**, `/` correspond au projet partagé.
- **Chercher ici** ou ⌥⇧⌘F limite la recherche au dossier sélectionné, ou au parent du fichier sélectionné. Les noms contenant des virgules ou des crochets sont pris littéralement. La croix à côté du chemin retire cette limite et annule l’aperçu de remplacement en cours.
- **Fichiers → … → Copier** ou ⌘C mémorise la sélection dans le projet. Choisir **Coller ici** ou ⌘V pour dupliquer. Les copies incluent les sous-dossiers, dossiers vides, fichiers binaires et scripts. La source est relue sur disque au moment du collage. Enregistrer d’abord pour inclure un brouillon. Une copie réussie peut être répétée. En cas de collision dans le dossier affiché, le nom proposé est sélectionné pour le modifier. Échap conserve la copie avec ce nom.
- **Ouvrir après collage** dans le menu **…** d’un fichier ouvre par défaut les copies de texte compatibles dans leur propre onglet. Le réglage est mémorisé. L’ouverture reste limitée aux documents texte de 2 Mio. La copie accepte jusqu’à 16 Mio au total et 512 éléments, racine comprise. Les liens, entrées spéciales et dépôts imbriqués ne sont pas pris en charge. Relancer le service **Ce Mac** à jour pour copier des dossiers.
- **Fichiers → … → Couper** prépare le déplacement. Ouvrir le dossier de destination puis toucher **Coller ici**, ou choisir **… → Coller dans ce dossier** sur le dossier voulu. Un collage supplémentaire copie depuis le nouvel emplacement. La croix ou Échap annule la sélection. Une collision ajoute ` copy`, puis ` copy 1` avant l’extension. Le fichier ne change d’emplacement qu’après le collage. Pour déplacer et renommer en une fois, saisir par exemple `archive/total.py` dans **Renommer**. Le sous-dossier doit exister.
- **Au clavier dans Fichiers**, couper avec ⌘X, remonter avec ← ou ⌘↑, choisir un dossier avec ⌥↓ ou ⌥↑ puis coller avec ⌘V. Sur un fichier, le collage vise le dossier courant. Sur un dossier, il vise le dossier sélectionné. → entre dans un dossier. Le presse-papiers de déplacement est propre au projet et ne transfère aucun contenu à iOS.
- **Annuler un renommage ou un déplacement** avec ⌘Z dans Fichiers ou via **…**. ⇧⌘Z le rétablit. Le menu indique quel chemin va changer. Les onglets gardent leur texte et leurs épingles. L’éditeur conserve son propre historique. Un enregistrement qui remplace le fichier sur disque peut empêcher l’annulation du renommage. Pour **Ce Mac**, relancer le serveur avec la version à jour de `mac-ssh.sh`.
- **Fichiers → … → Mettre à la corbeille** ou les touches ⌫, Suppr et ⌘⌫ demandent confirmation. Enregistrer les brouillons concernés avant de continuer. ⌘Z dans Fichiers peut aussi annuler une création ou une copie. ⇧⌘Z restaure les données de la copie, même si sa source a changé.
- **Restaurer** — Toucher la corbeille dans l’en-tête de Fichiers et choisir une entrée datée. La restauration exige le dossier d’origine et un nom libre. En cas de conflit, renommer l’homonyme puis réessayer. Sur **Ce Mac**, relancer le service à jour. La corbeille Zed est privée au projet, hors du dépôt, sur le volume de l’iPhone ou dans `~/Library/Application Support/Zed Duo/Trash` sur le Mac. Elle reste distincte des corbeilles de Fichiers et du Finder. Le SFTP simple ne propose pas de suppression. Les éléments conservés occupent de l’espace tant qu’ils ne sont pas restaurés.
- **Menu du langage → Onglets… → Rechercher un onglet** affiche les fichiers ouverts dans le volet courant. ⌃Tab présélectionne le dernier fichier consulté, ⌃⇧Tab commence à la fin de la liste. Chercher par nom ou chemin, puis toucher la ligne ou valider avec Entrée. Échap annule. ⌃Retour arrière ferme la sélection, avec confirmation pour un document modifié.
- Dans une vue divisée, **Tous les onglets** permet de rejoindre l’autre volet. **Ouvrir dans ce volet** garde le côté actif et y ouvre une deuxième vue du même document. Les deux vues partagent les modifications.
- **Menu du langage → Onglets…** regroupe l’épinglage, le déplacement et la fermeture. Toucher la punaise pour détacher un onglet. ⌘K puis ⇧Entrée épingle ou détache. ⌥⌘→ et ⌥⌘← passent au suivant ou au précédent. ⌃1 à ⌃9 accèdent directement aux onglets, ⌃0 va au dernier. ⇧⌘E ouvre le dossier du fichier dans **Fichiers** et le fait défiler jusqu’à la ligne sélectionnée.
- **Fermer et rouvrir** — ⌘W ferme l’onglet actif sauf s’il est épinglé. ⌥⌘T ferme les autres. ⌘K puis U ferme les onglets sans modification, E ceux de gauche, T ceux de droite et W tous les onglets non épinglés. Chaque fichier modifié demande une décision. Annuler arrête la série. ⇧⌘T rouvre le dernier fichier fermé à partir de la version actuelle du disque. Si aucun onglet ne reste, ouvrir **Fichiers → Rouvrir le dernier onglet**.
- **Au redémarrage**, Zed retrouve les épingles du dernier projet local, les sélections et la position de lecture. En double vue, il rétablit aussi la séparation, le zoom et la vue active. La place disponible détermine combien de vues restent visibles. Les connexions SSH restent manuelles.
- **Menu du langage → Volets…** affiche deux vues du même fichier avec **Diviser à droite** ou **Diviser en bas**. Ouvrir un autre fichier dans la vue active pour comparer les deux. Avec deux onglets déjà ouverts, **Déplacer à droite** ou **Déplacer en bas** garde l’onglet voisin en face.
- **Changer de volet** en touchant son titre ou son contenu. Le premier appui active la vue. Glisser la poignée centrale pour régler la taille. La croix dans le titre du volet actif réunit les vues et garde les fichiers ouverts. Quand le clavier réduit la place, utiliser **Volets → Autre volet** ou ⌘1 et ⌘2. Pour superposer les vues sur le petit écran, choisir **Diviser en bas** et masquer le clavier.
- **Clavier des volets** — ⌘\\ crée une vue à droite. ⌘K puis une flèche choisit la direction. ⌘K puis ⌘ et une flèche active la vue voisine. ⌘K puis ⇧ et une flèche permute les deux vues. ⇧Échap agrandit ou rétablit le volet.
- **Reprise** écrit automatiquement le texte modifié, y compris celui des fichiers SSH, dans le conteneur privé de l’app. Sur demande, Zed crée des copies dans un nouveau projet local `Reprise-…` de Documents. La copie est relue avant retrait du journal. Les originaux restent inchangés. Les dernières frappes peuvent encore attendre leur écriture. Les fins de ligne mixtes sont normalisées en LF. Les copies dépassant 2 Mio ou invalides restent en attente. Il n’y a pas encore de fusion ni de restauration automatique vers un hôte.
- Le [menu du fichier](captures/duo-menu.png) porte le nom du langage actif, par exemple **HTML ⌄** ou **Rust ⌄**. Il donne accès au chemin, à **Enregistrer sous…**, aux outils de langage disponibles et à **Annuler** et **Rétablir** quand le clavier est fermé. Le menu s’ouvre par-dessus le code. Toucher en dehors du menu pour le refermer.
- **Actions** propose les raccourcis d’édition courants puis sept groupes repliables. Toucher un groupe pour voir ses commandes. Pour rechercher dans l’ensemble, ouvrir la loupe ou utiliser **⇧⌘P** depuis le document. Le filtre accepte les libellés français, les noms Zed tels que `editor::SortLinesByLength` et, en l’absence de correspondance directe, les abréviations. Il inclut aussi les commandes du fichier, les outils HTML disponibles et les panneaux Git, Agent, SSH, Projets et Extensions. Les commandes dépendent du document actif et des droits d’écriture.
- **Résultats** — Toucher un résultat ou utiliser ↑ et ↓ puis Entrée sur le clavier externe. Échap revient à l’éditeur. Retour sur le clavier tactile masque le clavier. **Ajouter l’occurrence suivante** conserve la sélection et en ajoute une autre. Sur mobile, **Tout replier** refuse les documents de plus de 512 lignes ou dont le nombre de lignes multiplié par la taille du texte en UTF-8 dépasse 4 Mio.
- **Chercher** compte les occurrences dans le fichier actif. Toucher ‹ ou › pour passer au résultat précédent ou suivant, avec retour à l’autre bout du fichier. Le compteur indique le rang du résultat souligné et le total. Si **Actions** masque la recherche, rouvrir **Chercher** dans le même onglet pour reprendre la saisie et la sélection. Quand le clavier logiciel apparaît, le bandeau de saisie affiche annulation, rétablissement, tabulation, ponctuation et fermeture du clavier.
- Dans **Chercher** (⌘F), ouvrir **…** pour choisir **Casse**, **Mot entier** ou les expressions régulières (`.*`). Pour limiter la recherche, sélectionner le texte avant d’ouvrir la barre puis toucher **Sélection**, ou utiliser ⌥⌘L depuis le code. Les flèches ↑ et ↓ rappellent les requêtes de cet onglet. ⌥Entrée sélectionne les résultats pour une édition multicurseur.
- **… → Remplacer** ou ⌥⌘F affiche le deuxième champ. **Remplacer** (Entrée dans ce champ) applique une modification. **Tout remplacer** (⌘Entrée) modifie l’ensemble des résultats en une seule opération annulable. Vérifier la portée et le compteur avant de valider. Un champ vide efface les correspondances. Par exemple, avec les expressions régulières, `id(\d+)` et `réf-$1` transforment `id20` en `réf-20`. Enregistrer ensuite pour écrire le fichier local ou distant.
- Depuis le code, ⌘E mémorise la sélection ou le mot sous le curseur. ⌘G et ⇧⌘G parcourent les résultats sans ouvrir la barre.
- **Projets, Fichiers, Git, Agent, Extensions, SSH et Actions** se partagent une seule barre. Elle suit la bande libre à droite, à gauche ou en haut. Faire défiler la barre latérale quand la hauteur manque, notamment en paysage sur l’écran extérieur. Le menu ☰ prend le relais quand le clavier laisse moins de 320 points de hauteur et qu’il n’y a pas de bande supérieure. Avec au moins 650 points de largeur utile, toucher un bouton ouvre son panneau à côté du code. Toucher le bouton actif le referme. Sur un écran étroit, le panneau remplace le code et **Éditeur** y ramène. **Chercher** et **Enregistrer** restent dans l’en-tête du document. La hauteur du clavier suit le guide UIKit. Si le clavier laisse moins de 290 points de hauteur, le nom du fichier remplace temporairement les onglets.
- La coloration comprend Rust, Python, C, Go, TypeScript, TSX, JavaScript, YAML, JSON, CSS et Markdown. L’extension HTML ajoute la coloration des fichiers .html, .htm et .shtml. L’extension TOML reconnaît aussi `Cargo.lock`, `Pipfile` et `uv.lock`. Les autres fichiers s’ouvrent en texte.

### Lire un SVG ou un tableau

Dans le menu du fichier, choisir **Aperçu SVG** ou **Aperçu du tableau** (⇧⌘V). Utiliser **Aperçu à côté** (⌘K puis V) pour garder le code visible. La séparation dépend de la place disponible. Sur les petites surfaces, l’œil et le bouton de code permettent de passer d’une vue à l’autre. ⇧⌘V depuis l’aperçu revient à la source.

- **SVG** — Le rendu suit les modifications du brouillon. **Suivre les SVG** passe au prochain dessin ouvert. Utiliser des SVG autonomes sans script, image incorporée ni ressource externe.
- **CSV, TSV, SSV, PSV, JSONL et NDJSON** — Toucher une cellule ou déplacer la sélection avec les flèches. Maintenir ⇧ avec les flèches pour étendre la sélection. Le bouton Copier ou ⌘C reprend les valeurs visibles dans l’ordre du tableau, séparées par des tabulations. Échap efface la sélection. Pour les fichiers séparés par des points-virgules, utiliser l’extension `.ssv`.

### Examiner une image

Dans **Fichiers** ou l’ouverture rapide (⌘P), choisir une image du projet local, de **Ce Mac** ou d’un serveur SFTP. Le lecteur affiche le nom, le format détecté, les dimensions et la taille. Il s’ouvre en lecture seule et garde les brouillons de code en mémoire.

| Action | Geste | Clavier |
| --- | --- | --- |
| Voir l’image entière | **Ajuster** | ⇧⌘0 |
| Agrandir ou réduire | Pincer ou toucher **+** et **−** | ⌘= et ⌘− |
| Revenir à 100 % et recentrer | Toucher le pourcentage | ⌘0 ou ⌘1 |
| Se déplacer | Faire glisser l’image | Défilement au pavé tactile |
| Fermer | Toucher **×** | Échap ou ⌘W |

Le Duo place les commandes dans la bande latérale ou supérieure disponible. En l’absence de bande, elles rejoignent le titre si la largeur suffit et passent sous l’image sur une petite surface. **Ajuster** conserve les proportions et la taille d’origine des petites images.

Le lecteur reconnaît PNG, JPEG, GIF, WebP, BMP, TIFF, ICO et PNM. Il accepte au maximum 16 Mio par fichier, 4 096 pixels par côté, 48 Mio de pixels décodés et 240 trames. Pour relire une image modifiée ailleurs, fermer puis rouvrir le lecteur.

### Lire et modifier du Markdown

Ouvrir un fichier `.md`, `.mdx`, `.mdwn`, `.mdc` ou `.markdown`. Dans le menu **Markdown** en haut de l’éditeur, choisir le mode de lecture.

- **Aperçu Markdown** (⇧⌘V) affiche le rendu seul. Répéter le raccourci dans l’aperçu ou toucher **×** pour revenir au code.
- **Aperçu à côté** (⌘K puis V) conserve le code et son rendu à jour sans enregistrer. Le Duo les juxtapose ou les superpose verticalement selon la place disponible. Si un seul panneau tient à l’écran, utiliser le bouton en forme d’œil pour retrouver le rendu.
- **Suivre les Markdown** actualise le rendu quand on change d’onglet Markdown.

Toucher un titre pour placer le curseur dans la source. Une case à cocher modifie le brouillon. ⌘Z annule la modification et **Enregistrer** l’écrit dans le projet local ou distant. Les flèches, les touches de page, ⌥↑/↓ et ⌘↑/↓ déplacent le rendu lorsqu’il a le focus.

Les ancres et les liens relatifs vers un autre document Markdown du projet sont pris en charge. L’aperçu bloque les URL externes et les sorties du projet. Il ne récupère pas les images sur disque ou sur le réseau. Les fichiers MDX sont lus en Markdown sans exécution des composants.

### Ouvrir un fichier et retrouver une position

Dans **Fichiers**, toucher **Ouvrir** ou utiliser **⌘P** depuis l’éditeur. Saisir quelques lettres du nom et du dossier. Par exemple, `components/reqb` retrouve `app/components/RequestBuilder.ts`. Un appui sur le résultat ou Entrée ouvre le fichier. ↑ et ↓ déplacent la sélection. Échap ferme la liste. Une recherche vide donne la priorité aux derniers fichiers consultés du projet. Les options permettent aussi d’inclure les chemins ignorés.

Dans **…** (⇧⌘A), choisir **Ouvrir et continuer** (⌘Entrée) pour consulter le résultat courant en gardant la recherche ouverte. ⌘P et ⇧⌘P parcourent les résultats dans les deux sens. Relâcher ⌘ après avoir parcouru la liste valide la ligne. ⇧⌘I inclut ou masque les chemins ignorés.

Pour ouvrir plusieurs fichiers texte, activer **Sélection multiple** (⇧⌘S). Toucher les lignes ou utiliser Tab pour cocher et avancer. On peut changer de recherche entre deux choix. Vérifier le compteur en bas puis toucher **Ouvrir**. L’application lit les sélections par lots de 12 fichiers au maximum. Si un fichier disparaît pendant la sélection, les autres s’ouvrent et le chemin en erreur reste coché pour réessayer.

Pour garder le fichier de départ à l’écran, choisir une direction dans **…**. Les raccourcis sont ⌘H à gauche, ⌘L à droite, ⌘K au-dessus et ⌘J en dessous. Les fichiers d’un lot partagent le même volet. Sur un écran étroit, les deux volets peuvent s’afficher l’un au-dessus de l’autre.

| Action | Raccourci | Exemple |
| --- | --- | --- |
| Ouvrir à une position | ⌘P | `lib.rs:42:8` place le curseur à la ligne 42, colonne 8. |
| Sélectionner des lignes | ⌘P | `lib.rs:20-24` sélectionne les lignes 20 à 24 incluses. |
| Aller à la ligne dans l’onglet | ⌃G | `42`, `42:8`, `+5` ou `-3`. |
| Revenir à la position précédente | ⌃− | Retrouver la sélection quittée avant un saut ou un changement d’onglet. |
| Avancer dans l’historique | ⌃⇧− | Revenir à la position quittée en reculant. |

Les commandes de position sont également disponibles dans le menu du langage et la palette. L’historique reste en mémoire pendant la session du projet. La liste propose les 100 meilleurs résultats. Si le parcours est incomplet, elle l’indique. Les résultats utilisent les noms de fichiers du projet. L’app vérifie à l’ouverture qu’un fichier est lisible et respecte les limites de l’éditeur.

### Aller à un symbole

**Parcourir les modifications et les diagnostics.** Dans **Fichiers**, toucher les deux chevrons à côté de la loupe. Les flèches **Modifiés** sélectionnent le fichier Git précédent ou suivant, même dans un dossier fermé. Sur **Ce Mac**, les flèches **Diagnostics** parcourent les erreurs et avertissements du projet en tenant compte des brouillons. La sélection laisse l’onglet actif intact. La croix ou Échap referme le menu. En mode Vim dans Fichiers, utiliser `[ c` et `] c` pour Git, `[ d` et `] d` pour les diagnostics. En SFTP simple, ces commandes sont masquées.

**Télécharger depuis SSH.** Dans **Fichiers**, ouvrir le menu ⋯ d’un fichier ou dossier distant puis **Télécharger sur l’iPhone…**. Choisir un projet local et éventuellement un sous-dossier, puis **Télécharger ici**. Pour créer un projet, saisir son nom au premier écran et choisir **Créer et télécharger**. La copie utilise la version enregistrée sur le serveur et conserve le nom de l’élément. Elle est accessible dans **Projets** et dans **Fichiers** d’iOS, sous **Sur mon iPhone → Zed**. Le projet SSH reste ouvert. Une collision de nom interrompt le transfert. Limites de 16 Mio et 512 éléments par copie.

**Signets.** Dans un fichier enregistré, ouvrir le menu du langage puis **Signets…**. Marquer une ou plusieurs lignes, ajouter un nom ou passer au repère suivant. **Signets du projet** retrouve aussi les fichiers fermés par nom, chemin ou texte d’une ligne sans nom. Toucher **Aperçu** pour vérifier le contexte puis une ligne du résultat pour modifier le fichier. Les repères et leurs noms restent dans les réglages de cet iPhone, séparés par projet local, jumelage ou racine SSH. **Effacer les signets du projet** demande confirmation.

**Panneau du plan.** Ouvrir un fichier puis toucher l’icône d’arborescence à côté de **Chercher** dans **Fichiers**, ou utiliser ⇧⌘B. Le panneau affiche les déclarations, leurs niveaux d’imbrication et les numéros de ligne. ⇧⌘O conserve la recherche ponctuelle. Le panneau travaille sur le texte de l’onglet, y compris les changements non enregistrés des fichiers SSH.

- Sur l’écran intérieur, la liste reste à côté du code. Un appui sur une déclaration la centre dans l’éditeur. Un double appui, Espace ou Entrée rend la main à l’éditeur. Sur l’écran extérieur, un appui revient directement au code.
- Les chevrons replient les enfants sans déplacer le curseur. Le bouton à côté de l’épingle replie ou déplie l’ensemble. Le filtre recherche aussi dans le nom des parents et affiche les résultats même sous une déclaration repliée.
- L’épingle garde le plan de ce fichier quand on change d’onglet. Détacher le fichier rétablit le suivi de l’onglet actif.
- Les flèches parcourent le plan. Les touches de page déplacent la sélection d’une demi-page. En mode Vim, utiliser `j` et `k` pour parcourir, `h` et `l` pour replier et déplier, − pour remonter, ⌃D et ⌃U pour avancer et reculer. Les suites `zt`, `zz` et `zb` placent la ligne sélectionnée en haut, au centre et en bas.

En mode Vim, Espace peut commencer une séquence de touches. Entrée permet de rejoindre la déclaration immédiatement.

**Recherche ponctuelle.** Ouvrir le menu du langage ou rechercher la commande dans la palette.

- **Plan du fichier** (⇧⌘O) liste les déclarations de l’onglet, y compris les modifications en cours. Les méthodes apparaissent sous leur type. Saisir `Cache chrg` pour retrouver `charger` dans `impl Cache`.
- **Symboles du projet** (⌘T) parcourt les fichiers des langages pris en charge dans le projet local ou SSH. Le chemin distingue les déclarations de même nom. Sur SSH, l’iPhone lit par SFTP les fichiers concernés pour les analyser localement. Un grand dépôt peut donner des résultats partiels.

Toucher une ligne ou appuyer sur Entrée pour rejoindre la déclaration. ↑ et ↓ déplacent la sélection, Échap ferme le panneau et ⌃− permet de revenir. Si le texte a changé après la recherche, relancer celle-ci. Le plan s’appuie sur les règles syntaxiques de Zed. Pour suivre une référence dans un projet jumelé, utiliser les commandes ci-dessous.

### Navigation par serveur de langage sur Ce Mac

Le profil **SSH → Ce Mac** utilise les serveurs installés par Zed Desktop. Pour Python, le serveur est BasedPyright. Pour JavaScript, JSX, TypeScript et TSX, il s’agit de vtsls. Le processus qui lance `./mac-ssh.sh` doit avoir accès à Node dans son `PATH`. Les essais ont utilisé Node 26.14.0, BasedPyright 1.40.2 et vtsls 0.3.0. Les tests Rust utilisent le binaire `rust-analyzer` 0.3.3146 installé par Zed dans son dossier `languages/rust-analyzer` et le bac à sable de macOS. Les trois serveurs sont nécessaires pour rejouer la suite `./qa.sh`.

Placer le curseur sur un nom puis ouvrir le menu du langage ou la palette.

| Commande | Raccourci | Résultat |
| --- | --- | --- |
| Compléter le code | ⌃Espace | Afficher les suggestions du serveur dans l’éditeur. |
| Formater le fichier | ⇧⌘I | Reformater le brouillon actif dans un langage compatible. |
| Indices de type et de paramètre | ⌃: | Afficher ou masquer les indications du serveur dans l’éditeur actif. |
| Corrections rapides | ⌘. | Afficher les modifications proposées au curseur par le serveur de langage de Ce Mac. |
| Signature de la fonction | ⌘I | Afficher la liste des paramètres, la documentation disponible et les surcharges. |
| Aller à la définition | F12 | Ouvrir la cible unique ou proposer les résultats. |
| Trouver les références | ⌥⇧F12 | Filtrer les chemins et les lignes, puis sélectionner l’occurrence. La liste inclut la déclaration. |
| Appels entrants | ⌘K puis ⌘H | Afficher les fonctions qui appellent la fonction au curseur. |
| Appels sortants | Menu du langage ou palette | Afficher les fonctions que celle-ci appelle. |
| Définition du type | ⌘F12 | Rejoindre le type de la valeur. |
| Implémentations | ⇧F12 | Rechercher une implémentation avec vtsls ou rust-analyzer. |
| Documentation | ⌘K puis ⌘I dans GPUI | Lire le type et les informations que renvoie le serveur. |
| Renommer le symbole | F2 | Préparer le nouveau nom, examiner les changements puis les appliquer aux brouillons. |
| Diagnostics du projet | ⌘⇧M puis Ctrl R | Lire les erreurs et avertissements de plusieurs fichiers, actualiser ou interrompre la mise à jour. |
| Diagnostics du fichier | F8 puis F8 ou ⇧F8 | Demander une analyse du brouillon, puis naviguer entre les problèmes. |

**Hiérarchie des appels.** Dans la liste, filtrer par fonction ou chemin. Chaque ligne regroupe les appels d’une même fonction. Un appui sur la ligne ou Entrée rejoint le premier site. L’icône des deux volets ou ⌘Entrée ouvre le site à côté du fichier de départ. Pour un appel sortant, la ligne indique le site dans le fichier appelant et la flèche pointe vers le fichier de déclaration.

- Utiliser ⇄ ou ⌘K puis ⌘H pour inverser le sens au niveau courant.
- Le chevron droit de la ligne ou ⌘K puis → explore la fonction sélectionnée. Le chevron de retour ou ⌘K puis ← retrouve la liste précédente et son filtre.
- Après une mise à jour du compagnon, redémarrer le service Ce Mac. Les projets locaux et les profils SFTP simples n’ont pas accès à ces commandes.

Le Duo transmet par SSH le texte des onglets ouverts du même langage ou groupe de langages. Le Mac superpose ces brouillons aux sources d’une copie temporaire. Il ne modifie aucun fichier du projet. Les résultats situés hors du projet sont écartés. La liste indique alors que la réponse est partielle et demande de choisir une ligne. Pour revenir au point de départ, utiliser ⌃−.

La copie contient les sources admissibles du projet, indépendamment de `.gitignore`. Elle exclut les liens, fichiers et dossiers cachés, environnements `venv`, `node_modules`, `target`, `__pycache__`, réglages et plugins du projet. L’analyse peut différer du bureau pour les imports externes, les alias ou les projets configurés. La session démarre à la demande et s’arrête après la réponse. Les projets locaux sur l’iPhone et les serveurs SFTP ordinaires conservent le plan syntaxique et la recherche de symboles.

**Rust.** Ouvrir un fichier `.rs` du projet jumelé. La navigation et la hiérarchie des appels utilisent rust-analyzer. L’aperçu indique que l’analyse couvre les modules locaux. Avant d’enregistrer un renommage public, vérifier aussi les autres crates. Le Mac lit les champs de base des petits manifestes `Cargo.toml` pour retrouver les bibliothèques et les exécutables. Il génère son propre graphe de modules sans exécuter Cargo. Les dépendances externes, la bibliothèque standard, les scripts de compilation, les macros procédurales et les options de compilation ne sont pas chargés.

### Prédictions dans l’éditeur

Dans un document modifiable, toucher le nom du langage en haut à droite puis **Prédictions…**. Les deux sources se déclenchent séparément.

- **Prédire depuis ce fichier** cherche les lignes qui commencent comme celle du curseur. Avec `if ready:` puis une instruction indentée dans le fichier, saisir `if r` sur une nouvelle ligne et demander la suite. **Prédictions auto. dans ce fichier** lance ce calcul au fil de la frappe. Cette option est désactivée à l’ouverture. Elle vaut pour cet onglet et s’arrête si le fichier change de chemin. Ce calcul ne fait aucun appel réseau.
- **Prédire avec Qwen local** est disponible dans le simulateur. Démarrer `./agent-local.sh` sur le Mac. Chaque demande envoie au service local jusqu’à 4 096 octets avant le curseur et 2 048 après, y compris pour un brouillon SSH. Aucun envoi automatique à Qwen. Le profil de discussion de l’agent n’est pas utilisé. Vérifier le contexte avant d’envoyer du code confidentiel.

Le gris indique une proposition. Toucher **Mot**, **Ligne** ou **Tout** pour l’insérer dans le brouillon. Une croix permet de rejeter le reste. Les chevrons changent de proposition. Les touches de décision occupent la rangée de raccourcis uniquement pendant la prédiction. Enregistrer reste une action séparée.

| Raccourci | Effet |
| --- | --- |
| ⌥Tab | Demander une suite du fichier, puis parcourir les propositions. |
| ⇧⌥Tab | Revenir à la proposition précédente. |
| ⌃⌘→ ou ⌃⌘↓ | Accepter le mot ou la ligne. |
| Tab ou Échap | Accepter la suite en mode immédiat ou la rejeter. |
| ⌃⌘E | Activer ou couper les prédictions automatiques du fichier. |

Les documents en lecture seule et certains chemins sensibles, dont `.env*`, `.ssh`, les clés, les certificats et les réglages Zed, sont exclus. Le filtre repose sur le nom et le chemin. Il ne repère pas un secret dans le code. Les prédictions sont des insertions à un curseur. Les modifications prédictives d’autres lignes et les sauts entre fichiers restent à intégrer.

### Compléter un nom

- Avec **Ce Mac**, écrire par exemple `panier.mo` en TypeScript. Après une courte pause, le Duo demande les membres au serveur. Cette requête envoie aussi les brouillons ouverts du même groupe au Mac jumelé. Le déclenchement automatique couvre les accès par `.` et `::`. Pour demander des suggestions ailleurs, choisir **Compléter le code** dans le menu du langage ou dans la palette.
- Toucher une ligne ou utiliser ↑, ↓ puis Entrée. Échap ferme les suggestions. ⌘Z annule l’insertion. Le résultat reste dans le brouillon jusqu’à l’enregistrement.
- **Mots du fichier** (⌃⇧Espace) utilise le texte du document sans requête réseau. Cette commande fonctionne aussi avec les projets locaux et les autres profils SSH. En HTML, ⌃Espace utilise l’extension lorsqu’elle est active.
- Chaque demande au Mac démarre le serveur pour une analyse isolée. L’attente dépend du langage et de la taille du projet. Les imports automatiques et les modifications de plusieurs plages depuis une suggestion restent à intégrer. Le menu tactile reste accessible si iOS intercepte un raccourci.

### Extraits de code

Depuis un fichier, ouvrir **Extraits de code…** dans le menu du langage ou la palette. Choisir le fichier du langage actif ou **snippets.json** pour rendre les extraits disponibles dans tous les langages. La bibliothèque personnelle reste dans le conteneur de l’iPhone, y compris pendant une session SSH. Le bouton **Enregistrer** valide le JSON avec commentaires avant de remplacer la version précédente.

Exemple à coller dans `typescript.json`

```json
{
  "Niveau": {
    "prefix": "niveau",
    "body": "log.${1|info,warn,error|}($0)",
    "description": "Choisir un niveau de journalisation"
  }
}
```

Taper `niv` dans le code et sélectionner la proposition. On peut aussi chercher un nom, un préfixe ou une description dans la bibliothèque, puis toucher la ligne pour remplacer les sélections courantes. Utiliser ⇥ ou Tab pour avancer, ⇤ ou ⇧Tab pour revenir. Un même numéro de champ lie plusieurs emplacements. `$0` indique la position finale.

Pour les extraits partagés dans un dépôt, ouvrir `.zed/snippets/typescript.json` ou `.zed/snippets/snippets.json`, puis **Extraits de code… → Activer**. L’app utilise le texte ouvert, y compris un brouillon. Une modification ultérieure nécessite une désactivation suivie d’une réactivation. Changer de projet ou relancer l’app met fin à cette activation.

### Éditer avec Vim ou Helix

Dans un fichier texte, toucher le nom du langage en haut à droite puis **Modes Vim et Helix…**. Choisir **Activer Vim** ou **Activer Helix**. Le choix vaut pour les onglets ouverts et les suivants, en local comme en SSH. Il est conservé après relance. Pour revenir à la saisie standard, désactiver le mode coché dans ce même menu. La palette accepte aussi les mots **Vim** et **Helix**.

Le bouton à droite des onglets indique le moteur et le mode. Toucher **NORMAL** pour saisir du texte. Toucher **INSERT** ou appuyer sur Échap pour revenir aux commandes.

| Geste | Résultat |
| --- | --- |
| Vim · `d` puis `w` | Supprimer jusqu’au début du mot suivant. Avec `2dw`, supprimer deux mots. |
| Vim · `v` puis `w` | Étendre la sélection visuelle. |
| Vim · `gt`, `gT`, `2gt` | Aller à l’onglet suivant, au précédent ou au deuxième. |
| Vim · `/` ou `?` | Chercher vers la fin ou vers le début. Taper le motif puis toucher la coche ou appuyer sur Retour. Échap ou Annuler rétablit le défilement d’origine. |
| Vim · `*` et `#` | Chercher le mot entier sous le curseur vers l’avant ou l’arrière. |
| Vim · `n`, `N`, `2n` | Continuer dans le sens choisi, l’inverser pour un saut ou avancer de deux résultats. |
| Vim · `v/` ou `d/` | Étendre la sélection ou supprimer jusqu’au résultat confirmé. Pour annuler la suppression, taper `u`. |
| Helix · `/` puis `n` ou `N` | Sélectionner la prochaine occurrence ou la précédente. |
| Helix · `x` puis `d` | Sélectionner la ligne puis la supprimer. |
| Vim ou Helix · `u` | Annuler. |

Taper les commandes touche par touche. Une chaîne collée de plusieurs caractères en mode normal ne déclenche pas une suite d’actions. Les champs de formulaire gardent la saisie standard. Les raccourcis complexes de clavier externe restent à vérifier ou à intégrer.

Le compteur de recherche affiche le rang du résultat et le total. Par exemple, `m.t` peut correspondre à « mot » dans « motard ». Le motif reste propre à l’onglet. Valider le champ vide réutilise le motif précédent. Le champ accepte une seule ligne de 1 024 octets au maximum. Une expression incorrecte ou sans résultat laisse le champ ouvert. Si le texte ou la sélection change pendant une recherche, l’éditeur abandonne la commande en attente.

### Commandes Vim sur le Duo

En mode normal, taper `:`. Le signe est déjà présent devant le champ. Valider par Retour ou avec la coche. Les flèches rappellent les commandes de cet onglet. Échap ou **Annuler** ferme la ligne.

| Intention | Touches | Résultat |
| --- | --- | --- |
| Corriger plusieurs occurrences | `:%s/ancien/nouveau/gc` | Le Duo indique le rang et surligne le résultat en cours. **Oui**, **Non** et **Tout** correspondent à `y`, `n` et `a`. |
| Compter avant de remplacer | `:%s/ancien/nouveau/gn` | Le texte reste intact. |
| Limiter la zone | `2:` ou `Vj:` | La plage est déjà inscrite. Ajouter par exemple `s/abc/xyz/` pour remplacer la première occurrence de chaque ligne avec les réglages par défaut. |
| Marquer une ligne | `ma`, puis `'a` | Retrouver la ligne dans le même éditeur. `:delmarks a` supprime la marque. |
| Naviguer | `:2`, `:bp`, `:bn` | Aller à la deuxième ligne, à l’onglet précédent ou au suivant. |
| Trier | `:1,2sort i` | Trier les deux premières lignes sans tenir compte de la casse. |
| Ouvrir un panneau | `:Ex`, `:Git`, `:AI` | Afficher les fichiers, Git ou l’agent. |
| Terminer | `:w`, `:q`, `:wq` | Enregistrer, demander la fermeture ou enregistrer puis fermer en cas de succès. |

Les remplacements acceptés sont appliqués ensemble à la fin de la revue. Échap abandonne toute la revue, même après **Oui**. Une seule pression sur `u` annule le résultat validé. La revue est abandonnée si le document change entre-temps. Les marques restent locales à l’éditeur. L’exécution de commandes shell et la fermeture forcée sont indisponibles.

### Formater du code sur Ce Mac

Relancer `setup.sh` pour installer Ruff, puis redémarrer le service Ce Mac. Ouvrir un fichier depuis le Mac jumelé. Dans le menu du langage, choisir **Formater le fichier** (⇧⌘I). JavaScript et TypeScript passent par vtsls, Python par Ruff et Rust par rustfmt. **Formater les sélections** est disponible pour les trois premiers langages, jusqu’à 64 plages. Un formateur peut étendre la sélection à une instruction. ⌘Z annule le formatage d’un fichier en une fois.

Le formatage manuel modifie le brouillon. Pour l’appliquer aussi avec ⌘S et **Tout enregistrer**, activer **Formater à l’enregistrement** dans chaque onglet concerné. Ce choix dure jusqu’à la fermeture de l’onglet. **Enregistrer sans formater** permet de le contourner. Si le formatage échoue ou si le texte a changé depuis la demande, le brouillon reste disponible et l’enregistrement s’arrête. Le service utilise les options d’indentation de l’éditeur et des outils isolés. Les configurations de formateur du dépôt et les commandes externes personnalisées ne sont pas chargées.

### Lire et accepter les indices dans le code

Dans un projet **Ce Mac**, ouvrir un fichier Python, Rust, JavaScript ou TypeScript, puis choisir **Indices de type et de paramètre** dans le menu du langage. Le raccourci ⌃: active ou masque les indices pour cet onglet. Le serveur peut par exemple afficher les noms des paramètres à côté de `total(2, 4)`.

Quand il propose des modifications, placer le curseur sur l’indice ou sélectionner un passage qui en contient, puis choisir **Accepter les indices sélectionnés**. Plusieurs curseurs fonctionnent aussi. Les modifications restent dans le brouillon et ⌘Z les annule ensemble. Un indice purement informatif reste visuel.

Sur le Duo QA, `./inlay-test.sh typescript.png python.png` teste l’affichage, la désactivation et l’acceptation dans des projets temporaires.

### Corriger le code sous le curseur

Dans **Ce Mac**, placer le curseur sur `amunt` dans un fichier TypeScript qui déclare `amount`. Choisir **Corrections rapides** dans le menu du langage ou appuyer sur ⌘. pour afficher les propositions du serveur. Toucher la correction ou utiliser ↑, ↓ puis Entrée. Échap ferme la liste. Relancer la demande après tout changement de contexte.

Le résultat reste dans le brouillon actif. ⌘Z annule la correction en une seule fois. Utiliser **Enregistrer** pour écrire sur le Mac. Les propositions qui exigent des modifications dans d’autres fichiers, une opération sur le disque ou l’exécution d’une commande ne sont pas prises en charge. La liste dépend des serveurs installés. En local et en SFTP simple, aucune requête de correction ne part vers le Mac.

Sur le simulateur QA, `./code-action-test.sh liste.png resultat.png` teste le clavier, le toucher et l’annulation sur des fichiers temporaires.

### Vérifier les arguments pendant la saisie

Dans un projet **Ce Mac**, placer le curseur dans un appel, par exemple entre la virgule et le 4 de `total(2, 4)`. Choisir **Signature de la fonction** dans le menu du langage ou la palette, ou appuyer sur ⌘I. Le paramètre courant apparaît en gras. Quand le serveur propose plusieurs signatures, utiliser les chevrons ou ↑ et ↓ pour les parcourir. Échap ou la croix ferme la bulle. Entrée continue d’insérer du texte.

**Activer les signatures auto.** applique le réglage à l’éditeur ouvert. L’analyse suit les changements d’argument. Pour l’arrêter, choisir **Masquer les signatures auto.**. Le service utilise les brouillons de la même famille de langage transmis au Mac jumelé. Les réponses périmées sont écartées. Les projets locaux et les serveurs SFTP simples n’utilisent pas ce service.

Sur le Duo QA plié en portrait, `./signature-test.sh typescript.png python.png` vérifie les quatre langages, le clavier et le toucher, puis conserve les deux captures. Les tests emploient des projets temporaires.

### Vérifier le projet sur Ce Mac

Sur un Mac jumelé avec le compagnon à jour, choisir **Diagnostics du projet** dans la palette ou le menu du langage, ou appuyer sur **⌘⇧M** dans l’éditeur. Les fichiers fermés sont lus sur le Mac. Les onglets ouverts fournissent leur contenu actuel, y compris les changements non enregistrés. La liste montre les erreurs avant les avertissements.

- Toucher **Avertissements** pour les masquer ou les réafficher. Le choix reste actif dans les listes de diagnostics de cet espace de travail.
- Saisir un chemin, un code ou plusieurs mots dans le filtre, par exemple `price 2322`. Toucher le résultat ou appuyer sur Entrée pour ouvrir et sélectionner la plage concernée.
- Toucher **Actualiser** ou utiliser **Ctrl R** dans la vue. Pendant l’analyse, la même commande arrête la mise à jour du panneau. Le Mac peut terminer le calcul en cours. Son résultat sera ignoré.
- Si la liste indique des résultats partiels, vérifier le serveur signalé puis relancer le contrôle. Seuls les fichiers analysés comptent dans le bilan. Les résultats sont plafonnés à 300.

L’analyse utilise les outils installés par Zed sur le Mac. Basedpyright examine Python avec l’environnement sélectionné. Vtsls traite TypeScript et JavaScript. Rust-analyzer examine les modules locaux sans lancer Cargo. Le panneau ne sauvegarde aucun fichier. Les projets locaux sur l’iPhone et les profils SFTP simples n’ont pas accès à cette commande.

### Vérifier le fichier actif sur Ce Mac

1. Dans le menu du langage ou dans la palette, choisir **Diagnostics du fichier**. Cette commande relance toujours le contrôle. F8 ouvre aussi la liste quand aucune annotation n’est disponible.
2. Les erreurs sont affichées en premier. Chaque entrée précise la ligne, le niveau, la source, le code et le message du serveur. Filtrer avec un code comme `2322`, du texte ou plusieurs mots. Toucher une entrée pour sélectionner sa plage dans le fichier. Les flèches et Entrée permettent aussi de choisir.
3. Depuis l’éditeur, F8 et ⇧F8 parcourent les diagnostics. Chercher **diagnostics en ligne** dans la palette pour changer l’affichage dans le code.
4. Après une modification, relancer le contrôle. Une modification dans un onglet peut affecter les autres fichiers gérés par le même serveur, donc le Duo efface leurs annotations.

Les contrôles portent sur le fichier courant et les sources accessibles au profil jumelé. Les messages sont ceux du serveur, souvent en anglais. La vérification ne lance ni build, ni tests, ni commande de projet. Le contrôle HTML reste accessible par **Vérifier** avec l’extension installée.

### Renommer un symbole sur Ce Mac

1. Placer le curseur sur la déclaration ou un usage. Toucher **Renommer le symbole** dans le menu du langage ou appuyer sur **F2**.
2. Remplacer le nom sélectionné et toucher **Aperçu**. Selon le langage et le point de départ, le serveur peut renommer un alias local ou modifier plusieurs fichiers. Vérifier les lignes rouges et vertes sous chaque chemin.
3. Toucher **Renommer** pour modifier les onglets. **Annuler** ferme le panneau sans changer le projet. Si un fichier a changé depuis l’aperçu, relancer celui-ci. Le Duo refuse les réponses partielles, les opérations sur les noms de fichiers et les changements qui se chevauchent.
4. Utiliser **⌘Z** ou **⇧⌘Z** pour annuler ou rétablir les modifications ensemble tant que tous les onglets concernés sont ouverts et que le renommage reste la dernière transaction de chacun. Si les historiques divergent, les commandes agissent sur l’onglet actif. L’historique groupé est limité aux 32 derniers renommages multifichiers de la session.
5. Pour écrire les brouillons, utiliser **Tout enregistrer** ou **⌥⌘S**. Cette commande inclut aussi les autres onglets modifiés du projet.

L’aperçu accepte jusqu’à 300 modifications dans 12 fichiers. La qualité du renommage dépend des sources disponibles dans la copie temporaire. Vérifier les imports et les usages dynamiques avant d’enregistrer.

### Rechercher et remplacer dans le projet

Dans **Fichiers**, toucher **Chercher**. Depuis l’éditeur, utiliser **⇧⌘F** ou chercher **Chercher dans le projet** dans la palette. La recherche parcourt le projet ouvert, local ou distant. Pour les fichiers présents dans les onglets, le contenu de l’éditeur a priorité sur le disque. Toucher un résultat ouvre son onglet et sélectionne l’occurrence. Relancer la recherche si le texte a changé.

- Les boutons sous la requête activent la sensibilité à la casse, les mots entiers, les expressions régulières Rust et les filtres de chemins. Par exemple, `*.rs, !tests/, !src/generated/**` inclut les sources Rust en écartant deux dossiers.
- Les règles des fichiers `.gitignore` et `.ignore` rencontrés sur disque sont prises en compte par défaut. **Inclure les fichiers ignorés** les désactive. Les liens symboliques, `.git` et les chemins non pris en charge par le stockage restent exclus.
- Toucher **Remplacer…** et saisir le texte souhaité. Depuis l’éditeur, **⇧⌘H** permet aussi de saisir le motif puis son remplacement. Laisser le champ vide pour supprimer. En mode regex, `$1` et `${nom}` reprennent des groupes capturés et `$$` insère un dollar. **Aperçu** relance la recherche. Les changements proposés sont cochés par défaut. Toucher une occurrence pour l’exclure ou **Tout retirer** pour repartir de zéro.
- **Appliquer** vérifie les fichiers sélectionnés et place les modifications dans leurs onglets, sans écriture sur disque. Un fichier protégé ou un contenu différent de l’aperçu bloque l’opération. Annuler et enregistrer par onglet. La vérification d’un onglet déjà ouvert porte sur son brouillon. Une modification externe sur disque est contrôlée à l’enregistrement.

La recherche signale les résultats partiels. Limites actuelles de 500 résultats, 10 000 entrées parcourues, 64 Mio de texte et environ 15 secondes de parcours. Les limites du stockage et le délai SSH s’appliquent aussi. Restreindre les chemins et sélectionner au plus 12 fichiers par remplacement.

### Exécuter des cellules Python avec Jupyter

Sur le Mac, `./setup.sh` installe aussi `ipykernel` et `jupyter-client`. Pour mettre à jour une installation existante, lancer `uv pip install --python .venv/bin/python ipykernel==7.4.0 jupyter-client==8.10.0` dans le dossier du port.

1. Partager un projet de confiance avec `./mac-ssh.sh --repl`. Les options `--tasks` et `--debug` restent indépendantes.
2. Sur le Duo, ouvrir **Ce Mac**, puis un fichier `.py`. Dans le menu Python, choisir **Jupyter…**. Le noyau utilise le Python du service Mac et le dossier partagé comme répertoire de travail. Le sélecteur d’environnement destiné aux tâches et à l’analyse ne change pas encore ce noyau.
3. Sélectionner des lignes ou placer le curseur dans une cellule délimitée par `# %%`. **Exécuter** (⌃⌥Entrée) conserve le curseur. **Exécuter et avancer** (⌃⇧Entrée) passe à la suite. Sans marqueur ni sélection, la commande prend la ligne courante ou la prochaine ligne non vide.
4. Lire le contenu exact des cellules dans le terminal du Mac. Saisir le code affiché pour autoriser cette demande ou appuyer sur Entrée pour refuser. Le code s’exécute avec les droits de votre compte Mac et peut modifier vos fichiers. Le canal est désactivé sans `--repl`.
5. Revenir à l’éditeur pour voir les résultats sous le code. En mode plié, faire défiler le fichier ou masquer le clavier tactile si une image dépasse la zone visible. Le panneau affiche les sorties complètes dans les limites du service et permet de copier le texte. La croix retire un résultat. **Tout effacer** conserve les variables. **Interrompre** demande l’arrêt du calcul en cours. **Redémarrer** détruit le noyau, le prochain calcul approuvé en crée un nouveau. **Arrêter** ferme la session.

Exemple à essayer dans un fichier Python du projet partagé.

```python
# %%
valeur = 40
# %%
valeur + 2
```

Placer le curseur sur la première cellule, exécuter et avancer, puis exécuter la seconde pour obtenir `42`. Les sorties restent en mémoire pendant la session du projet. Une fermeture du canal SSH met fin au noyau. Les fichiers `.ipynb`, les autres noyaux, la saisie interactive, les widgets et le rendu HTML ne sont pas pris en charge dans ce panneau.

### Notebooks Jupyter sur le Duo

- Créer un fichier nommé `essai.ipynb` dans le projet ou ouvrir un notebook v4. Une cellule vide est prête à recevoir du code. Un toucher sélectionne une cellule. Le crayon ou Entrée ouvre son éditeur. OK ou Échap réaffiche le notebook.
- Écrire `x = 40`, puis choisir **… → Ajouter du code** et saisir `x + 2`. Le même menu permet d’ajouter du Markdown, de déplacer les cellules, de rétablir une suppression et de consulter le JSON. Depuis le JSON, choisir **Ouvrir le notebook**.
- Pour calculer, utiliser un dossier partagé par `./mac-ssh.sh --repl` sur **Ce Mac**. Choisir **Tout exécuter** et vérifier le code demandé sur le Mac avant d’accepter. La dernière cellule affiche `42`. Enregistrer pour conserver les sorties. En local et sur un serveur SFTP simple, la création et l’édition restent disponibles.
- ⌘Entrée exécute la cellule, ⇧Entrée avance après l’envoi et ⇧⌘Entrée lance toutes les cellules de code. En mode commande, ⌃C interrompt le calcul et ⇧⌘R réinitialise le noyau. La fermeture de l’onglet termine sa session. Seuls les résultats enregistrés persistent.
- La commande `./notebook-test.sh` rejoue le parcours sur le simulateur QA avec des projets temporaires. [Exemple de calcul](revue/notebooks/nb-result.png) et [limitations](SPEC.md#notebooks-jupyter-sur-le-duo).

### Choisir un environnement Python sur Ce Mac

1. Ouvrir le dossier du projet avec **Ce Mac** puis un fichier Python. Dans le menu des actions de l’éditeur, toucher **Environnement Python…** ou utiliser ⌃⌥P.
2. Choisir un environnement détecté, par exemple `.venv`. Pour un autre dossier du projet, toucher **Ajouter** (⇧⌘A dans la liste) et saisir un chemin relatif comme `outils/texte` ou `outils/texte/bin/python`. Les flèches et Entrée permettent de sélectionner une ligne.
3. Toucher **Vérifier** pour relancer l’analyse avec les sources Python et les déclarations de types de cet environnement. Les dépendances natives, les liens et les fichiers de démarrage Python sont exclus de la copie d’analyse. Le formatage conserve sa version de Ruff.
4. Pour exécuter une tâche, démarrer le partage avec `./mac-ssh.sh --tasks`, puis ouvrir **Tâches**. Le Mac préfixe `PATH` avec le dossier `bin` du choix actif et définit `VIRTUAL_ENV`. Les modèles de tâches peuvent employer `$ZED_CUSTOM_PYTHON_ACTIVE_ZED_TOOLCHAIN`. Vérifier le programme et l’environnement sur le Mac avant chaque accord. Le choix s’applique à toutes les tâches du projet, y compris celles qui lancent un autre langage.

Zed mémorise le choix pour ce projet distant. **Par défaut** retire la sélection. **Oublier** ou la touche d’effacement retire une entrée ajoutée manuellement et conserve son dossier. Si le Mac signale un environnement remplacé, rouvrir le sélecteur et le choisir à nouveau. L’analyse seule ne nécessite pas `--tasks`. Les projets de l’iPhone et les profils SFTP simples n’exécutent aucun interpréteur via ce panneau.

### Déboguer un programme sur Ce Mac

1. Sur le Mac, préparer un projet de confiance dans `mac-project/`. Compiler le programme avec ses symboles, par exemple `xcrun clang -g -O0 demo.c -o demo` depuis ce dossier. Le programme s’exécute avec les droits du compte Mac. Le dossier du projet ne limite pas les fichiers que le programme peut lire ou modifier.
2. Ajouter un scénario à `mac-project/.zed/debug.json`. Le profil accepte les commentaires et les virgules finales.

```json
[
  {
    "label": "Calcul",
    "adapter": "LLDB",
    "request": "launch",
    "program": "$ZED_WORKTREE_ROOT/demo",
    "cwd": "$ZED_WORKTREE_ROOT",
    "args": []
  }
]
```

3. À la racine du port, lancer `./mac-ssh.sh --debug` dans un terminal interactif et ouvrir **SSH → Ce Mac** sur le Duo simulé. Le Mac doit disposer de `xcrun --find lldb-dap`. Pour autoriser également les tâches, utiliser `./mac-ssh.sh --tasks --debug`. Une seule tâche ou session peut s’exécuter à la fois.
4. Dans un fichier, placer le curseur sur une instruction exécutable. Ouvrir le menu du langage puis **Déboguer…**, ou utiliser F4. Dans **Points**, toucher **Ajouter**. F9 bascule aussi le point depuis l’éditeur. Toucher **Lancer** à côté du scénario. Vérifier la commande, le dossier et les variables d’environnement sur le Mac. Saisir le code affiché pour ce lancement ou appuyer sur Entrée pour refuser.
5. Après la suspension, toucher le nom du fichier pour ouvrir la source. **Locales** affiche les variables, **Pile** permet de choisir le cadre, **Fils** sélectionne le fil et **Console** affiche les sorties. Utiliser ⌘⇧D pour rouvrir le panneau. Le fermer laisse la session active.

| Commande | Touche |
| --- | --- |
| Reprendre | F5 |
| Pause | F6 |
| Exécuter la ligne | F10 |
| Entrer dans la fonction | F11 |
| Sortir de la fonction | ⇧F11 |
| Arrêter la session | ⇧F5 |

Les points restent associés aux numéros de ligne pendant l’ouverture du projet. Après une modification, réenregistrer, recompiler et vérifier leur emplacement. Le profil local et le SFTP ordinaire permettent de lire les scénarios. Le lancement sur le Mac requiert le jumelage du simulateur. Les scénarios avec compilation automatique, attachement, adaptateur externe, TCP ou options LLDB inconnues sont indisponibles. La console sert à consulter la sortie.

Pour reproduire les contrôles avec des fichiers temporaires, lancer `./debug-test.sh liste.png pause.png sortie.png pile.png`. Le test accepte uniquement sa propre commande. Les tests de refus et de coupure sont dans [test_paired_debug.py](test_paired_debug.py).

### Tâches du projet

Depuis un fichier, ouvrir le menu du langage puis **Tâches du projet…**, chercher `task::Spawn` dans Actions ou utiliser ⇧⌘R. Sans onglet, toucher **Tâches** dans la barre du Duo. La liste lit `.zed/tasks.json` dans le dossier du projet. Elle accepte les commentaires et les virgules finales. En local et en SFTP simple, on peut consulter la liste et les commandes.

Pour exécuter une tâche sur un projet de confiance avec **Ce Mac**, lancer `./mac-ssh.sh --tasks` dans un terminal interactif sur le Mac. La session ordinaire garde cette possibilité désactivée. Le raccourci SSH est désormais ⌃⇧⌘R.

1. Créer ou ouvrir `.zed/tasks.json`. Enregistrer les modifications du catalogue et actualiser la liste. Cet exemple vérifie un fichier Python avec le programme installé sur le Mac.

   ```json
   [
     {
       "label": "Vérifier $ZED_FILENAME",
       "command": "python3",
       "args": ["-m", "py_compile", "\"$ZED_FILE\""],
       "save": "current"
     }
   ]
   ```

2. Ouvrir le fichier Python. Toucher la tâche et vérifier la commande et son répertoire. **Enregistrer et lancer** applique la stratégie `current` ou `all` si nécessaire. Avec `none`, la tâche lit les fichiers déjà présents sur disque.
3. Vérifier sur le Mac le programme, les arguments et les variables. Entrée refuse la demande. Saisir le code affiché dans ce terminal autorise une seule exécution. Cette opération peut afficher la sélection et des valeurs sensibles dans l’historique visuel du terminal. **La commande possède les droits du compte Mac**, même si son dossier de départ se trouve dans le projet. Vérifier aussi les scripts appelés et les substitutions effectuées par le shell.
4. Suivre la sortie, toucher un lien de type `src/main.rs:12:8` ou choisir **Arrêter**. **Relancer** ou ⌥⌘R reprend le contexte de la dernière commande dans la session du projet. Une nouvelle confirmation est demandée. Pour utiliser le fichier actuel, actualiser la liste et sélectionner la tâche à nouveau.

Une seule tâche à la fois sur le Mac jumelé. Les commandes sont non interactives. La confirmation expire après 90 secondes et l’exécution après 10 minutes. La sortie standard et les erreurs sont réunies, avec une limite de 512 Kio. Les 160 dernières lignes sont visibles et le bouton de copie récupère toute la sortie reçue. Le service tente d’arrêter le groupe de processus lors d’une coupure. Vérifier le résultat sur le Mac si la connexion se perd. Les processus qui se détachent volontairement du groupe peuvent continuer.

Pour les essais, `./task-test.sh liste.png confirmation.png sortie.png execution.png` crée trois projets jetables. Le serveur du test autorise uniquement les scripts synthétiques attendus. La confirmation interactive passe par un pseudo-terminal privé sur deux projets temporaires dans `test_paired_tasks.py`.

### Git

Dans un projet local ou le projet jumelé **Ce Mac**, ouvrir **Git** dans la barre du Duo ou dans ☰. Pour un nouveau projet, **Initialiser Git** crée un dépôt avec la branche `main`. Pour un dépôt existant, le dossier ouvert doit être sa racine.

1. Enregistrer les fichiers. Le panneau travaille sur les fichiers sur disque.
2. Toucher un chemin pour lire son diff. Les lignes ajoutées apparaissent en vert, les suppressions en rouge. L’aperçu est limité à 400 lignes, 600 caractères par ligne et environ 60 Kio.
3. Utiliser **+** pour ajouter un fichier à l’index et **−** pour le retirer. Un fichier indexé puis modifié apparaît dans les deux sections. Dans son diff, utiliser **Index** ou **Modifications** pour passer d’une version à l’autre.
4. Pour choisir une partie d’un fichier, ouvrir son diff dans **Modifications**, puis toucher **Indexer** sur le bloc voulu. Pour désindexer un bloc, ouvrir le fichier dans **Index** et toucher **Retirer**. Le diff indique le nombre de lignes ajoutées et retirées. Les autres blocs restent dans leur section. La flèche **Git** ramène à la liste.
5. **Commit…** valide tout l’index, y compris les éléments déjà indexés avant l’ouverture du panneau. L’auteur vient de la configuration du dépôt ou, à défaut, de `Zed Duo <duo@localhost>`. Vérifier l’index et l’auteur avant de confirmer. Les commits locaux ne sont pas signés et les hooks Git ne sont pas exécutés.
6. Après le premier commit, ouvrir **Branches**. La coche indique la branche active. Toucher une branche locale pour l’activer, le crayon pour la renommer ou l’icône de copie pour copier son nom. Dans l’en-tête, le filtre recherche par mots et le bouton de création active une nouvelle branche au même commit. Les vues **Toutes**, **Locales** et **Distantes** affichent 32 références par page.
7. **Historique** ouvre le graphe des commits accessibles depuis la branche courante. **Ce fichier** limite la liste au chemin du document actif. On retrouve ces vues dans la palette sous **Historique du dépôt** et **Historique du fichier**. Pour le document actif, ouvrir aussi le menu du langage puis **Git du fichier…**.
8. Dans l’historique, la loupe filtre par mots du message, auteur ou SHA. On peut combiner les termes, par exemple `Duo seuil`. Toucher **Effacer** pour retrouver la liste.
9. Toucher un commit pour lire son message et parcourir les fichiers modifiés. Pour une fusion, choisir le parent à comparer. Toucher un chemin pour afficher le diff en lecture seule. La flèche remonte au commit puis à la liste. **SHA** copie l’identifiant complet.
10. Dans **Git du fichier…**, activer **Auteurs en marge** ou **Auteur en ligne**. La marge regroupe les lignes du même commit. Le détail de la ligne active passe sous le texte quand il manque de la place. Toucher la marge ou l’annotation pour ouvrir le commit. Pour garder tout l’écran disponible, utiliser ponctuellement **Détail de la ligne** ou **Commit de la ligne**.
11. Les lignes modifiées depuis le dernier commit restent sans auteur. Après un changement externe, utiliser **Actualiser les auteurs**. Un commit effectué dans l’application ferme les annotations des onglets. Les fichiers doivent exister dans HEAD, être en UTF-8 et contenir au plus 512 Kio, 12 000 lignes et 4 096 blocs d’attribution. Avec **Ce Mac**, le calcul compare les empreintes des lignes du commit au brouillon sur le Duo.

**Mettre des changements de côté.** Dans un projet local ou sur le Mac jumelé avec le compagnon à jour, enregistrer les fichiers puis ouvrir **Git → … → Stashs → +**. Choisir **Tout** pour inclure les fichiers non suivis, **Suivis** pour ne prendre que les chemins du dernier commit, ou **Index** pour isoler les changements déjà indexés. Le message est facultatif. En cas de chevauchement entre les blocs indexés et les autres, l’opération s’arrête pour préserver les deux versions.

Toucher une entrée pour comparer le résultat au dernier commit de départ (**Diff**), consulter les changements déjà préparés (**Index**), voir ceux qui restaient sur disque (**Hors index**) ou retrouver les fichiers non suivis (**Nouveaux**). Choisir **Appliquer** pour garder une copie dans la pile. Cocher **Rétablir l’index** pour retrouver la sélection de blocs. **Appliquer et retirer** refuse de retirer une version indexée distincte si cette option est désactivée. La corbeille demande confirmation et retire le stash sans l’appliquer.

Dans le sélecteur, ⌘1 et ⌘2 alternent entre branches et stashs. Ctrl Maj V ouvre la sélection. Dans le détail, Ctrl Espace propose l’application et Ctrl Maj Espace l’application avec retrait. Ctrl Maj Retour arrière propose la suppression. Échap annule la confirmation.

**Terminer une fusion en cours.** Dans **Git**, ouvrir le fichier signalé par **!**. Les flèches ou ⌘F8 et ⇧⌘F8 changent de conflit. Choisir **Actuel**, **Entrant**, **Les deux** (dans cet ordre) ou **Base** si l’ancêtre est présent. Chaque choix se défait avec ⌘Z. On peut aussi modifier le texte à la main. La croix masque les commandes de revue.

Enregistrer le texte sans marqueurs. Dans **Git**, toucher **Marquer résolu** pour indexer ce fichier. Recommencer pour chaque conflit. Vérifier tout l’index, y compris les fichiers déjà préparés, puis toucher **Fusionner…** ou utiliser ⌘Entrée dans le panneau compact. Saisir le message et confirmer le commit à deux parents. En cas de changement du dépôt, actualiser la liste avant de reprendre.

La revue lit les marqueurs Git classiques ou diff3. Elle s’applique aux fichiers texte UTF-8 de 2 Mio au maximum. Une ligne de séparation ressemblant à un marqueur peut bloquer la validation. Le SFTP simple permet la modification et l’enregistrement du texte. L’index et le commit nécessitent un projet local ou le service **Ce Mac** à jour. Pour vérifier ce parcours sur trois projets temporaires, lancer `./merge-test.sh panneau.png revue.png index.png`.

**Naviguer dans l’historique.** Dans Git → Historique, ↑ et ↓ déplacent la sélection, Ctrl D et Ctrl U avancent ou reculent d’une demi-page, et Retour affiche le commit. Tab ou Maj Tab font alterner le focus entre la recherche et la liste. Une recherche saisie reste disponible quand on change de focus. Valider pour filtrer les commits.

Dans un commit, toucher **Arbre** pour regrouper les fichiers par dossier et **Liste** pour retrouver les chemins complets. Le bouton **Graphe** retrouve ce commit parmi les branches et tags du dépôt, même après un filtre. Toucher le tag pour le copier. Si plusieurs tags pointent sur ce commit, sélectionner le nom voulu dans la liste. Pour vérifier ce parcours sur un dépôt temporaire de 30 commits, recompiler aussi le compagnon puis lancer `./git-graph-test.sh`.

**Parcourir une comparaison.** Dans Git, ouvrir la comparaison du projet puis toucher un fichier. À partir de 650 points utiles, la liste reste à gauche et le diff remplace temporairement l’éditeur. Sur un écran plus étroit, le bouton **Fichiers** ramène à la liste. Faire défiler le code pour sélectionner le fichier en haut de la vue. Les chevrons ou ↑ et ↓ passent aussi les limites de page. ⌘↑ et ⌘↓ vont au premier ou au dernier fichier. Toucher **Ouvrir** pour retrouver le fichier de travail, y compris son éventuel brouillon.

Pour vérifier la synchronisation, recompiler le compagnon Mac avec le port et lancer `./git-review-test.sh`. Le scénario couvre 35 fichiers sur deux pages. Avec une version précédente du compagnon, une comparaison peut se limiter à un seul fichier et le passage direct à la page voisine peut échouer.

**Retrouver un diff.** Basculer entre **Modifs** (⌘1) et **Historique** (⌘2) quand le panneau Git a le focus. Dans **Historique**, toucher **Ce fichier** pour limiter les commits au chemin ouvert, puis **Dépôt** pour rétablir la liste complète. Dans un diff partiellement indexé, toucher **Index** ou **Hors index** pour voir l’autre version du même fichier. Le bouton **Indexer** ajoute les modifications du fichier à l’index. **Retirer** les en enlève.

Dans **Git → …**, **Changements de la branche** compare la branche active à la base mémorisée dans ce projet ou à la branche par défaut. **Choisir la base…** ouvre la liste des références locales et distantes. Changer la base conserve la branche active. Si la référence choisie a bougé, la sélectionner de nouveau. La commande **Git · Modifications non validées** de la palette ramène à la liste de travail.

**Organiser le panneau Git.** Dans **Git → …**, choisir **Index** pour distinguer les deux côtés d’un fichier partiellement indexé, **Statut** pour séparer les fichiers suivis et nouveaux ou **Aucun** pour une liste unique. Le signe ± indique un fichier partiellement indexé et ✓ un fichier entièrement indexé. + indexe le reste du fichier et − retire le fichier de l’index. Toucher le chemin pour ouvrir le diff puis basculer entre les deux versions.

**Liste** permet de trier par chemin ou par nom. **Arbre** permet de replier les dossiers au toucher. Dans Git, utiliser ↑ et ↓ pour naviguer, ⌘↑ et ⌘↓ pour rejoindre les extrémités, ← et → pour replier ou déplier, et Retour pour ouvrir un diff. Zed conserve ces préférences d’affichage sur l’iPhone. Le curseur et les dossiers repliés sont propres au projet en cours.

**Préparer plusieurs fichiers.** Dès qu’une section contient plusieurs fichiers, son en-tête propose **Tout indexer** ou **Tout retirer**. Avec un seul fichier, utiliser son bouton **+** ou **−**. Les commandes groupées agissent sur tout le dépôt, y compris les nouveaux fichiers visibles. Tout indexer remplace les sélections partielles par les versions enregistrées. Tout retirer remet l’index dans l’état du dernier commit et conserve les fichiers sur disque. Un verrou ou une modification détectée pendant le traitement bloque la mise à jour. Actualiser Git avant de réessayer.

**Retrouver le code depuis Git.** Dans le diff d’un commit ou d’un fichier, toucher **Ouvrir** pour revenir au fichier actuel. Zed réutilise l’onglet et son brouillon s’il est déjà ouvert. Pour ouvrir les fichiers suivis modifiés du projet, choisir **Git → … → Ouvrir les fichiers modifiés** même sans onglet ouvert. On peut aussi chercher cette commande dans les actions ou taper ⌘⌥G puis M. Un fichier modifié avant et après l’indexation ne s’ouvre qu’une fois. Un simple ajout, une suppression ou un fichier non suivi n’entre pas dans la sélection. Le message en haut de l’éditeur indique les échecs de lecture. Toucher la flèche pour le déplier.

**Comparer un projet.** Dans Git, toucher l’icône **±** ou utiliser Ctrl ⇧ D depuis le code. **HEAD** montre les changements enregistrés depuis le dernier commit. **Index** isole ce qui sera commité et **Hors index** ce qui reste à indexer. **Choisir…** ouvre la [liste des branches](revue/comparaison-git/bd-branches.png). Toucher une branche puis un fichier pour [lire le diff](revue/comparaison-git/bd-patch.png) depuis l’ancêtre commun, sans basculer de branche. Pour changer la vue initiale, ouvrir **…** et choisir **Utiliser la branche par défaut** ou **Utiliser HEAD par défaut**. Enregistrer les brouillons pour les inclure.

La comparaison fonctionne en local et avec **Ce Mac**. Recompiler le compagnon avec `./release.sh --locked` avant d’utiliser cette version sur un Mac jumelé. Les branches distantes reflètent la dernière récupération. Le SFTP simple reste limité aux fichiers.

**Depuis l’éditeur.** Ouvrir **Git du fichier…** pour voir les modifications, indexer le fichier actif ou le retirer de l’index. Lorsqu’il existe deux versions du diff, la version non indexée s’ouvre en premier. La palette accepte aussi les noms de commandes Zed. Avec l’éditeur au premier plan, utiliser ⌘Y pour indexer le fichier, ⇧⌘Y pour le retirer, ⌃⌘Y pour tout indexer et ⌃⇧⌘Y pour tout retirer. Enregistrer les brouillons avant l’indexation groupée.

**Cloner un dépôt sur l’iPhone.** Enregistrer les brouillons, puis ouvrir **Projets → Cloner** ou chercher **Cloner un dépôt** dans la palette. Saisir l’URL HTTPS complète sans identifiants, choisir un nom de projet disponible, puis vérifier le nom et l’adresse. Pour un dépôt privé, saisir `utilisateur:jeton` dans le champ masqué. Pour un dépôt public, le laisser vide. Toucher **Cloner**. Le bouton **Annuler** reste disponible pendant le transfert. L’annulation peut attendre la fin d’une requête réseau.

Le projet s’ouvre sur la branche par défaut, avec son suivi sur `origin`. Un dépôt vide démarre sur une branche locale sans commit. Si un onglet est modifié pendant le transfert, retrouver le nouveau dossier dans **Projets**. En cas d’échec, vérifier l’adresse et les droits puis saisir à nouveau le jeton. Le clonage vise le stockage du Duo. Préparer séparément les dépôts hébergés sur le Mac. Les gros dépôts, les sous-modules et certains liens symboliques sont exclus. Voir les [limites de clonage](SPEC.md#clonage-https-sur-liphone).

**Distants Git.** Dans le panneau Git, toucher **… → Distants**, puis **+**. Saisir un nom tel que `origin` et une URL HTTPS complète, sans identifiants. Le projet peut être stocké sur le Duo ou sur **Ce Mac**. Les compteurs ↑ et ↓ comparent la branche active à la dernière référence connue du dépôt.

- **Récupérer** actualise les références de suivi. Les onglets et le dossier de travail restent inchangés.
- **Intégrer** récupère les branches puis avance la branche active si elle n’a pas divergé. Les fichiers touchés sont relus. En cas de divergence, effectuer la fusion ou le rebase sur ordinateur.
- **Publier** prépare l’envoi de la branche active. Vérifier la destination, le nom de la branche et le commit avant de toucher **Publier** dans le formulaire. Le retour clavier ne valide pas l’envoi. Une nouvelle branche est créée si elle était absente et que le serveur confirme son absence. En cas de refus ou d’interruption, récupérer les références et vérifier le résultat avant de réessayer.

Pour un accès authentifié, saisir `utilisateur:jeton` dans le champ masqué de l’opération. Le laisser vide pour une lecture publique. Le port ne mémorise pas cet accès dans les réglages. Pour **Ce Mac**, le jeton passe par la connexion SSH au Mac, qui effectue le transfert HTTPS. Les URL SSH de forge, les redirections, les URL de publication distinctes et les proxies ne sont pas pris en charge. Les limites de taille et les délais du service Mac peuvent interrompre les transferts volumineux.

**Suivi distant.** La vue **Distantes** affiche les références déjà récupérées dans le dépôt. À côté d’une référence, toucher l’icône de création et confirmer le nom de la branche locale à créer. Le sélecteur revient sur cette branche avec son lien de suivi. Toucher son nom pour l’activer. Pour actualiser les références depuis la forge, ouvrir **Distants** puis **Récupérer**.

**Changement de branche.** Une modification ou un brouillon sur un chemin à remplacer bloque le changement. Les autres modifications locales sont conservées. Les onglets concernés sont relus et ceux dont le fichier devient indisponible sont fermés. Une frappe arrivée pendant la bascule est conservée dans son onglet et signalée. Si une opération échoue, vérifier l’état du dépôt et actualiser la vue avant de recommencer. Les worktrees liés, les changements nécessitant la création d’un lien symbolique et les sous-modules doivent être gérés depuis le Mac.

Le graphe parcourt au plus 4 096 commits, par pages de 24 résultats. Le détail affiche 48 fichiers par page. Les dates de l’auteur sont en UTC. Les traits du graphe sont masqués si plus de six colonnes sont nécessaires et dans les vues filtrées. Le filtre suit le chemin exact et ne remonte pas les renommages. Si la révision change pendant la consultation, actualiser Git avant de poursuivre. Sur **Ce Mac**, relancer le serveur avec le binaire `build/zed-git` à jour.

L’indexation par bloc est disponible pour les modifications de fichiers texte UTF-8 suivis, de mode identique, lorsque l’aperçu est complet. Les ajouts ou suppressions de fichiers, les changements de mode, les binaires et les aperçus limités restent gérés depuis la liste par fichier lorsque le dépôt le permet. Un onglet modifié doit être enregistré avant indexation. Si le diff ou le dépôt a changé depuis la lecture, actualiser la liste et vérifier les changements. L’indexation et le retrait d’un bloc ne modifient jamais le fichier de travail.

Le port utilise libgit2 sur le téléphone pour les projets locaux. Pour le serveur de test **Ce Mac**, le même moteur tourne sur le Mac via le sous-système SSH dédié `zed-git`. Relancer `./mac-ssh.sh` après mise à jour. Le dossier interne `.git` est masqué dans Fichiers et inaccessible par le service de fichiers jumelé. Les opérations Git passent par libgit2. Le profil de test est réservé aux projets de confiance.

Les autres profils SSH restent limités à SFTP. Les dépôts imbriqués, les worktrees liés, les sous-modules, les conflits binaires ou par suppression, les fusions à plus de deux parents, les envois forcés et le rebase ne sont pas intégrés. Git mobile refuse les projets dépassant 30 000 entrées, métadonnées comprises, ou 512 changements. Il limite les fichiers à indexer à 2 Mio et refuse les liens et certains dépôts spéciaux.

### Agent

Depuis le dossier de travail sur le Mac Apple Silicon, exécuter `./agent-local.sh` après `./setup.sh`. Le premier démarrage installe les dépendances MLX et télécharge une révision fixe de Qwen2.5-Coder 0.5B Instruct 4 bits dans `.agent-cache/` (environ 277 Mio de modèle). Le serveur écoute uniquement sur la boucle locale du Mac. Laisser le processus actif pendant les essais puis l’arrêter avec Ctrl+C. Le modèle sert à tester le parcours et peut produire du code erroné.

Ouvrir un fichier puis **Agent → Question** ou **Agent → Modifier**. L’adresse par défaut pour le simulateur est `http://127.0.0.1:18517/v1/chat/completions`, modèle `default_model`. **Serveur** et **Modèle** permettent de choisir un autre service compatible avec Chat Completions, sans authentification, en HTTPS ou en HTTP sur une adresse de boucle locale. Ne pas saisir de clé dans l’adresse. Sur téléphone physique il faut un service joignable depuis l’appareil.

Par défaut, le fichier actif entier est joint. Pour poser une question sur quelques lignes, sélectionner le code puis utiliser **Actions → Agent · Ajouter la sélection au fil** (⌘>). À défaut de sélection, la ligne non vide du curseur est reprise. Vérifier l’extrait et toucher **Terminé** pour écrire la question. Une modification du texte invalide l’extrait. Le bouton **Actualiser** reprend la sélection courante.

**Continuer avec un résumé.** Dans un fil enregistré, ouvrir **+ → Continuer avec un résumé**. La commande est également disponible dans Actions et apparaît directement à la limite des 100 échanges. Vérifier les messages et la destination. **Résumer** envoie toute la discussion au modèle actif et peut entraîner une facturation. Relire le résultat avant de toucher **Créer le fil**. **Annuler** ramène à la conversation d’origine.

Le nouveau brouillon reprend le profil et le résumé. Il démarre sans fichier joint. Ajouter une question puis toucher **Envoyer** pour lancer la nouvelle discussion. L’historique permet de rouvrir le fil d’origine. Un brouillon conservé, une demande en attente ou une revue ouverte doit être traité avant de continuer.

**Mentionner un dossier.** Dans l’Agent, ouvrir **Contexte → @Dossier**. On peut aussi terminer la saisie par `@dossier` ou `@directory`, puis toucher le trombone. Parcourir les dossiers ou saisir un nom ou un chemin et toucher **Chercher**. La recherche porte sur tout le projet. Un appui sur une ligne sélectionne le dossier. La flèche remonte d’un niveau.

- **Chemin seul** indique au modèle un dossier relatif au projet, par exemple `src/équipe/`. Les autorisations des outils restent inchangées.
- **Voir le contenu** prépare les textes du dossier et de ses sous-dossiers en incluant les changements des onglets ouverts. Vérifier la liste et le contenu avant de toucher **Joindre la copie**. La copie reste identique jusqu’à son retrait ou son remplacement. Refaire la sélection pour actualiser les textes. Les chemins et textes comptent dans le budget de 32 Kio de contexte.
- Pour envoyer uniquement le dossier, retirer les pièces déjà jointes et désactiver l’historique avant de le choisir. Vérifier aussi les noms et textes visibles, qui peuvent contenir des informations privées. **Terminé** revient à la question. Seul **Envoyer** lance la demande.

**Mentionner un symbole.** Dans l’Agent, ouvrir **Contexte → @Symbole**. On peut aussi terminer la saisie par `@symbole` ou `@symbol`, puis toucher le trombone. La liste présente les fonctions, classes et méthodes du projet local ou SSH, six par page. Saisir une partie du nom pour filtrer. Le chemin et la ligne sous chaque nom distinguent deux symboles homonymes. Les flèches, Page précédente, Page suivante et Entrée fonctionnent avec un clavier physique.

- Toucher une ligne affiche les lignes exactes du symbole, avec le texte de l’onglet s’il est modifié et non enregistré. Un fichier fermé est lu sur le disque ou par SFTP.
- **Ajouter au contexte** conserve les autres pièces et l’historique. **Extrait seul** retire les autres pièces et désactive l’historique pour ce message. Joindre à nouveau le même symbole remplace la copie précédente. La croix retire le symbole.
- En mode édition, le fichier actif reste joint et **Extrait seul** est masqué. L’extrait reste en lecture seule et ne change pas les fichiers que l’Agent peut modifier.
- **Retour** revient à la liste puis ferme le sélecteur. **Actualiser** relit le projet. Les fichiers cachés et ceux exclus par `.gitignore` ou `.ignore` n’apparaissent pas. Un symbole de plus de 32 Kio est refusé.

**Joindre un autre fil.** Depuis **Contexte → @Fil**, cherchez un titre, un fichier ou un passage de la conversation. **Archives** affiche les anciens fils. Ouvrir un résultat montre les questions et réponses enregistrées dans le même projet avec le même serveur et le même modèle. Vous pouvez aussi terminer votre saisie par `@thread` pour faire apparaître le raccourci **@Fil**.

1. Relisez le fil et vérifiez le modèle et son adresse. **Résumer** envoie ces échanges au fournisseur pour une première requête, qui peut être facturée. Les fichiers joints et les résultats d’outils enregistrés restent exclus, sauf si les messages les citent.
2. Relisez le résumé. **Joindre** l’ajoute au brouillon. Vous pouvez joindre plusieurs fils. **Retirer** supprime le résumé du brouillon.
3. Vérifiez les autres pièces jointes et l’historique avant de toucher **Envoyer**. Ce deuxième envoi inclut les résumés sélectionnés. Un résumé ne donne aucun droit de modification sur les fichiers cités.

**Régler le raisonnement.** Dans **Agent → … → Raisonnement**, choisir l’un des six niveaux de Zed, de **Minimal** à **Maximal**. Le nouveau réglage s’applique au prochain envoi du fil. **Automatique** laisse le serveur décider et omet `reasoning_effort`. **Désactivé** envoie explicitement `none`. Vérifier les niveaux pris en charge et le coût auprès du fournisseur. Si le serveur refuse la valeur, repasser à **Automatique** et réessayer manuellement.

Avec le focus dans le panneau Agent, ⌥⌘' ouvre ou ferme le menu, ⌃' passe au niveau suivant et ⌥⌘K désactive ou réactive le niveau choisi. Depuis **Automatique**, ⌥⌘K sélectionne **Moyen**. Les réglages restent verrouillés pendant un envoi ou tant que des messages attendent dans la file.

**Enregistrer le profil et le niveau** définit les valeurs des nouveaux fils pour ce projet, ce serveur et ce modèle. **Revenir aux valeurs par défaut** les applique au fil courant. Les fils temporaires ne modifient pas les valeurs par défaut. Les résumés automatiques gardent les paramètres du serveur.

**Faire relire une branche par l’Agent.** Ouvrir un fichier puis **Git → … → Changements de la branche**. Choisir la base et toucher **Revoir avec l’Agent**, ou utiliser ⌥⌘G puis R dans la comparaison. Le nouveau fil contient uniquement la question et une copie du diff des fichiers suivis depuis l’ancêtre commun. Relire le diff, toucher **Terminé**, adapter la question, puis **Envoyer**. **Brouillon** permet de conserver la demande pour plus tard avec cette même copie. Si le code a changé, refaire la comparaison.

**Dans une question existante**, choisir **Contexte → @Diff** pour joindre le diff avec la branche par défaut. Les autres pièces et l’historique choisis restent inclus. Retirer le fichier actif si nécessaire. **Replier le diff** masque son contenu dans l’aperçu. **Retirer le diff** le détache de la demande. Les pièces jointes se partagent 32 Kio. La revue nécessite un dépôt local ou le compagnon Git à jour sur le Mac. Les connexions SFTP seules ne fournissent pas Git.

**Joindre un diagnostic à l’Agent.** Dans **Contexte → @Diagnostics**, choisir **Erreurs**, **Avertissements** ou **Les deux**. Vérifier les extraits et la destination, puis toucher **Joindre**. Pour exclure les autres pièces jointes, utiliser **Tout retirer** avant de choisir les diagnostics. Désactiver **Historique inclus** pour exclure les échanges précédents. En mode modification, le fichier actif reste requis. Après un changement des onglets analysés, relancer l’analyse et joindre la nouvelle sélection.

Le profil **Ce Mac** nécessite le compagnon à jour pour inclure les fichiers fermés. Les extensions HTML et TOML activées peuvent aussi analyser les onglets ouverts. En fin de message, taper `@diagnostics` propose ce menu au même emplacement que **Contexte**. Seul un appui demande l’analyse. Le texte saisi reste dans le message.

Dans le message, ouvrir **Contexte** (⌃;) pour choisir parmi les onglets ouverts. **Entier** joint ou retire le fichier complet. **Sélection** le remplace par les extraits affichés. Pour envoyer seulement une question, utiliser **Tout retirer** et désactiver **Historique inclus**. Les modifications nécessitent le fichier actif entier. Les autres pièces jointes peuvent aussi se préparer avec **Joindre des fichiers**. Les choix s’appliquent à ce message et à son brouillon.

Le serveur reçoit le chemin des pièces jointes et leur texte ou les extraits choisis, y compris le contenu non enregistré. L’historique ajoute jusqu’à quatre échanges précédents. Le couper pour une requête laisse le fil enregistré. Les outils de lecture du profil restent soumis à leurs propres autorisations. Une réponse antérieure peut citer une pièce jointe. Le bouton **+** ouvre le menu de création. Dans le panneau Agent, ⌥⇧⌘N ouvre le même menu et ⌘N crée directement un fil vide. Les échanges terminés sont conservés dans le stockage privé de l’application, y compris si vous fermez le fichier ou changez de serveur. Pour une conversation sans historique local, choisir **+ → Fil temporaire** avant de poser la question. Cette option ne modifie pas les pratiques du serveur. Ne pas envoyer de secrets. Le texte des fichiers est limité à 32 Kio au total. Le modèle local impose aussi sa propre limite de contexte.

**Lire et arrêter une réponse.** Les questions affichent la réponse au fil de sa génération. Pour une modification, le compteur indique les octets reçus. Le diff apparaît après réception de la réponse complète et validation du format. **Arrêter** ferme la requête. Dans le panneau compact, **Échap** l’arrête aussi. Le serveur a déjà reçu le contexte et peut continuer à calculer de son côté.

**Revoir la demande** rouvre la question ou la consigne de modification après un arrêt ou une erreur. Relire le texte et vérifier les pièces jointes avant de confirmer. L’application utilise les versions actuelles des fichiers et ne renvoie rien automatiquement. Le texte en attente de reprise reste en mémoire dans cet onglet. Seuls les échanges terminés entrent dans le fil.

Le bouton **Réponses progressives**, sous le choix du modèle, est activé par défaut. Le désactiver pour les serveurs qui exigent `stream: false`. Si le serveur renvoie directement du JSON, la réponse s’affiche en une fois.

**Profils de l’agent.** Dans un fil ouvert, toucher le nom du profil ou utiliser ⌘I quand le panneau Agent a le focus. La recherche d’actions propose aussi `agent::ToggleProfileSelector` et `agent::ManageProfiles`.

| Profil initial | Question | Proposer un diff | Outils de lecture disponibles |
| --- | --- | --- | --- |
| Write | Oui | Oui, avec revue | Lire, lister, chercher un chemin ou du texte |
| Ask | Oui | Non | Les quatre outils de lecture |
| Minimal | Oui | Non | Aucun |

Dans la liste, toucher **…** à côté d’un profil ou utiliser ⌥⌘P pour gérer le profil actif. **Dupliquer** crée un profil personnalisé. Cocher uniquement les outils souhaités, puis toucher **Utiliser dans ce fil**. **Définir par défaut** s’applique aux fils sans choix explicite dans ce projet, pour ce serveur IA et ce modèle. Les changements apportés à un profil modifient ses capacités dans les autres fils qui l’utilisent. Les profils personnalisés peuvent être renommés et supprimés. Les trois profils fournis peuvent être réinitialisés.

**Explorer le projet.** Toucher **Explorer** à côté du profil pour activer ou désactiver la lecture supplémentaire. Choisir explicitement un profil disposant d’outils active cette option. Un nouveau fil et un fil rouvert démarrent avec l’exploration désactivée. Le modèle reçoit le fichier actif, les pièces jointes sélectionnées et le contexte habituel dès que vous envoyez une demande. L’exploration lui permet de demander ensuite une liste, une lecture ou une recherche dans le projet selon les outils autorisés. Minimal conserve le fichier actif, les pièces jointes et le contexte récent à chaque envoi.

1. Lire le chemin, le projet et le destinataire. **Aperçu** charge une copie locale du résultat, avec priorité au contenu de l’onglet déjà ouvert. Pour un projet distant, cela peut déclencher une lecture SSH.
2. Relire le contenu et vérifier les informations sensibles. **Partager une fois** transmet exactement cet aperçu au modèle. **Refuser** transmet un refus. Le serveur peut toujours utiliser les informations déjà reçues. **Arrêter** interrompt la demande.
3. Dans le panneau compact, **⌘Y** autorise le partage après chargement de l’aperçu et **⌥⌘Z** refuse. Ces raccourcis sont limités à la demande d’accès. Dans l’éditeur, **⌘Y** reste associé à Git.
4. Déplier **Accès de la dernière demande** pour revoir chaque décision. Le chevron ouvre [le résultat partagé](revue/cartes-outils/tc-open.png), y compris si le fichier a changé depuis. Une croix orange marque un refus. Le texte refusé reste inaccessible à l’agent et ne figure pas dans la carte.
5. Pour retrouver un passage, ouvrir la loupe du fil. Une carte repliée se retrouve par son intitulé, son chemin ou le nom de l’outil. Déplier la carte pour inclure [le contenu du résultat](revue/cartes-outils/tc-grep.png) dans la recherche. Par défaut, les détails restent en mémoire pour la dernière demande, puis disparaissent au prochain envoi ou au changement de fil. La réponse du modèle peut elle-même citer des extraits partagés.

**Écrire une demande multiligne.** Dans l’Agent, toucher **Question** ou **Modifier**. Sur le clavier de l’iPhone, **Retour** insère une ligne. Sur un clavier physique, utiliser **⇧Entrée** pour une nouvelle ligne, **⇧⌘V** pour coller du texte brut et **Entrée** pour envoyer ou ajouter à la file. Les flèches d’agrandissement et **⇧⌥Échap** basculent entre le champ compact et l’éditeur agrandi. La limite est de 32 Kio en UTF-8. Un dépassement laisse la demande dans le champ.

**Garder un brouillon.** Toucher **Brouillon**, puis **Reprendre** ou **Reprendre modif.** dans le même fil. Les questions et les propositions de modification ont chacune leur brouillon en mémoire. **Annuler** abandonne le texte ouvert. Un changement de fil, la fermeture de l’onglet ou de l’app peut supprimer le brouillon. Vérifier les fichiers joints et le serveur avant d’envoyer. Pour corriger une entrée déjà en attente, utiliser son crayon puis **Valider**.

**Questions en attente.** Pendant une réponse, toucher **+** puis **Ajouter**. Ouvrir **En attente** pour modifier, supprimer ou envoyer une question en priorité. **Envoyer** sur une ligne de la file et **Maintenant** dans le champ de suivi interrompent la réponse en cours. L’éclair sur la première question permet de la joindre à la prochaine réponse après la décision sur un outil compatible. **Arrêter** suspend la file. Si le fichier ou le profil change, relire la question et confirmer son nouvel envoi. Les messages en attente sont perdus si iOS termine l’app.

**Ouvrir en Markdown.** Dans l’Agent, toucher **⋯ → Ouvrir en Markdown** ou chercher `agent::OpenActiveThreadAsMarkdown` dans la palette. Le nouvel onglet contient les questions, les réponses et le texte des résultats autorisés encore disponibles, même repliés. Une lecture refusée garde uniquement son libellé et son statut. Le fil reste attaché à l’onglet initial.

Le brouillon reste en mémoire. Pour le conserver, appuyer sur ⌘S, vérifier le dossier puis choisir un nom Markdown libre. Sur un projet distant, cette confirmation écrit la transcription sur le serveur, y compris les résultats d’outils. Fermer puis abandonner le brouillon laisse le projet intact. Enregistrer avant de quitter l’application pour conserver les modifications.

**Conserver un résultat.** Dans un fil enregistré, ouvrir **⋯ → Résultats des outils** après la réponse. Déplier la carte voulue et toucher [Conserver sur l’iPhone](revue/outils-conserves/ph-keep.png). Cette commande enregistre une copie locale du résultat approuvé, qui peut contenir du code ou des données sensibles. Elle est indisponible dans les fils temporaires et pour les demandes refusées.

Après relance, reprendre le fil avec l’horloge. Les cartes conservées sont repliées sous leurs questions. Les déplier pour [chercher dans leur contenu](revue/outils-conserves/ph-restored.png). Les résultats ne figurent ni dans la recherche globale des conversations, ni dans la copie JSON, ni dans le contexte envoyé à la prochaine question. Pour supprimer une copie locale, toucher **Conservé sur l’iPhone** puis [Retirer la copie](revue/outils-conserves/ph-confirm.png). Le relevé temporaire de la dernière demande reste consultable jusqu’au prochain envoi ou au changement de fil.

Les serveurs compatibles avec les appels de fonctions de Chat Completions peuvent demander jusqu’à quatre outils successifs. Les quatre opérations disponibles sont `list_directory`, `read_file`, `find_path` et `grep`. L’exploration n’autorise aucune écriture. Les diffs restent limités aux onglets envoyés au départ et exigent une validation. Le petit modèle Qwen fourni effectue une sélection d’outil par demande et peut se tromper ou n’en proposer aucun. Pour essayer avec le compagnon local, créer `demo.py`, y écrire `x = 7`, l’enregistrer puis poser la question « Read demo.py » depuis un autre fichier avec l’exploration activée.

**Rechercher avec l’agent.** Avec le compagnon local, activer l’exploration puis utiliser **Question**. Saisir `/find_path **/*.rs` pour trouver les chemins Rust, ou `/grep fn\s+main` pour rechercher une fonction. Le compagnon peut aussi proposer l’outil à partir d’une question. Chaque page passe par **Aperçu**, puis **Partager une fois** ou **Refuser**. L’aperçu peut inclure des lignes voisines et le contenu non enregistré d’onglets ouverts. Vérifier les extraits avant de les partager.

Après la réponse, déplier **Accès de la dernière demande** et toucher un chemin ou une ligne. Ces liens proviennent de la recherche dans le projet. Si le texte a changé après la recherche, Zed signale que le résultat est périmé. Le modèle peut se tromper dans les chemins cités dans sa réponse.

**Reprendre un fil.** Dans le panneau Agent, toucher l’horloge. **Récentes** et **Archives** affichent les conversations du projet pour le serveur IA et le modèle actifs. La loupe cherche dans les titres, les chemins et les échanges. Toucher une ligne pour reprendre le fil dans l’onglet actif. Si vous avez changé de fichier, le prochain envoi utilisera le fichier actif avec les derniers échanges de ce fil. Reprendre un fil ne déclenche aucun envoi. Revenir au serveur et au modèle d’origine pour retrouver leurs conversations.

**Transférer un fil entre le Mac et le Duo.** Dans Zed Desktop, lancer `agent::CopyThreadToClipboard`. Transférer le texte du presse-papiers vers le Duo, ouvrir un fichier du projet puis **Agent → ⋯ → Importer un fil Zed…**. Vérifier le titre et la première question avant de toucher **Importer**. Le nouveau fil est enregistré sur l’iPhone dans l’historique du projet, du serveur et du modèle actifs. L’original reste disponible. Aucun message ne part au modèle pendant l’import. Relire le contenu avant de poursuivre, car les échanges peuvent contenir des instructions ou du code confidentiel.

Dans l’autre sens, choisir **Copier le fil pour Zed** sur le Duo puis `agent::LoadThreadFromClipboard` sur le Mac. Les questions et réponses sont transférées sous forme de texte. La compression et le base64 ne chiffrent pas le contenu. Les pièces jointes, résultats d’outils, autorisations, profils, réglages du modèle et changements à appliquer restent hors de l’échange. **Copier en JSON** conserve l’ancien export lisible du Duo, distinct du format de transfert. Dans Agent, ⌥⌘M ouvre ou ferme les options et ⇧Tab passe au profil suivant.

**Gérer une conversation.** Le menu **⋯** permet de renommer, archiver, restaurer, copier au format JSON ou supprimer le fil ouvert. La suppression nécessite une confirmation. Un fil archivé doit être restauré pour poursuivre la discussion. Chaque fil conserve au plus 100 échanges. Les réponses peuvent contenir du code ou des informations sensibles. Le stockage SQLite local ne comporte pas de chiffrement applicatif supplémentaire. La reprise du fil ne sélectionne aucune pièce jointe et n’applique aucune modification.

**Retrouver un passage.** Dans l’Agent, toucher la loupe du fil ou utiliser ⌘F avec le focus dans le panneau. Le [lecteur](revue/recherche-fil/ts-query.png) parcourt les questions et les réponses dans l’ordre chronologique. Les flèches du bandeau, Entrée et ⇧Entrée, ou ⌘G et ⇧⌘G passent d’une occurrence à la suivante ou à la précédente. Les trois boutons de gauche activent la casse (⌥⌘C), le mot entier (⌥⌘W) et les expressions régulières (⌥⌘X). Échap ferme le champ en conservant la position. Dans la conversation, ↑ et ↓ défilent de trois lignes, ⇧Page précédente et ⇧Page suivante passent d’une question à l’autre. Utiliser le chevron gauche pour revenir à l’Agent. La recherche de l’historique continue de filtrer la liste des fils.

**Interrompre une revue.** Dans un fil enregistré, ouvrir [Revue → Mettre de côté](revue/reprise-agent/cp-menu.png) avant de quitter. Attendre la fin de l’enregistrement. La base locale conserve les chemins des fichiers concernés, les empreintes des brouillons, les positions des éditions, les remplacements proposés et les cases cochées. Ces remplacements peuvent contenir du code sensible. Le fil temporaire ne propose pas cette option.

**Reprendre.** Dans [Conversations](revue/reprise-agent/cp-history.png), choisir le fil marqué **Revue de côté** puis [Reprendre la revue](revue/reprise-agent/cp-saved.png) ou ⌃⇧R. Zed relit les fichiers manquants, éventuellement sur l’hôte SSH. Il vérifie d’abord les brouillons déjà ouverts. Un changement de contenu [bloque la reprise](revue/reprise-agent/cp-stale.png). Le fil reste disponible. Aucun appel au modèle ni enregistrement des fichiers ne découle de la reprise.

Une fois la revue reprise, la sélection et les décisions mettent à jour la sauvegarde. Les modifications déjà gardées restent dans les brouillons et suivent les règles de sauvegarde de l’éditeur. Pour abandonner les changements en attente, choisir **Supprimer la revue…** et confirmer. Les échanges et les brouillons restent disponibles. Terminer la revue efface aussi les changements en attente de l’historique.

**Modifier** présente les changements par fichier. Les blocs sont tous cochés au départ. Toucher une ligne pour l’exclure ou la remettre dans la sélection. **Appliquer** garde les blocs cochés, refuse les autres et termine la revue.

Pour décider en plusieurs étapes, ouvrir [**Revue**](revue/relecture/rv-menu.png). **Garder la sélection** (⌘Y ou ⌥⌘Y) modifie les brouillons concernés. **Refuser la sélection** (⌥⌘Z) retire les blocs cochés. Les autres restent à examiner. **Tout garder** (⌥⇧Y) et **Tout refuser** (⌥⇧Z) concernent tous les blocs encore en attente. Depuis le texte, ⌃⇧R rouvre la proposition du fil actif.

Dans **Agent**, toucher la flèche d’annulation ou **Annuler le dernier refus** (⌥⇧U) pour remettre les blocs refusés en revue, y compris après un refus global. Cette possibilité reste en mémoire dans le fil actuel. Elle expire notamment au prochain envoi ou changement de profil. Pour annuler une modification déjà appliquée, utiliser ⌘Z dans le fichier concerné.

Avant toute modification, Zed vérifie ensemble les onglets du lot. Si un fichier a changé, a été fermé puis rouvert ou est protégé, le lot reste en attente. Exclure ses blocs ou relancer la demande. Enregistrer explicitement puis ouvrir **Git** pour vérifier les modifications.

Le protocole ACP, les agents externes, les outils autonomes sur le dépôt et l’exécution de commandes restent à intégrer.

### Enregistrer et annuler

**Tout enregistrer** (⌥⌘S) est disponible dans le menu du fichier et la palette. Le Duo vérifie le contenu et le dossier de chaque fichier modifié avant la première écriture. Si un conflit est déjà présent, rien n’est écrit. Les enregistrements se font ensuite successivement avec un nouveau contrôle par fichier. Une erreur pendant cette phase peut laisser certains fichiers enregistrés. Le message indique le nombre d’écritures confirmées. Les autres brouillons et les modifications intervenues pendant le transfert restent à enregistrer.

**Enregistrer sous…** (⇧⌘S) crée une copie. **Enregistrer sans formater** est également accessible dans la palette.

- **Enregistrer** — Toucher la flèche bleue dans l’en-tête du document. Avant de quitter, vérifier que la coche apparaît et que le point de l’onglet disparaît.
- **Annuler ou rétablir** — Clavier fermé, toucher le nom du langage (par exemple **HTML ⌄**), puis **Annuler** ou **Rétablir**. Clavier ouvert, utiliser les flèches du bandeau de saisie.
- **Clavier externe** — Dans le document actif, **⌘S** enregistre, **⌘Z** annule et **⇧⌘Z** rétablit. **⇧⌘P** ouvre la recherche des commandes. Le document doit être visible et avoir le focus. Fermer les menus, les formulaires (y compris **Chercher**) et les dialogues avant d’utiliser ces raccourcis. Sur un Duo plié, revenir à **Éditeur** si un panneau masque le document.

Ces commandes UIKit suivent les mêmes règles que les boutons. Après **⌘S**, attendre la coche et la disparition du point avant de quitter. Une modification faite pendant le transfert reste à enregistrer.

### Limites des fichiers

Les projets locaux et SFTP acceptent les fichiers texte UTF-8 de 2 Mio au maximum, sans octet nul. Au-delà de **512 entrées** dans un dossier, Zed refuse d’en afficher le contenu. Les entrées masquées ou non prises en charge comptent dans cette limite.

Les fichiers locaux et SFTP sans droit d’écriture pour leur propriétaire s’ouvrent en lecture seule. Utiliser **Enregistrer sous…** et choisir un nouveau nom pour modifier une copie. Si le droit d’écriture est retiré pendant l’édition, la même commande permet de conserver les modifications.

Dans les projets locaux et sur **Ce Mac**, Zed conserve les attributs étendus, notamment les étiquettes du Finder. Si leur copie ne peut pas être vérifiée, si leur taille totale dépasse 2 Mio ou si des droits spéciaux empêchent un remplacement sûr, utiliser **Enregistrer sous…** pour créer une copie du texte. Les autres serveurs SFTP ne garantissent pas la conservation de ces attributs.

Si un fichier local ou SFTP mélange plusieurs types de fins de ligne (LF, CRLF ou CR), Zed conserve les octets d’origine tant que le texte reste inchangé. Après modification, **Enregistrer** refuse de remplacer l’original. Utiliser **Enregistrer sous…** et choisir un nouveau nom pour créer une copie avec des fins de ligne LF. Pour convertir le fichier sur place, ouvrir le menu du langage puis **Fins de ligne…**. Le bouton **Enregistrer en LF** ou **Enregistrer en CRLF** écrit aussi le brouillon en cours, sans formatage supplémentaire. Le contrôle des modifications externes reste actif.

Dans le même menu, **Choisir un langage…** (⌘K puis M) applique une grammaire à l’onglet sans changer le nom du fichier. Filtrer par nom ou extension, puis toucher le résultat. **Texte brut** désactive la coloration et **Détection automatique** rétablit le choix par chemin. HTML et TOML dépendent des extensions actives. Une grammaire différente de celle du chemin ne lance pas un autre serveur de langage sur le Mac. Les deux commandes sont disponibles dans la palette.

Chaque nom de fichier ou de dossier est limité à **200 octets en UTF-8**. Zed masque les entrées dont le nom dépasse cette limite ou contient `/`, `\` ou un caractère de contrôle. Il refuse aussi de les créer. Un nom de projet local ne peut pas commencer par un point.

Zed réserve `.DS_Store` et les noms formés de `.zed-` suivi d’un UUID de version 4, sans distinction de casse. Il masque ces entrées et refuse de les créer. Un nom comme `.zed-notes` reste utilisable.

## Extensions

[Autocomplétion sur le Duo](captures/duo-auto.png) · [Résultats du test](logs/marketplace.txt)

**Extensions** interroge le [catalogue officiel de Zed](https://zed.dev/extensions). La liste initiale comprend les thèmes, les extraits de code, HTML et TOML. La loupe envoie la recherche à l’API Zed. Utiliser **Installer**, puis déplier le nom de l’extension pour choisir une variante ou désinstaller. **One Dark** restaure le thème initial. Les couleurs du code et du fond de l’éditeur suivent le thème. Les panneaux mobiles gardent leurs propres couleurs.

### Versions et mises à jour des extensions

Ouvrir **Extensions** avec ⇧⌘X. Au démarrage, le Duo restaure les extensions locales, puis interroge le catalogue officiel avec les identifiants des paquets à vérifier. Il applique les mises à jour compatibles et installe HTML par défaut. Si vous désinstallez HTML, le Duo conserve ce choix. Pour passer en [mode manuel](revue/versions-extensions/au-manual.png), ouvrir **⋯** et décocher **Actualiser au lancement**.

Pour garder une version précise, déplier une extension et toucher **Autre version…**. Depuis le catalogue, utiliser **⋯** sur sa ligne. Dans la [liste des versions](revue/versions-extensions/au-versions.png), utiliser la loupe pour filtrer les numéros puis **Installer**. La mention [Fixe](revue/versions-extensions/au-pinned.png) exclut le paquet des vérifications automatiques et groupées. **Activer les mises à jour auto** dans sa fiche le réintègre. Vous pouvez aussi décocher **Mises à jour auto** pour conserver la version actuelle sans la retélécharger.

Dans le menu général **⋯**, choisir une catégorie ou **Vérifier les mises à jour**. Cette dernière action envoie les identifiants des extensions installées sans version fixe. Elle ne modifie aucun fichier. La flèche circulaire actualise la recherche courante. **Recharger les extensions** relit les archives locales, y compris hors connexion.

Dans [les mises à jour disponibles](revue/maj-extensions/xu-updates.png), toucher **Mettre à jour** sous le paquet choisi ou **Tout mettre à jour**. Les thèmes et les extraits compatibles se mettent à jour séparément. Si une version supprime le thème actif, choisir d’abord un autre thème. Un paquet d’extraits désactivé reste désactivé. En cas d’échec sur une extension, les mises à jour réussies restent acquises. Vérifier le message d’erreur avant de relancer. **Copier la liste** copie les noms, identifiants et versions installés.

Pour reproduire le test de mise à jour dans un cache isolé sur le Duo QA, lancer `./market-update-test.sh` après compilation. Utiliser `./market-update-test.sh --versions` pour les cinq relances de contrôle du choix des versions. Le scénario dépend de la disponibilité des archives historiques sur le catalogue officiel. Il vérifie aussi la lecture du presse-papiers après copie et restaure le contenu précédent.

### Extraits du catalogue

Dans **Extensions**, toucher **Extraits**, puis **Installer**. Ouvrir un fichier Python et saisir `ifm` avec Python Snippets installé. Valider la proposition, remplacer le module par `pathlib`, puis passer au champ suivant avec ⇥ et saisir `Path`. Le résultat est `from pathlib import Path`. La liste **Extraits de code…** du fichier permet aussi de rechercher les extraits actifs.

Pour utiliser un extrait dans un autre langage ou un fichier texte, déplier l’extension installée et choisir **Insérer…** pour la portée voulue. Cette commande nécessite un fichier modifiable. L’insertion peut être annulée. Les définitions personnelles puis celles du projet ont priorité en cas de nom identique dans la liste du fichier.

Les extensions qui contiennent uniquement des extraits disposent de **Désactiver** et **Activer**. La désactivation conserve le téléchargement et persiste au redémarrage. La désinstallation retire uniquement la contribution de l’extension à la bibliothèque.

### TOML 1.1.0

Dans **Extensions**, rechercher **TOML** et toucher **Installer**. Un `Cargo.toml` déjà ouvert reçoit la coloration et le plan de symboles sans avoir à le fermer. Le même langage s’applique aux fichiers `.toml`, à `Cargo.lock`, à `Pipfile` et à `uv.lock`.

Dans **TOML ⌄**, utiliser **Vérifier** pour détecter les erreurs de syntaxe et les clés en double. Toucher une erreur pour sélectionner sa plage dans le texte. **Formater** applique les règles de Taplo au brouillon entier. Si le document est invalide, les diagnostics apparaissent et le texte reste intact. Utiliser **Annuler** pour revenir au texte initial ou **Enregistrer** pour écrire les modifications.

L’app vérifie l’archive et le composant WebAssembly de cette version. Le moteur Taplo embarqué travaille sur l’appareil, dans la limite de 512 Kio de texte et de 64 niveaux d’imbrication. Les schémas distants, la complétion pilotée par schéma et les configurations de projet Taplo restent à intégrer. Le script `./toml-test.sh` utilise le catalogue officiel et un cache temporaire sur le Duo QA.

### HTML 0.3.2

Installer [HTML](https://zed.dev/extensions/html) et ouvrir un fichier .html, .htm ou .shtml. La coloration emploie la grammaire Tree-sitter fournie avec le port et les requêtes de l’extension. Ouvrir **HTML ⌄** en haut à droite. Les trois commandes analysent le document sur l’appareil.

- **Compléter** suggère des balises, attributs et fermetures à la position du curseur. Après `<`, les suggestions apparaissent automatiquement dans les fichiers de 64 Kio ou moins. Toucher une proposition pour l’insérer.
- **Vérifier** recherche certaines erreurs de syntaxe et balises non fermées. Toucher un diagnostic pour aller à la ligne indiquée. Cette vérification ne couvre pas toute la norme HTML.
- **Formater** reformate le document entier avec une indentation de deux espaces. Le changement est annulable. Utiliser **Enregistrer** pour l’écrire sur disque.

Les trois commandes manuelles sont limitées à **512 Kio** de texte UTF-8. Même sous ce seuil, Zed peut refuser un document trop complexe, par exemple si l’analyse dépasse 128 niveaux d’imbrication. Le résultat du formatage est limité à 2 Mio.

**Formater** conserve le contenu des balises `<style>` et `<script>`, quelle que soit sa longueur. Il préserve aussi le texte des balises `<title>`, `<textarea>` et `<pre>`. Le reste du HTML peut toujours être reformaté dans les limites ci-dessus.

Le port vérifie les empreintes SHA-256 de l’archive et du composant. Il interprète le module de cette version avec wasmi pour initialiser l’extension et déterminer la commande et les options du serveur. Un adaptateur appelle localement vscode-html-languageservice et parse5 dans JavaScriptCore. Aucun processus Node n’est lancé sur iOS. L’adaptateur couvre cette version de HTML uniquement. Les autres modules WebAssembly et les versions futures requièrent un portage ou une validation.

Les archives sont conservées dans le dossier privé de l’app pour les relances hors ligne. En dehors de HTML et TOML, le port accepte les extensions compatibles composées de thèmes JSON ou d’extraits sans code exécutable. Les extraits doivent être déclarés dans le manifeste sous `snippets.json` ou `snippets/<portée>.json`. Leurs limites sont de 256 Kio et 512 extraits par fichier, 1 Mio et 1 024 extraits par extension et 4 096 extraits d’extensions au total. Chaque archive est limitée à 4 Mio compressés, 12 Mio décompressés et 64 fichiers ordinaires. Le manifeste `extension.toml` est limité à 64 Kio. Zed accepte jusqu’à 32 extensions installées et 512 variantes de thèmes au total, avec un maximum de 128 variantes par extension. Les mises à jour automatiques restent à intégrer.

Dans chaque variante de thème, un tableau ou un objet JSON peut contenir au maximum **1 024 entrées**. Toutes les variantes d’une même extension partagent un budget de 2 Mio pour les styles. Zed compte 64 octets par entrée, auxquels s’ajoute la taille en UTF-8 des clés et des chaînes de caractères. Une petite archive peut donc dépasser ce budget.

Pour reproduire le test connecté, exécuter `./market-test.sh` après `./run.sh`. Le script utilise uniquement le Duo QA. Il installe Catppuccin, Tokyo Night, HTML et les extensions d’extraits Python, Rust et TypeScript. Sur sept lancements, il vérifie les thèmes, le module HTML, la complétion, les champs des extraits, l’insertion explicite, l’annulation, la restauration, la désactivation et la réactivation. Après désinstallation, le script réinstalle les extensions en passant par le filtre tactile pour Python et vérifie une dernière relance.

## Serveurs SSH

Ouvrir **SSH** ou appuyer sur ⌃⌘O. Toucher le serveur pour parcourir le dossier. Pour retrouver les fichiers ouverts la dernière fois, toucher **Reprendre** sous son nom. Cette ligne indique le nombre d’onglets mémorisés et le fichier actif. Dans une session SSH, ⌃⇧⌘O ouvre le dossier courant dans **Fichiers**.

Le démarrage reste local. La reprise relit les fichiers sur le serveur et rétablit la disposition des volets. Elle laisse les brouillons dans **Projets**. Si un fichier manque, Zed indique son chemin. Si aucun fichier ne peut être relu, le projet actuel reste ouvert.

Zed retient jusqu’à 12 chemins par profil et 16 sessions dans les réglages de l’app. Fermer le dernier onglet SSH supprime cette reprise. Retirer un serveur enregistré efface aussi sa disposition. Pour **Ce Mac**, relancer le serveur de jumelage sur le même dossier. Un serveur classique doit garder son identité SSH et le même chemin résolu.

Le client SSH édite les fichiers distants via SFTP. Le profil jumelé Ce Mac propose aussi Git et la navigation par serveur de langage. Le sous-système facultatif de tâches requiert une confirmation sur le Mac. Les connexions SSH ne proposent aucun shell interactif. Il refuse les noms distants contenant le caractère de remplacement Unicode (U+FFFD), même si ce caractère fait partie du nom d’origine. Ce caractère peut aussi signaler une erreur de décodage.

**SSH → Ajouter un serveur** accepte `utilisateur@hote:22/chemin` ou `ssh://utilisateur@hote`. Sans chemin, la session ouvre le répertoire par défaut du serveur SFTP. En saisie manuelle, le nom d’utilisateur et le chemin ne peuvent contenir ni `%` ni caractères nécessitant un encodage dans l’URL, comme les espaces ou les lettres accentuées. Les caractères de contrôle, les segments `.` et `..`, les barres obliques doubles dans le chemin et les barres obliques inverses sont refusés. Pour ouvrir `/Projets/Été 2026`, saisir par exemple `bob@mac/Projets`, puis choisir **Été 2026** dans **Fichiers**. L’import depuis Zed sur Mac accepte aussi ce chemin complet.

Pour un serveur classique, utiliser **Copier la clé publique** pour autoriser la clé Ed25519 de l’installation sur le compte distant. La clé privée est générée dans le trousseau de l’application. Comparer l’empreinte affichée à celle communiquée par l’administrateur avant d’accepter une première connexion. Un changement d’empreinte bloque la connexion.

Le lanceur du simulateur principal importe les hôtes littéraux de `~/.ssh/config` et les entrées simples de `ssh_connections` dans `~/.config/zed/settings.json`. Le script lit les noms, utilisateurs, ports et chemins. Il ignore les clés, les jokers, Include, ProxyJump, les commandes et les règles Match. Un utilisateur omis prend le nom du compte Mac. Utiliser `IMPORT_HOSTS=0 ./run.sh` pour ignorer l’import et conserver la liste existante. Sur un appareil physique, saisir les profils dans l’application. La synchronisation automatique des profils avec le Mac reste à faire.

Le client ouvre une connexion SSH par opération et utilise SFTP. Il relit le fichier avant de remplacer sa version distante via l’extension de renommage POSIX. Si le serveur refuse cette extension, l’enregistrement échoue. En cas de conflit, enregistrer une copie. La comparaison et le renommage ne constituent pas une transaction distribuée. Un changement concurrent reste possible entre les deux. L’authentification par mot de passe, les bastions et les agents SSH restent à intégrer.

### Essai avec ce Mac

Si le serveur d’essai tournait déjà avant la mise à jour, l’arrêter avec Ctrl+C puis relancer `./mac-ssh.sh` depuis le dossier mis à jour. **Ce Mac** exige désormais que le serveur vérifie l’identité du dossier parent de chaque fichier et conserve les attributs étendus. Cette exigence ne concerne pas les serveurs SFTP classiques.

Depuis ce dossier, exécuter `./mac-ssh.sh` après le premier lancement de Zed. Laisser le processus actif et ouvrir **SSH → Ce Mac**. Si le panneau SSH était déjà ouvert, le fermer puis le rouvrir pour afficher le nouveau profil. Le serveur de fichiers limite les accès à `mac-project/`, initialisé avec une copie de la crate `clock`. Les fichiers restent disponibles après la fermeture. Le serveur écoute sur la boucle locale du Mac avec un port dynamique et une clé hôte éphémère. Le simulateur partage cette boucle locale. Le service SSH de macOS reste inchangé. Avec `--tasks`, les programmes explicitement approuvés sur le Mac s’exécutent en dehors des restrictions du serveur de fichiers.

La session expire après une heure ou s’arrête avec Ctrl+C. Relancer `./mac-ssh.sh`. Si le projet **Ce Mac** est encore ouvert, toucher à nouveau **Enregistrer** ou **Enregistrer sous…** sans fermer les onglets modifiés. Zed vérifie le nouveau jumelage et contrôle toujours les conflits à l’enregistrement. Si le projet est fermé, ouvrir **SSH → Ce Mac** avec le nouveau profil.

Un téléphone physique nécessite un serveur SFTP accessible sur le réseau. Le serveur local d’essai reste inaccessible depuis le téléphone.

## Construction

Environnement utilisé sur Apple Silicon avec Xcode 27.2, outils Metal, runtime iOS 27.1 pour iPhone Duo, Git prenant en charge `clone --revision` ainsi que Node.js 20.19.0 ou ultérieur, npm et uv. Le script installe dans le dossier du projet Rust 1.100.0 et les outils Python nécessaires. Depuis une extraction neuve de l’archive source, utiliser les commandes suivantes.

```bash
./setup.sh
./run.sh
./device.sh
./test-icon.sh
./qa.sh
```

L’icône iOS reprend [l’icône de Zed sur macOS](zed/crates/zed/resources/app-icon@2x.png). `package.sh` extrait la tuile opaque de cette image, sans la marge transparente ni l’ombre propres à macOS, puis la place dans un catalogue d’icônes compilé par Xcode pour le simulateur et pour iPhoneOS. iOS applique ensuite son propre arrondi. `test-icon.sh` compare les deux rendus de 120 pixels à la tuile macOS mise à la même taille. Avec une capture de l’écran d’accueil, il compare aussi l’icône affichée par le Duo. Le contour du Z doit coïncider à un pixel près et l’écart moyen des couleurs rester sous 3 % pour les rendus et 5 % pour la capture.

Pour contrôler une archive, lancer `./test-archive-icon.sh chemin/vers/Zed-Duo-sim.zip controles-icone` avec un dossier de sortie neuf. Le script extrait le ZIP, vérifie la signature locale, crée un Duo temporaire et compare l’icône affichée à celle de macOS en modes clair et sombre. Il conserve les captures et les mesures dans le dossier indiqué puis supprime son simulateur. Le test utilise directement la ressource du ZIP. Il suppose un Duo plié en portrait avec Zed sur la première case.

Pour vérifier l’icône réellement installée, utiliser une capture native du Duo en apparence standard. Le contrôle reconnaît les grilles du Duo plié (1 398 × 2 034), déplié en portrait (2 007 × 2 853) ou déplié en paysage (2 853 × 2 007). Sur un simulateur neuf avec Zed en première case de la deuxième page, lancer `./test-icon.sh accueil.png`. Pour une autre case, ajouter les coordonnées du coin supérieur gauche de la tuile, en pixels. Le contrôle compare le dessin affiché au rendu compilé et mesure les quatre marges. La capture attendue contient un symbole de 174 × 174 pixels centré dans la tuile de 180 × 180 pixels avec 3 pixels de marge par côté. Le contrôle vérifie séparément le dégagement dans chaque coin arrondi. Le [comparatif](revue/icone/index.html) montre les captures du Duo plié et déplié en clair et en sombre.

`setup.sh` clone la révision épinglée et applique `zed-ios.patch` au clone neuf. Si cette étape échoue, corriger le patch et relancer le script sur le clone propre à la révision épinglée. Le profil Cargo `release-fast` utilise le niveau d’optimisation 2 et retire les symboles. Les artefacts ARM64 visent iOS 17 au minimum.

| Artefact local | Usage |
| --- | --- |
| `build/Zed.app` | Simulateur, signature locale ad hoc |
| `build/iphoneos/Zed.app` | Appareil physique, avant signature de développement |
| `build/Zed-Duo-Development.ipa` | Archive locale signée avec le profil de développement du Mac |

Pour recréer l’IPA sur le Mac autorisé, utiliser `uv run --managed-python sign-development.py` après `./device.sh`. Le script cherche un unique certificat avec profil iOS compatible, signe une copie dans un dossier temporaire, puis vérifie la signature, les droits et le profil après extraction. Aucune soumission à Apple. L’IPA contient un profil personnel avec les identifiants des appareils enregistrés. Le conserver privé. L’archive source ne contient ni certificat, ni profil, ni IPA, ni configuration de serveur personnelle.

## Vérification et limites

Sur le Duo de test en portrait, `./data-preview-test.sh dessin.png tableau.png` teste les aperçus SVG et les données tabulaires en local et via SSH. Lancer `./image-test.sh` pour contrôler l’ouverture locale et SSH, le zoom, les gestes et le retour à l’éditeur. Pour conserver les deux captures, passer deux chemins en arguments, par exemple `./image-test.sh ajustee.png taille-reelle.png`. Le contrôle compare les pixels visibles dans les deux vues. `./markdown-test.sh` vérifie séparément les aperçus du texte.

Sur le Duo de test configuré, lancer `./entry-rename-test.sh` pour contrôler les renommages, déplacements et copies de fichiers et dossiers sur le stockage local, via **Ce Mac** et via un profil SFTP manuel. Le test utilise des projets temporaires et le réseau local de la machine.

Après la création du Duo de test par `./qa.sh`, lancer `./remote-resume-test.sh` pour contrôler la reprise SSH et les projets récents sur dix-huit lancements successifs de l’app. Le test utilise des projets temporaires et des serveurs sur la boucle locale. Il accepte deux chemins de capture PNG facultatifs pour les panneaux SSH et Projets récents. Lancer séparément `./recovery-test.sh` pour la reprise locale et les brouillons.

Avant de relancer `./run.sh`, enregistrer les modifications sur le Duo principal. Le script réinstalle et redémarre l’application. Les scripts `./qa.sh` et `./market-test.sh` créent un Duo QA distinct au besoin. Pour rejouer les contrôles locaux sans serveur SSH, utiliser `./smoke.sh`. Il exige un Duo QA déjà configuré dans `qa.id` et ne relance Zed que sur ce simulateur.

Pour exécuter aussi le parcours HTTPS dans le simulateur, lancer `uv run --managed-python --python .venv/bin/python python test_git_sync.py`. Ce lanceur encapsule `./qa.sh` avec un serveur Git limité à la boucle locale et des dépôts nus temporaires. Son certificat éphémère reste limité au test sur 127.0.0.1. Le scénario clone un dépôt privé, vérifie la branche et le contenu du fichier ouvert, crée un distant, publie un commit de test, simule une modification extérieure puis vérifie la récupération et l’avance rapide. Ce lanceur démarre également un serveur Chat Completions local pour contrôler l’arrêt, la fermeture de la connexion, la reprise et le refus d’un diff incomplet. Les tests Mac de `test_git_sync.py` et `test_agent_stream.py` font aussi partie de `./qa.sh`. Pour comparer séparément les clones du moteur Rust aux résultats de Git, lancer `uv run --managed-python --python .venv/bin/python python test_git_sync.py --clone` après avoir chargé `env.sh`.

`./qa.sh` utilise un second Duo, une identité de test séparée et une copie de travail temporaire sous `logs/qa-project-*/`. Le test ouvre une fenêtre, construit les commandes, charge les dix grammaires, vérifie les sélections UTF-16, annule et rétablit une modification. Il crée des dossiers et fichiers locaux et distants, vérifie l’écriture et la relecture Unicode, la copie, les doublons, les conflits et le refus d’une mauvaise empreinte. Le test tactile indexe et retire un bloc dans un dépôt jetable. Le test du Mac jumelé traite deux blocs sur un même chemin Unicode par SSH. Les tests de `test_git_hunks.py` comparent l’index et le commit au Git du Mac dans des dépôts temporaires. Les tests Python couvrent l’import, le confinement des fichiers, le refus des commandes et une clé non autorisée. [Résultats de la dernière exécution](logs/verification.txt)

Le port reste partiel. La cible de bureau complète rencontre des dépendances incompatibles avec iOS, notamment pour la capture d’écran, la corbeille et les rapports de plantage. Le client de fichiers SSH ne lance pas le [serveur de développement distant Zed](https://zed.dev/docs/remote-development). La parité Git et Agent, les services de langage génériques, la complétion sémantique, le débogueur, les autres extensions exécutables, la collaboration, le terminal et l’exécution de projets restent à compléter.

Pour inclure le modèle local dans le contrôle du simulateur, lancer `./agent-local.sh`, puis dans un autre terminal `SIMCTL_CHILD_ZED_IOS_MODEL_PORT=18517 ./qa.sh`. La suite sans modèle teste les propositions sur un et deux fichiers synthétiques, le refus des propositions périmées, la sélection tactile des blocs et l’annulation. Le modèle local ajoute une question et deux demandes de modification dont une sur deux fichiers. Les deux modes vérifient Git local et Git sur le Mac jumelé dans des dépôts temporaires.

Le test automatisé sur simulateur vérifie les [commandes du clavier externe](#enregistrer-et-annuler) via UIKit, y compris l’annulation et le rétablissement après une sauvegarde et le changement d’onglet. Un essai distinct dans Device Hub avec la disposition QWERTY américaine a confirmé **⌘S**, **⌘Z** et **⇧⌘Z** dans l’éditeur, ainsi que le contenu du fichier à la réouverture. Le fonctionnement avec un clavier physique reste à vérifier.

Le test de palette passe par UIKit pour la navigation, la validation et Échap. Les autres raccourcis du bureau restent à vérifier ou à porter. Pour les tests de référence du bureau, exécuter `./test-editor.sh`. Le script place provisoirement le binaire de test hors du dépôt des scripts pour que Zed trouve les polices dans les sources du bureau. Utiliser les boutons pour fermer les menus et valider les formulaires. La validation sur appareil physique, les gestes complexes, le clavier logiciel en conditions réelles et la distribution App Store restent à faire.
