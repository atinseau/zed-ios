# Ergonomie tactile et accessibilité de Zed sur iPhone Duo

Cette spécification traite les problèmes relevés par la revue tactile et d’accessibilité du 15 décembre 2026. Les captures, les cadres mesurés et les arbres d’accessibilité de cette revue sont dans `artefacts/captures/revue/`. Les numéros de capture cités ci-dessous renvoient à ce dossier.

Elle suit les règles de [AGENTS.md](../AGENTS.md). Chaque changement se fait dans le code de Zed ou de GPUI, à l’endroit où naît le comportement, sans contournement et sans changement visible pour les utilisateurs du bureau. Les lots vont du changement le moins invasif au plus invasif.

## 1. Constat

### 1.1 Configurations du Duo

| Posture | Orientation | Fenêtre (points) | Rayons des coins (points) | Barre système |
| --- | --- | --- | --- | --- |
| Plié | portrait | 466 × 678 | 8 côté charnière, 59 côté extérieur | verticale, à droite |
| Plié | paysage, dans les deux sens | 678 × 466 | 8 et 59, selon le sens | verticale, à droite |
| Partiellement ouvert | portrait | 669 × 951 | 55 | horizontale, en haut |
| Déplié | portrait | 669 × 951 | 55 | horizontale, en haut |
| Déplié | paysage | 951 × 669 | 55 | verticale, à droite |

iOS n’affiche la barre verticale que dans certaines postures. Sans elle, la barre d’état reprend sa place horizontale en haut de l’écran.

### 1.2 Problèmes

| N° | Problème | Configurations | Preuves | Cause |
| --- | --- | --- | --- | --- |
| P1 | Le bouton retour, la palette, l’ouverture rapide, le sélecteur d’onglets et le menu « … » disparaissent. Les réglages ne se ferment que par le glissement depuis le bord gauche, que rien ne signale. | Déplié portrait, partiellement ouvert | 50, 60, 62, 63, `arbre-accessibilite-partiel.txt` | `gpui_platform_ios` cache la barre de navigation quand la fenêtre n’a pas de barre verticale (`setNavigationBarHidden` dans `ios/window.rs`). |
| P2 | VoiceOver ne voit que les cinq boutons natifs. L’éditeur apparaît comme une zone de texte de 1 × 1 point à l’origine. | Toutes | `arbre-accessibilite-deplie-paysage.txt` | `gpui_platform_ios` n’implémente ni `a11y_init` ni `a11y_tree_update`, que macOS, Linux et Windows relient à AccessKit. |
| P3 | L’appui long n’ouvre aucun menu dans les panneaux de projet, Git, structure et terminal. On ne peut ni créer, ni renommer, ni supprimer un fichier au toucher. | Toutes | 23 | Ces panneaux écoutent `MouseButton::Right`. Seuls `ui::right_click_menu` et l’éditeur traitent `LongPressEvent`. |
| P4 | Les cibles tactiles mesurent 16 points (croix d’onglet), 22 points (flèches, `+`, scinder, agrandir, barre d’état) ou 32 points (rail). Apple recommande 44 points. | Toutes | mesures XCUITest et captures | Tailles prévues pour une souris. |
| P5 | Les coins arrondis rognent le premier et le dernier bouton de la barre d’état, et le début du titre de la fenêtre. Le bouton de la liste des fils a 63 à 70 % de sa cible hors de l’écran. | Déplié, partiellement ouvert, plié paysage | 09, 41 | La barre d’état descend jusqu’au bas de l’écran, et Zed n’utilise pas `WindowInsets::corner_radii`. |
| P6 | Le clavier logiciel recouvrirait le champ de l’Agent, le dock du bas et la barre d’état. | Toutes (relevé dans le code) | 66 | Zed ne lit ni `WindowInsets::ime` ni `Window::fully_visible_bounds`. |
| P7 | Onglets. Rien n’indique les onglets qui débordent, l’onglet actif se distingue mal et le volet actif pas du tout. On ne peut pas glisser un onglet ni le séparateur entre deux volets. `+`, scinder et agrandir disparaissent dès que le volet perd le focus. Le sélecteur n’affiche la croix que sur la ligne présélectionnée et montre l’onglet présélectionné avant tout choix. | Toutes | 03, 08, 10, 11, 15, 17, 18 | Affichages prévus pour le survol et le focus clavier. `on_drag` ne répond qu’à la souris. |
| P8 | Le rail des boutons de panneaux défile sans l’indiquer. Le bouton du panneau de projet est caché en déplié paysage, et quatre boutons sur sept en plié paysage. | Déplié paysage, plié | 03, 21, 40, 42 | Défilement sans indicateur. |
| P9 | Les menus de Zed passent sous la barre verticale native. | Plié portrait | 31 | `anchored` se limite aux bords de la fenêtre et ignore la marge de sécurité. |
| P10 | Après un pliage, deux volets scindés gardent chacun environ 187 points. La liste des fils laisse 294 points à l’éditeur en plié paysage. Un panneau fermé par le pliage ne revient pas en déplié portrait. | Plié, déplié portrait | 30, 41, 68, 69 | Le minimum du centre ne s’applique ni aux volets ni à la liste des fils. En déplié portrait, le panneau de projet ne tient pas à côté de 60 colonnes. |
| P11 | Zed ignore la taille du texte d’iOS et le réglage « Augmenter le contraste ». Avec le thème clair, les numéros de ligne sont à 1,98:1 et les commentaires à 2,19:1. | Toutes | 61 | GPUI ne transmet pas ces préférences. Les couleurs viennent du thème par défaut, commun au bureau. |
| P12 | Le terminal d’un projet local échoue avec « Failed to spawn terminal… pw not found ». Les menus affichent des raccourcis qu’aucun clavier matériel ne peut encore déclencher. | Toutes | 64 | Un projet local sur iOS ne peut pas lancer de processus. `gpui_platform_ios` ne transmet aucun événement de touche. |

