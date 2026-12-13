# Zed sur iPhone Duo

Ce port iOS indépendant utilise le composant Rust `editor::Editor`, les buffers, les commandes, les grammaires et le rendu GPUI de [Zed 07bdb60](https://github.com/zed-industries/zed/tree/07bdb60c87f89c437caf2064da241397e8ed1c3a). Le point d’entrée iOS et les panneaux pour le Duo vivent dans [crates/zed_ios](zed/crates/zed_ios). Les sources restent sur la branche locale `ios/duo`.

[Déplié en paysage](captures/duo-ouvert-paysage.png) · [Déplié en portrait](captures/duo-ouvert-portrait.png) · [Plié en paysage](captures/duo-plie-paysage.png) · [Plié en portrait](captures/duo-plie-portrait.png)

## Utilisation

Dans Device Hub, sélectionner **Zed – iPhone Duo** puis **Zed**. L'ancienne application Zed Lab conserve ses données dans un autre conteneur. Le projet local `clock` présent sur ce simulateur contient une copie des sources de la crate de Zed. Une installation neuve démarre avec la liste de projets vide.

- **Projets → Nouveau projet** crée un dossier dans Documents. Sur iOS, les projets sont accessibles dans Fichiers sous Sur mon iPhone → Zed. Utiliser **+** et l’icône du dossier pour créer des fichiers et des sous-dossiers.
- **Fichiers** affiche le dossier courant. La flèche remonte d’un niveau. Un point marque les onglets modifiés. Enregistrer avant de quitter. Une relance restaure jusqu’à douze onglets du dernier projet local à partir des fichiers enregistrés. Les modifications en mémoire sont perdues si iOS termine l’application.
- Le [menu du fichier](captures/duo-menu.png) porte le nom du langage actif, par exemple **HTML ⌄** ou **Rust ⌄**. Il donne accès au chemin, à **Enregistrer sous…**, aux outils de langage disponibles et à **Annuler** et **Rétablir** quand le clavier est fermé. Le menu s’ouvre par-dessus le code. Toucher en dehors du menu pour le refermer.
- **Actions** regroupe la sélection, les opérations sur les lignes, les commentaires, l’indentation et le pliage. Toucher la loupe du panneau **Actions** pour filtrer les noms sans tenir compte des majuscules ni des accents. Le filtre inclut aussi **Enregistrer**, **Enregistrer sous…**, **Annuler**, **Rétablir** et les outils HTML disponibles. Retour masque le clavier. Toucher un résultat pour l’exécuter ou **Fermer** pour quitter le filtre. **Ajouter l’occurrence suivante** conserve la sélection et en ajoute une autre. Sur mobile, **Tout replier** refuse les documents de plus de 512 lignes ou dont le nombre de lignes multiplié par la taille du texte en UTF-8 dépasse 4 Mio.
- **Chercher** compte les occurrences dans le fichier actif. Toucher ‹ ou › pour passer au résultat précédent ou suivant, avec retour à l’autre bout du fichier. Le compteur indique le rang du résultat souligné et le total. Si **Actions** masque la recherche, rouvrir **Chercher** dans le même onglet pour reprendre la saisie et la sélection. Quand le clavier logiciel apparaît, le bandeau de saisie affiche annulation, rétablissement, tabulation, ponctuation et fermeture du clavier.
- **Projets, Fichiers, Extensions, SSH et Actions** se partagent une seule barre. Elle suit la bande libre à droite, à gauche ou en haut. Quand la place manque, le menu ☰ ouvre la navigation. Avec au moins 650 points de largeur utile, toucher un bouton ouvre son panneau à côté du code. Toucher le bouton actif le referme. Sur un écran étroit, le panneau remplace le code et **Éditeur** y ramène. **Chercher** et **Enregistrer** restent dans l’en-tête du document. La hauteur du clavier suit le guide UIKit. Si le clavier laisse moins de 290 points de hauteur, le nom du fichier remplace temporairement les onglets.
- La coloration comprend Rust, Python, C, Go, TypeScript, TSX, JavaScript, YAML, JSON et CSS. L’extension HTML ajoute la coloration des fichiers .html, .htm et .shtml. Les autres fichiers s’ouvrent en texte.

### Enregistrer et annuler

- **Enregistrer** — Toucher la flèche bleue dans l’en-tête du document. Avant de quitter, vérifier que la coche apparaît et que le point de l’onglet disparaît.
- **Annuler ou rétablir** — Clavier fermé, toucher le nom du langage (par exemple **HTML ⌄**), puis **Annuler** ou **Rétablir**. Clavier ouvert, utiliser les flèches du bandeau de saisie.
- **Clavier externe** — Dans le document actif, **⌘S** enregistre, **⌘Z** annule et **⇧⌘Z** rétablit. Le document doit être visible et avoir le focus. Fermer les menus, les formulaires (y compris **Chercher**) et les dialogues avant d’utiliser ces raccourcis. Sur un Duo plié, revenir à **Éditeur** si un panneau masque le document.

Ces commandes UIKit suivent les mêmes règles que les boutons. Après **⌘S**, attendre la coche et la disparition du point avant de quitter. Une modification faite pendant le transfert reste à enregistrer.

### Limites des fichiers

Les projets locaux et SFTP acceptent les fichiers texte UTF-8 de 2 Mio au maximum, sans octet nul. Au-delà de **512 entrées** dans un dossier, Zed refuse d’en afficher le contenu. Les entrées masquées ou non prises en charge comptent dans cette limite.

Les fichiers locaux et SFTP sans droit d’écriture pour leur propriétaire s’ouvrent en lecture seule. Utiliser **Enregistrer sous…** et choisir un nouveau nom pour modifier une copie. Si le droit d’écriture est retiré pendant l’édition, la même commande permet de conserver les modifications.

Dans les projets locaux et sur **Ce Mac**, Zed conserve les attributs étendus, notamment les étiquettes du Finder. Si leur copie ne peut pas être vérifiée, si leur taille totale dépasse 2 Mio ou si des droits spéciaux empêchent un remplacement sûr, utiliser **Enregistrer sous…** pour créer une copie du texte. Les autres serveurs SFTP ne garantissent pas la conservation de ces attributs.

Si un fichier local ou SFTP mélange plusieurs types de fins de ligne (LF, CRLF ou CR), Zed conserve les octets d’origine tant que le texte reste inchangé. Après modification, **Enregistrer** refuse de remplacer l’original. Utiliser **Enregistrer sous…** et choisir un nouveau nom pour créer une copie avec des fins de ligne LF.

Chaque nom de fichier ou de dossier est limité à **200 octets en UTF-8**. Zed masque les entrées dont le nom dépasse cette limite ou contient `/`, `\` ou un caractère de contrôle. Il refuse aussi de les créer. Un nom de projet local ne peut pas commencer par un point.

Zed réserve `.DS_Store` et les noms formés de `.zed-` suivi d’un UUID de version 4, sans distinction de casse. Il masque ces entrées et refuse de les créer. Un nom comme `.zed-notes` reste utilisable.

## Extensions

[Autocomplétion sur le Duo](captures/duo-auto.png) · [Résultats du test](logs/marketplace.txt)

**Extensions** interroge le [catalogue officiel de Zed](https://zed.dev/extensions). La liste initiale comprend les thèmes et HTML. La loupe envoie la recherche à l’API Zed. Utiliser **Installer**, puis déplier le nom de l’extension pour choisir une variante ou désinstaller. **One Dark** restaure le thème initial. Les couleurs du code et du fond de l’éditeur suivent le thème. Les panneaux mobiles gardent leurs propres couleurs.

### HTML 0.3.2

Installer [HTML](https://zed.dev/extensions/html) et ouvrir un fichier .html, .htm ou .shtml. La coloration emploie la grammaire Tree-sitter fournie avec le port et les requêtes de l’extension. Ouvrir **HTML ⌄** en haut à droite. Les trois commandes analysent le document sur l’appareil.

- **Compléter** suggère des balises, attributs et fermetures à la position du curseur. Après `<`, les suggestions apparaissent automatiquement dans les fichiers de 64 Kio ou moins. Toucher une proposition pour l’insérer.
- **Vérifier** recherche certaines erreurs de syntaxe et balises non fermées. Toucher un diagnostic pour aller à la ligne indiquée. Cette vérification ne couvre pas toute la norme HTML.
- **Formater** reformate le document entier avec une indentation de deux espaces. Le changement est annulable. Utiliser **Enregistrer** pour l’écrire sur disque.

Les trois commandes manuelles sont limitées à **512 Kio** de texte UTF-8. Même sous ce seuil, Zed peut refuser un document trop complexe, par exemple si l’analyse dépasse 128 niveaux d’imbrication. Le résultat du formatage est limité à 2 Mio.

**Formater** conserve le contenu des balises `<style>` et `<script>`, quelle que soit sa longueur. Il préserve aussi le texte des balises `<title>`, `<textarea>` et `<pre>`. Le reste du HTML peut toujours être reformaté dans les limites ci-dessus.

Le port vérifie les empreintes SHA-256 de l’archive et du composant. Il interprète le module de cette version avec wasmi pour initialiser l’extension et déterminer la commande et les options du serveur. Un adaptateur appelle localement vscode-html-languageservice et parse5 dans JavaScriptCore. Aucun processus Node n’est lancé sur iOS. L’adaptateur couvre cette version de HTML uniquement. Les autres modules WebAssembly et les versions futures requièrent un portage ou une validation.

Les archives sont conservées dans le dossier privé de l’app pour les relances hors ligne. Hors HTML, seules les extensions de thèmes JSON compatibles sont admises. Chaque archive est limitée à 4 Mio compressés, 12 Mio décompressés et 64 fichiers ordinaires. Le manifeste `extension.toml` est limité à 64 Kio. Zed accepte jusqu’à 32 extensions installées et 512 variantes de thèmes au total, avec un maximum de 128 variantes par extension. Les mises à jour automatiques restent à intégrer.

Dans chaque variante de thème, un tableau ou un objet JSON peut contenir au maximum **1 024 entrées**. Toutes les variantes d’une même extension partagent un budget de 2 Mio pour les styles. Zed compte 64 octets par entrée, auxquels s’ajoute la taille en UTF-8 des clés et des chaînes de caractères. Une petite archive peut donc dépasser ce budget.

Pour reproduire le test connecté, exécuter `./market-test.sh` après `./run.sh`. Le script utilise uniquement le Duo QA. Il installe Catppuccin, Tokyo Night et HTML, applique les thèmes, vérifie le module HTML et les commandes locales. Il relance l’application, désinstalle ces trois extensions puis les réinstalle et contrôle la restauration.

## Serveurs SSH

Le client SSH sert uniquement à éditer des fichiers distants via SFTP. Il ne fournit ni terminal ni exécution de commandes sur le serveur. Il refuse les noms distants contenant le caractère de remplacement Unicode (U+FFFD), même si ce caractère fait partie du nom d’origine. Ce caractère peut aussi signaler une erreur de décodage.

**SSH → Ajouter un serveur** accepte `utilisateur@hote:22/chemin` ou `ssh://utilisateur@hote`. Sans chemin, la session ouvre le répertoire par défaut du serveur SFTP. En saisie manuelle, le nom d’utilisateur et le chemin ne peuvent contenir ni `%` ni caractères nécessitant un encodage dans l’URL, comme les espaces ou les lettres accentuées. Les caractères de contrôle, les segments `.` et `..`, les barres obliques doubles dans le chemin et les barres obliques inverses sont refusés. Pour ouvrir `/Projets/Été 2026`, saisir par exemple `bob@mac/Projets`, puis choisir **Été 2026** dans **Fichiers**. L’import depuis Zed sur Mac accepte aussi ce chemin complet.

Pour un serveur classique, utiliser **Copier la clé publique** pour autoriser la clé Ed25519 de l’installation sur le compte distant. La clé privée est générée dans le trousseau de l’application. Comparer l’empreinte affichée à celle communiquée par l’administrateur avant d’accepter une première connexion. Un changement d’empreinte bloque la connexion.

Le lanceur du simulateur principal importe les hôtes littéraux de `~/.ssh/config` et les entrées simples de `ssh_connections` dans `~/.config/zed/settings.json`. Le script lit les noms, utilisateurs, ports et chemins. Il ignore les clés, les jokers, Include, ProxyJump, les commandes et les règles Match. Un utilisateur omis prend le nom du compte Mac. Utiliser `IMPORT_HOSTS=0 ./run.sh` pour ignorer l’import et conserver la liste existante. Sur un appareil physique, saisir les profils dans l’application. La synchronisation automatique des profils avec le Mac reste à faire.

Le client ouvre une connexion SSH par opération et utilise SFTP. Il relit le fichier avant de remplacer sa version distante via l’extension de renommage POSIX. Si le serveur refuse cette extension, l’enregistrement échoue. En cas de conflit, enregistrer une copie. La comparaison et le renommage ne constituent pas une transaction distribuée. Un changement concurrent reste possible entre les deux. L’authentification par mot de passe, les bastions et les agents SSH restent à intégrer.

### Essai avec ce Mac

Si le serveur d’essai tournait déjà avant la mise à jour, l’arrêter avec Ctrl+C puis relancer `./mac-ssh.sh` depuis le dossier mis à jour. **Ce Mac** exige désormais que le serveur vérifie l’identité du dossier parent de chaque fichier et conserve les attributs étendus. Cette exigence ne concerne pas les serveurs SFTP classiques.

Depuis ce dossier, exécuter `./mac-ssh.sh` après le premier lancement de Zed. Laisser le processus actif et ouvrir **SSH → Ce Mac**. Si le panneau SSH était déjà ouvert, le fermer puis le rouvrir pour afficher le nouveau profil. Le serveur ne donne accès qu’à `mac-project/`, initialisé avec une copie de la crate `clock`. Les fichiers restent disponibles après la fermeture. Le serveur écoute sur la boucle locale du Mac avec un port dynamique et une clé hôte éphémère. Le simulateur partage cette boucle locale. Il n’y a ni shell, ni modification du service SSH de macOS.

La session expire après une heure ou s’arrête avec Ctrl+C. Relancer `./mac-ssh.sh`. Si le projet **Ce Mac** est encore ouvert, toucher à nouveau **Enregistrer** ou **Enregistrer sous…** sans fermer les onglets modifiés. Zed vérifie le nouveau jumelage et contrôle toujours les conflits à l’enregistrement. Si le projet est fermé, ouvrir **SSH → Ce Mac** avec le nouveau profil.

Un téléphone physique nécessite un serveur SFTP accessible sur le réseau. Le serveur local d’essai reste inaccessible depuis le téléphone.

## Construction

Environnement utilisé sur Apple Silicon avec Xcode 27.2, outils Metal, runtime iOS 27.1 pour iPhone Duo, Git prenant en charge `clone --revision` ainsi que Node.js 20.19.0 ou ultérieur, npm et uv. Le script installe dans le dossier du projet Rust 1.100.0 et les outils Python nécessaires. Depuis une extraction neuve de l’archive source, utiliser les commandes suivantes.

```bash
./setup.sh
./run.sh
./device.sh
./qa.sh
```

`setup.sh` clone la révision épinglée et applique `zed-ios.patch` au clone neuf. Si cette étape échoue, corriger le patch et relancer le script sur le clone propre à la révision épinglée. Le profil Cargo `release-fast` utilise le niveau d’optimisation 2 et retire les symboles. Les artefacts ARM64 visent iOS 17 au minimum.

| Artefact local | Usage |
| --- | --- |
| `build/Zed.app` | Simulateur, signature locale ad hoc |
| `build/iphoneos/Zed.app` | Appareil physique, avant signature de développement |
| `build/Zed-Duo-Development.ipa` | Archive locale signée avec le profil de développement du Mac |

Pour recréer l’IPA sur le Mac autorisé, utiliser `uv run --managed-python sign-development.py` après `./device.sh`. Le script cherche un unique certificat avec profil iOS compatible, signe une copie dans un dossier temporaire, puis vérifie la signature, les droits et le profil après extraction. Aucune soumission à Apple. L’IPA contient un profil personnel avec les identifiants des appareils enregistrés. Le conserver privé. L’archive source ne contient ni certificat, ni profil, ni IPA, ni configuration de serveur personnelle.

## Vérification et limites

Avant de relancer `./run.sh`, enregistrer les modifications sur le Duo principal. Le script réinstalle et redémarre l’application. Les scripts `./qa.sh` et `./market-test.sh` créent un Duo QA distinct au besoin. Pour rejouer les contrôles locaux sans serveur SSH, utiliser `./smoke.sh`. Il exige un Duo QA déjà configuré dans `qa.id` et ne relance Zed que sur ce simulateur.

`./qa.sh` utilise un second Duo, une identité de test séparée et une copie de travail temporaire sous `logs/qa-project-*/`. Le test ouvre une fenêtre, construit les commandes, charge les dix grammaires, vérifie les sélections UTF-16, annule et rétablit une modification. Il crée des dossiers et fichiers locaux et distants, vérifie l’écriture et la relecture Unicode, la copie, les doublons, les conflits et le refus d’une mauvaise empreinte. Les tests Python couvrent l’import, le confinement des fichiers, le refus des commandes et une clé non autorisée. [Résultats de la dernière exécution](logs/verification.txt)

Le port reste partiel. La cible de bureau complète rencontre des dépendances incompatibles avec iOS, notamment pour la capture d’écran, la corbeille et les rapports de plantage. Le client de fichiers SSH ne lance pas le [serveur de développement distant Zed](https://zed.dev/docs/remote-development). Git intégré, services de langage génériques et complétion sémantique, débogueur, autres extensions exécutables, agent IA, collaboration, terminal et exécution de projets restent à porter.

Le test automatisé sur simulateur vérifie les trois [commandes du clavier externe](#enregistrer-et-annuler) via UIKit, y compris l’annulation et le rétablissement après une sauvegarde et le changement d’onglet. Un essai distinct dans Device Hub avec la disposition QWERTY américaine a confirmé **⌘S**, **⌘Z** et **⇧⌘Z** dans l’éditeur, ainsi que le contenu du fichier à la réouverture. Le fonctionnement avec un clavier physique reste à vérifier.

Les autres raccourcis de Zed, dont Échap, ne sont pas pris en charge. Utiliser les boutons pour fermer les menus et valider les formulaires. La validation sur appareil physique, les gestes complexes, le clavier logiciel en conditions réelles et la distribution App Store restent à faire.