## 2. Principes

1. **Corriger là où le défaut naît.** Un manque de GPUI se corrige dans `gpui/`, sur la branche `ios/native-views`, avec ses tests et une entrée dans `gpui/RELEASE_NOTES.md`. Une adaptation de Zed se fait dans la crate qui possède le comportement.
2. **Le bureau ne change pas.** Chaque adaptation dépend d’une information que le bureau ne fournit pas, ou d’un réglage dont la valeur iOS est dans le bloc `"ios"` de `assets/settings/default.json`. Ces informations sont la marge de sécurité, les rayons des coins, les éléments de barre, la place du clavier logiciel et le type de pointeur. Chaque lot précise son effet sur le bureau.
3. **Le tactile se détecte par le pointeur.** GPUI indique si le pointeur principal d’une fenêtre est grossier, au sens de la requête média CSS `pointer: coarse`. Les crates partagées de Zed s’adaptent au toucher par cette information, jamais par `cfg(target_os = "ios")`. Un écran tactile sous Windows ou Linux, ou un téléphone dans la version web, pourra la fournir plus tard.
4. **Le natif d’abord.** Les boutons de navigation et les menus restent des éléments natifs d’iOS, comme demandé pour le bouton retour. Zed ne dessine que ce qu’iOS ne propose pas.
5. **Vérifier partout.** Chaque lot arrive avec ses tests GPUI sur le Mac, puis une vérification dans le simulateur dans toutes les configurations du tableau 1.1, puis sur l’appareil.

## 3. Lots

### Lot 1. Réglages iOS existants

**Problèmes traités.** P7 (volet actif, aperçu du sélecteur).

**Changement.** Deux valeurs s’ajoutent au bloc `"ios"` de `assets/settings/default.json`, chacune avec un commentaire qui donne sa raison, comme les valeurs déjà présentes.

| Réglage | Valeur iOS | Raison |
| --- | --- | --- |
| `active_pane_modifiers.border_size` | `2.0` | Sans curseur de souris ni survol, seul un cadre montre le volet qui reçoit la saisie. |
| `tab_switcher.show_file_preview` | `false` | Sans touche de modification maintenue, l’aperçu montre un onglet que l’utilisateur n’a pas choisi. |

**Bureau.** Aucun effet, ces valeurs ne s’appliquent qu’à iOS.

**Tests.** `test_default_settings_ios_overrides` (`settings_store.rs`) vérifie ces deux valeurs pour iOS et leurs valeurs par défaut ailleurs.

### Lot 2. Coins arrondis

**Problèmes traités.** P5.

**Changement dans GPUI.** `WindowInsets` reçoit une méthode `rounded_corner_inset(corner, distance)`. Elle donne la distance au bord latéral à partir de laquelle une ligne horizontale située à `distance` du bord haut ou bas entre dans la partie visible de l’écran. Pour un rayon `r`, elle vaut `r − √(r² − (r − distance)²)` quand `distance < r`, et zéro sinon.

**Changement dans Zed.** La barre d’état (`workspace::status_bar`) et la barre de titre (`title_bar`) écartent leur contenu des coins. Chacune ajoute à sa marge gauche et à sa marge droite la valeur de `rounded_corner_inset` au milieu de sa hauteur, pour le coin qu’elle touche. Le centre de chaque bouton et l’essentiel de sa cible restent ainsi dans l’écran. La barre d’état continue de descendre derrière l’indicateur d’accueil, comme le prévoit `inset_by_safe_area`.

**Bureau.** GPUI ne donne pas de rayon sur le bureau, la marge ajoutée y est nulle.

**Tests.**
- GPUI teste `rounded_corner_inset` pour une distance nulle, inférieure au rayon et supérieure au rayon.
- `workspace` simule des rayons de 55 points sur une fenêtre de 951 × 669. Le premier bouton de la barre d’état commence alors à au moins 17 points du bord gauche. Sans rayon, il ne bouge pas.

### Lot 3. Menus dans la zone visible

**Problèmes traités.** P9.

**Changement dans GPUI.** L’élément `anchored` replace ce qu’il positionne dans `Window::fully_visible_bounds` au lieu des bords de la fenêtre. Cette zone exclut la marge de sécurité et le clavier logiciel. Les menus contextuels, les menus déroulants et les infobulles de Zed passent par cet élément.

**Bureau.** Sans marge ni clavier logiciel, `fully_visible_bounds` couvre toute la fenêtre. Rien ne change.

**Tests.** GPUI ancre un élément près du bord droit d’une fenêtre dont la marge droite fait 84 points, et vérifie qu’il s’arrête avant cette marge. Le même test sans marge garde la position actuelle.

### Lot 4. Clavier logiciel

**Problèmes traités.** P6.

**Changement dans Zed.** `inset_by_safe_area` (`workspace.rs`) ajoute en bas la hauteur du clavier logiciel, `WindowInsets::ime.bottom`, quand le clavier est affiché. Le centre, les docks et la barre d’état restent alors au-dessus du clavier. Sans clavier, le contenu continue de descendre derrière l’indicateur d’accueil. Les éditeurs gardent le curseur visible par leur défilement automatique quand leur hauteur change.

**Bureau.** `ime` est nul sur le bureau.

**Tests.** `workspace` simule un clavier de 300 points et vérifie que la barre d’état finit 300 points plus haut, puis revient à sa place quand le clavier disparaît. Le simulateur n’affiche pas le clavier logiciel avec Device Hub, la vérification se fait donc sur l’appareil.

### Lot 5. Barre de navigation native dans toutes les postures

**Problèmes traités.** P1, et la même absence sur les iPhone sans barre verticale.

**Changement dans GPUI.**
- `gpui_platform_ios` montre la barre de navigation dès qu’une fenêtre a des éléments de barre, avec ou sans barre verticale. Sans barre verticale, iOS la place en haut de la fenêtre, sous la barre d’état.
- Quand la barre est horizontale, la marge de sécurité lue par GPUI l’inclut, pour que le contenu de Zed commence sous elle. Quand elle est verticale, GPUI garde la marge de la `UIWindow`, comme aujourd’hui.
- `WindowInsets::bar_items` décrit les éléments dans les deux cas. Le changement de posture déclenche déjà une mise à jour des marges.

**Changement dans Zed.** Le rail sait déjà commencer après les éléments de barre quand il est vertical. Quand il est horizontal, en haut de la fenêtre, il occupe la bande que les éléments de barre laissent libre au-dessus d’eux, c’est-à-dire la rangée de la barre d’état.

**Bureau.** Aucun effet. Le code de GPUI est propre à iOS, et le rail n’existe qu’avec une marge de sécurité.

**Tests.** `workspace` simule une marge haute de 128 points avec des éléments de barre dans ses 50 derniers points. Les boutons du rail restent alors dans les 78 premiers points. Dans le simulateur, XCUITest trouve le bouton retour, les trois commandes et « More » dans les six configurations.

**Coût.** En déplié portrait et en ouverture partielle, la barre horizontale prend environ 50 points de hauteur sur 951. L’autre solution serait que Zed dessine lui-même ces commandes dans son rail quand iOS ne montre pas la barre. Elle est écartée, parce que les boutons ne seraient plus natifs et que les iPhone sans barre verticale resteraient sans bouton retour.

### Lot 6. Pointeur grossier

**Problèmes traités.** P4, P7 (boutons du volet, croix du sélecteur, débordement des onglets), P8.

**Changement dans GPUI.**
- `Window::primary_pointer_is_coarse` indique si le pointeur principal est grossier. `gpui_platform_ios` répond oui. `gpui_platform_web` lit la requête média `(pointer: coarse)`. macOS, Linux et Windows répondent non. La fenêtre de test permet de le régler.
- Un élément peut étendre la zone où il reçoit les touchers au-delà de ses bords, sans changer sa mise en page. La recherche de l’élément touché essaie d’abord les bords réels de tous les éléments. Elle ne regarde les zones étendues que si le point ne tombe dans aucun élément, et choisit alors l’élément dont le centre est le plus proche. Une zone étendue ne prend donc jamais un toucher à un voisin.

**Changement dans Zed.**
- **Cibles tactiles.** Avec un pointeur grossier, `ui::ButtonLike` étend sa zone de toucher pour atteindre 44 × 44 points. Cela couvre les croix d’onglet, les boutons de la barre d’onglets, de la barre d’état et du rail.
- **Actions révélées au survol.** Avec un pointeur grossier, `ui::ListItem` affiche en permanence ce qu’il réserve au survol (`end_slot_on_hover`). Le sélecteur d’onglets montre alors une croix sur chaque ligne, et les autres listes gagnent la même chose.
- **Boutons du volet.** Avec un pointeur grossier, `default_render_tab_bar_buttons` (`pane.rs`) affiche `+`, scinder et agrandir même quand le volet n’a pas le focus. Les onglets ne bougent plus quand le focus change.
- **Débordement.** Avec un pointeur grossier, la barre d’onglets et le rail montrent la barre de défilement de `ui` tant que leur contenu déborde. Le rail fait défiler le bouton du panneau actif jusqu’à le rendre visible.

**Bureau.** Le pointeur du bureau est fin. Aucun de ces affichages ne change.

**Tests.** Pour chaque usage, un test GPUI règle un pointeur grossier puis vérifie l’affichage, et un second vérifie qu’un pointeur fin garde l’affichage actuel. GPUI teste à part la recherche de l’élément touché avec des zones étendues qui se chevauchent.

### Lot 7. Appui long et clic secondaire

**Problèmes traités.** P3.

**Changement dans GPUI.** Quand un appui long commence sans qu’aucun élément ne le prenne, GPUI envoie un clic secondaire au point où le toucher a commencé, c’est-à-dire un `MouseDownEvent` puis un `MouseUpEvent` du bouton droit. C’est ce que font iPadOS et les navigateurs, qui ouvrent le menu contextuel sur un appui long. Les éléments qui traitent déjà l’appui long, comme `ui::right_click_menu` et l’éditeur, le prennent et ne reçoivent pas ce clic en plus.

**Effet dans Zed.** Les menus des panneaux de projet, Git, structure et terminal s’ouvrent à l’appui long sans changer leur code.

**Bureau.** Seuls `gpui_platform_ios` et `gpui_platform_web` produisent des appuis longs. macOS, Linux et Windows ne changent pas.

**Tests.** GPUI vérifie qu’un appui long ignoré produit un clic droit au point de départ, et qu’un appui long pris par un élément n’en produit pas. `project_panel` vérifie qu’un appui long sur une entrée ouvre son menu.

### Lot 8. Glisser au doigt

**Problèmes traités.** P7 (réorganiser les onglets, redimensionner les volets).

**Changement dans GPUI.**
- Un élément qui déclare `on_drag` peut être glissé au doigt. Un appui long suivi d’un déplacement commence le glisser, et le relâchement dépose. Le menu contextuel ouvert par cet appui long se ferme quand le glisser commence, comme sur iPadOS.
- Un appui long sert de départ, parce qu’un glisser immédiat empêcherait de faire défiler la barre d’onglets ou les listes.

**Changement dans Zed.** Les poignées de redimensionnement des volets et des docks prennent le glisser tactile dès le début du toucher, par le mécanisme de `TouchDragEvent` de GPUI, car elles ne défilent jamais. Avec un pointeur grossier, leur zone de toucher s’étend comme au lot 6.

**Bureau.** Les glissers à la souris ne changent pas.

**Tests.** GPUI vérifie qu’un appui long suivi d’un déplacement produit les événements de glisser et de dépôt du même élément, et qu’un déplacement sans appui long fait défiler. `workspace` réordonne deux onglets et redimensionne deux volets au doigt.

### Lot 9. Disposition au pliage

**Problèmes traités.** P10.

**Changement dans Zed.** Ces règles s’ajoutent à celles du minimum du centre (`Workspace::set_min_center_size`), que seul iOS fixe.
- Quand le centre ne peut pas donner à chaque volet la largeur et la hauteur minimales, l’espace de travail n’affiche que le volet actif, comme lorsqu’un volet est agrandi. Les volets reviennent dès qu’ils tiennent. Le découpage n’est pas modifié, donc la session le garde.
- La liste des fils suit les mêmes règles que les docks. Elle se ferme quand elle laisserait moins que le minimum au centre, et revient dès qu’elle tient.

**Bureau.** Aucun effet, le bureau ne fixe pas de minimum du centre.

**Tests.** `workspace` réduit une fenêtre de 951 à 466 points de large avec deux volets côte à côte, vérifie que seul le volet actif reste affiché, puis que les deux reviennent à 951 points. Le même test vérifie la liste des fils.

**Décision.** En déplié portrait, le panneau de projet de 240 points ne tient pas à côté de 60 colonnes, comme le prévoit le tableau de `docs/src/development/ios.md`. Voir la décision D2.

### Lot 10. Terminal local et clavier matériel

**Problèmes traités.** P12.

**Terminal.** Sur iOS, un projet local ne peut pas lancer de processus, comme pour les serveurs de langage. Avec `cfg(target_os = "ios")` dans `project` et `terminal_view`, deux choses changent.
- Le panneau de terminal d’un projet local explique que les terminaux tournent sur un hôte distant et propose d’ouvrir un projet distant, au lieu d’afficher l’erreur brute.
- « Open in Terminal » disparaît pour les projets locaux, comme « Reveal in File Manager ».

Les projets distants gardent leurs terminaux.

**Clavier matériel.** Les raccourcis affichés sont justes dès qu’un clavier matériel les déclenche. Le changement est donc dans GPUI.
- `gpui_platform_ios` implémente `pressesBegan:`, `pressesEnded:` et `pressesCancelled:` pour produire `KeyDown`, `KeyUp` et `ModifiersChanged`. La saisie de texte continue de passer par `UIKeyInput` quand aucun raccourci ne correspond.
- `Modifiers::secondary` utilise Commande sur toutes les plateformes Apple, iOS compris.

**Bureau.** Aucun effet. Le code du terminal est propre à iOS. Pour `Modifiers::secondary`, macOS garde Commande et Linux et Windows gardent Contrôle.

**Tests.** `terminal_view` vérifie l’état vide d’un projet local sous `cfg(target_os = "ios")`. GPUI vérifie `Modifiers::secondary` par plateforme. Le simulateur vérifie ⌘⇧P avec le clavier du Mac capturé par Device Hub.

### Lot 11. Préférences d’accessibilité du système

**Problèmes traités.** P11, sauf le thème.

**Changement dans GPUI.**
- La fenêtre donne le facteur de taille du texte choisi dans le système. `gpui_platform_ios` le calcule à partir de `preferredContentSizeCategory` et le met à jour quand le réglage change. Les autres plateformes donnent 1.
- La fenêtre indique si l’utilisateur demande plus de contraste, à partir de `UITraitCollection.accessibilityContrast` sur iOS. macOS et Windows pourront le lire plus tard.

**Changement dans Zed.** Les tailles de police de l’interface et de l’éditeur sont multipliées par ce facteur, après les réglages de l’utilisateur. Les réglages enregistrés ne changent pas.

**Bureau.** Le facteur vaut 1 sur le bureau.

**Tests.** `theme` vérifie que les tailles effectives suivent le facteur simulé.

**Contraste.** Les couleurs du thème clair sont partagées avec le bureau et ne changent pas. Selon la décision D4, le réglage `theme` de Zed accepte en plus un thème pour le contraste augmenté, à côté de ses thèmes clair et sombre. Zed le choisit quand la fenêtre indique que l’utilisateur demande plus de contraste, comme il choisit déjà entre clair et sombre selon l’apparence du système. Sans ce thème dans les réglages, rien ne change.

### Lot 12. VoiceOver

**Problèmes traités.** P2.

**Changement dans GPUI.**
- `gpui_platform_ios` implémente `a11y_init` et `a11y_tree_update`. Il construit à partir de l’arbre AccessKit, avec `accesskit_consumer`, les éléments `UIAccessibilityElement` que la vue Metal expose par `accessibilityElements`. Les adaptateurs AccessKit de macOS et de Windows reposent sur la même crate.
- Les rôles, libellés, valeurs et états d’AccessKit deviennent les propriétés de UIAccessibility. Les actions de VoiceOver (activer, augmenter, diminuer, faire défiler) reviennent à GPUI comme des `ActionRequest`.
- GPUI publie `UIAccessibilityLayoutChangedNotification` quand l’arbre change, et `UIAccessibilityScreenChangedNotification` quand une fenêtre ou une fenêtre modale s’ouvre.
- La vue de saisie prend le cadre de l’éditeur qui a le focus, obtenu par le gestionnaire de saisie, au lieu d’un carré de 1 point à l’origine. VoiceOver, la dictée et les suggestions du clavier se placent alors au bon endroit.
- Le passage de l’arbre AccessKit aux propriétés de UIAccessibility est du Rust sans UIKit. Il se teste sur le Mac.

**Effet dans Zed.** Zed construit déjà l’arbre pour le bureau. VoiceOver lit alors les onglets, les panneaux, la barre d’état et les menus, sans changement dans Zed.

**Bureau.** Aucun effet, le code est propre à iOS.

**Tests.** GPUI vérifie la conversion des nœuds AccessKit sur le Mac. Dans le simulateur, XCUITest trouve les onglets, les boutons de la barre d’état et du rail avec leurs libellés, et active un onglet par l’accessibilité.

## 4. Ordre et dépendances

| Lot | Crates modifiées | Dépend de | Taille |
| --- | --- | --- | --- |
| 1. Réglages iOS | `assets/settings` | Aucun | Petite |
| 2. Coins arrondis | `gpui`, `workspace`, `title_bar` | Aucun | Petite |
| 3. Menus dans la zone visible | `gpui` | Aucun | Petite |
| 4. Clavier logiciel | `workspace` | Aucun | Petite |
| 5. Barre de navigation | `gpui_platform_ios`, `workspace` | Aucun | Moyenne |
| 6. Pointeur grossier | `gpui`, `gpui_platform_ios`, `gpui_platform_web`, `ui`, `workspace` | Aucun | Moyenne |
| 7. Appui long | `gpui` | Aucun | Petite |
| 8. Glisser au doigt | `gpui`, `workspace` | Lot 6 pour les poignées | Moyenne |
| 9. Disposition au pliage | `workspace`, `crates/zed/src/zed/ios` | Aucun | Moyenne |
| 10. Terminal et clavier | `project`, `terminal_view`, `gpui`, `gpui_platform_ios` | Aucun | Moyenne |
| 11. Préférences du système | `gpui`, `gpui_platform_ios`, `theme`, `settings_content` | Aucun | Moyenne |
| 12. VoiceOver | `gpui_platform_ios` | Aucun | Grande |

Selon la décision D7, le travail commence par les onglets avec les lots 1, 6 et 8, puis suit l’ordre du tableau.

Chaque lot fait l’objet de commits séparés dans GPUI et dans Zed, comme les précédents. `docs/src/development/ios.md` suit chaque lot, en particulier la section « Gaps in GPUI ».

## 5. Vérification

**Commandes.** Après `source outillage/env.sh`, chaque lot passe ces vérifications.
- Les tests des crates modifiées, `cargo test -p <crate> --lib`.
- `./script/clippy` et `cargo check -p zed` pour le bureau.
- `script/check-ios` pour les deux cibles iOS.
- `cargo clippy` dans `gpui/` pour les crates GPUI modifiées.

**Simulateur.** Le test `testPilote` de `artefacts/fps-defilement` rejoue la revue dans les six configurations du tableau 1.1, posture changée par Device Hub. Il produit une capture et l’arbre d’accessibilité par configuration.

**Appareil.** Le Duo confirme ce que le simulateur ne montre pas. Le simulateur accepte les touchers hors de la partie visible de l’écran, et il n’affiche pas le clavier logiciel.

| Problème | Critère d’acceptation |
| --- | --- |
| P1 | Le bouton retour, les trois commandes et « More » sont présents et fonctionnent dans les six configurations. |
| P2 | VoiceOver lit et active les onglets, les boutons de la barre d’état et du rail, et les entrées du panneau de projet. |
| P3 | L’appui long ouvre le menu des entrées des panneaux de projet, Git, structure et terminal. |
| P4 | Chaque bouton de Zed reçoit les touchers sur au moins 44 × 44 points, sans prendre ceux de ses voisins. |
| P5 | Sur l’appareil, chaque bouton de la barre d’état et de la barre de titre se touche du premier coup, dans chaque configuration. |
| P6 | Le champ actif, le dock du bas et la barre d’état restent au-dessus du clavier logiciel. |
| P7 | Les onglets cachés sont signalés, le volet actif est encadré, un onglet se réordonne au doigt, le séparateur se déplace, `+`, scinder et agrandir restent en place, et chaque ligne du sélecteur se ferme. |
| P8 | Le rail signale son défilement et montre le bouton du panneau actif. |
| P9 | Aucun menu ne passe sous la barre native ni sous le clavier. |
| P10 | Après un pliage, l’éditeur garde au moins le minimum du centre. Les volets et la liste des fils reviennent au dépliage. |
| P11 | La taille du texte d’iOS change celle de Zed. |
| P12 | Un projet local n’affiche plus d’erreur de terminal, et ⌘⇧P ouvre la palette avec un clavier matériel. |

## 6. Décisions

Décisions prises le 15 décembre 2026. D1 et D2 suivent la recommandation donnée à l’utilisateur, qui peut encore les changer.

| N° | Question | Décision | Raison |
| --- | --- | --- | --- |
| D1 | Comment montrer les commandes en déplié portrait et en ouverture partielle ? | Barre de navigation native horizontale, au prix d’environ 50 points de hauteur (lot 5). | Les boutons natifs suivent d’eux-mêmes VoiceOver, l’agrandissement des libellés à l’appui long, « Formes des boutons », « Texte en gras », « Augmenter le contraste », Contrôle de sélection et la navigation au clavier. Ils apparaissent aussi sur les iPhone sans barre verticale. |
| D2 | Faut-il réduire le minimum du centre pour que le panneau de projet tienne en déplié portrait ? | Non, le minimum reste à 60 colonnes. | Le minimum se mesure en colonnes de la police de l’éditeur, qui grandit avec la taille du texte d’iOS (D3). 50 colonnes ne suffiraient qu’à la taille par défaut, et l’éditeur couperait la plupart des lignes. Le bouton du panneau l’ouvre toujours d’un toucher. |
| D3 | La taille du texte d’iOS s’applique-t-elle à l’éditeur ? | Oui, à l’interface et à l’éditeur (lot 11). | Les apps d’Apple agrandissent aussi leur contenu. |
| D4 | Que faire du réglage « Augmenter le contraste » ? | Le réglage `theme` de Zed accepte un thème pour le contraste augmenté (lot 11). Les thèmes du bureau ne changent pas. | Même principe que le choix clair ou sombre selon l’apparence du système. |
| D5 | Les onglets qui se décalent sous le doigt après une fermeture | Réévaluer sur l’appareil après les lots 6 et 8. | Le bureau fait de même, et les zones de toucher agrandies peuvent suffire. |
| D6 | Noms des nouvelles API de GPUI | Choisis à chaque lot selon les conventions de `gpui/AGENTS.md`, et relus dans les commits. | Évite d’arrêter le travail pour chaque nom. |
| D7 | Ordre de travail | Les onglets d’abord (lots 1, 6 et 8), puis les autres lots dans l’ordre. | Priorité de l’utilisateur. |

## 7. Ce que la revue n’a pas couvert

- L’ouverture partielle en paysage.
- Une vraie navigation avec VoiceOver, au-delà de la lecture de l’arbre d’accessibilité.
- Le clavier logiciel à l’écran.
- Les touchers réels dans les coins, que seul l’appareil peut confirmer.
- Les panneaux Git et Agent avec des données, faute de dépôt et de modèle configurés dans le simulateur.

Ces points entrent dans la vérification de chaque lot concerné.

## 8. Avancement

### Lots terminés le 15 décembre 2026

| Lot | Commits GPUI | Commits Zed |
| --- | --- | --- |
| 1. Réglages iOS existants | | `4795123` |
| 2. Coins arrondis | `bb60737d` | `bcabfc1` |
| 3. Menus dans la zone visible | `8657749a` | |
| 4. Clavier logiciel | | `1c6f3b4` |
| 5. Barre de navigation native dans toutes les postures | `55d3c6d4` | `feeee55` |
| 6. Pointeur grossier | `ec0368fb`, `1cc9db17` | `a535476`, `0818024`, `172ac2d`, `095cf2e` |
| 7. Appui long et clic secondaire | `e06b40c4` | `65f48cd` |
| 8. Glisser au doigt | `448aa319` | `43c9d0c`, `767d684` |
| 9. Disposition au pliage | | `28cbcfe` |
| 10. Terminal local et clavier matériel | `d7ef8eb4` | `26b8b6c` |
| 11. Préférences d'accessibilité du système | `c94d25b6` | `93b89b1` |
| 12. VoiceOver | `41e3f7a5` | `388f3b6` |

Un correctif hors lot s'ajoute à GPUI (`38685703`). La marge du clavier logiciel prenait la hauteur de son cadre, qu'iOS place sous l'écran quand un clavier matériel est relié, ce qui laissait une bande vide en bas de la fenêtre en déplié.

La documentation de Zed décrit ces adaptations dans la section « Touch » de `docs/src/development/ios.md` (`5bded0d`).

### Écarts avec la spec

- **Zones de toucher.** Une zone étendue cède les touchers aux éléments qui ont eux aussi une zone de toucher. Elle peut donc prendre un toucher sur un élément voisin sans zone, comme le libellé d'un onglet à côté de sa croix. Le premier essai, qui cédait à tout élément, ne fonctionnait pas, parce que les conteneurs comme la barre d'onglets reçoivent eux aussi les touchers.
- **Barre de défilement.** La barre d'onglets et le rail montrent la barre de défilement de `ui`. Le rail ne fait pas encore défiler le bouton du panneau actif jusqu'à le rendre visible.
- **Séparateurs des volets.** Un glisser qui commence à moins de 16 points d'un séparateur le déplace, au lieu d'une zone de 44 points. Seuls les glissers y commencent, pour que les touchers près du séparateur atteignent toujours les volets. Les docks se redimensionnent par `on_drag`, donc par un appui long suivi d'un glisser.
- **Infobulles.** Les infobulles au survol ne s'affichent plus quand la dernière entrée est tactile, comme les styles de survol. Sinon, un doigt qui dépose un onglet laissait l'infobulle de l'onglet voisin. Ce point est vérifié dans le simulateur seulement, faute d'un test GPUI fiable.
- **Coins arrondis.** La barre d'état et la barre de titre calculent leur marge à partir de leurs bornes au dessin précédent. Après un changement de posture, la marge juste arrive donc avec une image de retard.
- **Clavier logiciel.** Le simulateur n'affiche pas le clavier logiciel quand un clavier matériel est relié. Le lot 4 est couvert par le test `test_content_ends_above_the_software_keyboard` et reste à vérifier à l'écran sur l'appareil.
- **Barre horizontale.** En déplié portrait et en ouverture partielle, la bande au-dessus de la barre de navigation n'a de place que pour la barre native. Les boutons de panneaux restent alors dans la barre d'état. Le déplié paysage et le plié gardent la barre verticale, avec les boutons de panneaux en dessous.
- **Appui long et infobulles.** Une infobulle ne s'affiche à l'appui long que si aucun auditeur n'arrête la propagation du clic secondaire, comme le font les menus contextuels. Empêcher l'action par défaut ne compte pas, parce que tout élément qui prend le focus le fait à chaque appui. Un appui long que rien ne prend ne fait plus défiler une liste quand le doigt bouge ensuite.
- **Volets.** Les volets ont leur propre minimum, 40 colonnes et 8 lignes (`Workspace::set_min_pane_size`), au lieu du minimum du centre. Avec 60 colonnes, deux volets côte à côte ne s'afficheraient jamais sur le Duo. Ce choix est validé, et se change dans `crates/zed/src/zed/ios/layout.rs`. Le volet affiché seul prend le cadre d'un volet agrandi.
- **Liste des fils.** Elle passe avant les docks et ne se masque que si le centre, docks fermés, resterait sous le minimum.
- **Clavier matériel.** UIKit ne répète pas les pressions d'une touche maintenue. GPUI répète donc les touches qu'il traite, comme les flèches et les raccourcis, après 0,5 s puis toutes les 0,1 s (GPUI `6aa92611`). Ce sont les valeurs par défaut rapportées pour les réglages « Répétition des touches » d'iOS, qu'Apple ne publie pas et que les apps ne peuvent pas lire. Les lettres restent répétées par UIKit, ce que le simulateur n'a pas montré et qui reste à vérifier sur l'appareil.
- **Terminal.** `Project::supports_terminal` est faux pour les projets locaux sur iOS, ce qui coupe aussi les terminaux du panneau Agent pour ces projets. Le panneau ne restaure plus les terminaux locaux d'une session précédente. Le test de l'état vide ne tourne que sous iOS. Il compile pour le simulateur, mais le binaire de test s'y bloque, comme celui de `gpui_platform_ios`.
- **Contraste.** Le réglage `theme` accepte deux thèmes, `light_high_contrast` et `dark_high_contrast`, au lieu d'un seul. Seul iOS rapporte la préférence pour l'instant.
- **VoiceOver.** Zed active l'accessibilité par défaut sur iOS (Zed `415365f`), et le bureau garde `ZED_EXPERIMENTAL_A11Y=1`. GPUI ne construit l'arbre d'une fenêtre que lorsqu'une technologie d'assistance le demande. Les cadres des éléments passent des pixels de l'arbre aux points d'UIKit (GPUI `57f4c917`), ce qu'un test XCUITest a vérifié en plié et en déplié. Les onglets ont le rôle d'onglet, leur titre et leur état sélectionné, et les boutons à icône de la barre d'onglets et de la barre d'actions prennent le texte de leur infobulle (Zed `d52024e`). VoiceOver lit à part les commandes contenues dans un élément, comme la croix d'un onglet, et lit les boutons désactivés comme estompés (GPUI `98243d00`). VoiceOver lui-même n'a pas pu être essayé dans le simulateur.
- **Saisie au curseur.** La vue de saisie d'iOS suit le curseur par `update_ime_position`, et laisse passer les touchers vers le contenu (GPUI `3e9396fe`). La dictée n'a pas pu être essayée dans le simulateur.
- **Bande verticale tout natif.** Quand la fenêtre a une bande verticale, les boutons de panneaux forment un second groupe d'éléments natifs sous les commandes, avec des symboles SF et le panneau ouvert sélectionné (GPUI `8d94a7e9`, Zed `ddc6bb6`). Ceux qui n'ont pas de place, comme en plié, passent dans le menu de débordement d'iOS, qui contient aussi les menus de Zed, si bien qu'un seul « … » reste. Les éléments natifs suivent le thème de Zed par `App::set_window_appearance`. En déplié portrait, les boutons de panneaux restent dans la barre d'état.

### Reste à faire

Sur l'appareil, la vérification des lots 4 et 12 avec le clavier logiciel et VoiceOver, de la dictée au curseur et de la répétition des lettres, et la réévaluation de D5.
