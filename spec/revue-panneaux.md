# Revue des panneaux, de la barre des fils et des modales sur iOS

Revue du 17 décembre 2026, faite sur le build `c292786` dans le simulateur « Zed – Duo QA » (iOS 27.1). Les configurations testées sont le Duo déplié en paysage (951 × 669 points, environ 870 points utiles à gauche de la barre verticale) et le Duo plié en portrait (466 × 678 points, environ 380 points utiles). Les captures et l’enregistrement sont dans `artefacts/captures/panneaux/`.

Les captures sont des images successives de `bascules.mov`, avec leur instant :

1. `1-fils-par-dessus-projet.png` : le projet ancré à gauche, l’image intermédiaire, puis la barre des fils par-dessus le projet.
2. `2-fermeture-projet.png` : la fermeture du projet caché, quatre dispositions en 50 ms.
3. `3-reouverture-projet.png` : la réouverture du projet, l’éditeur écrasé, puis le projet flottant.
4. `4-fermeture-fils.png` : la fermeture de la barre des fils, l’Agent gardant un instant sa largeur réduite.

## 1. Le modèle de Zed sur le bureau

- **La fenêtre** (`MultiWorkspace`) a une barre des fils sur un bord, à gauche par défaut (`agent.threads_sidebar.position`). Elle est hors de l’espace de travail et prend toute la hauteur de la fenêtre.
- **L’espace de travail** a une barre de titre, un centre (les volets et leurs onglets), trois docks et une barre d’état. Un dock contient plusieurs panneaux et n’en montre qu’un à la fois.
- **Positions par défaut des panneaux.** Agent à gauche. Projet, Structure, Git et Collaboration à droite. Terminal et Débogueur en bas.
- **Couches au-dessus.**
  - Un panneau zoomé couvre le centre.
  - Une seule modale à la fois (palette, ouverture rapide, sélecteurs), centrée en haut de la fenêtre.
  - Les menus contextuels, les menus déroulants et les notifications.
  - Des fenêtres séparées : Réglages, À propos, etc.
- **Fenêtre étroite.** Les docks rétrécissent avec la fenêtre (`clamp_panel_size`) et le centre aussi. Rien ne flotte.

## 2. Ce que notre fork change sur iOS

- **Taille minimale du centre** : 60 colonnes sur 8 lignes de la police du tampon, soit environ 540 points de large avec la police par défaut (`crates/zed/src/zed/ios/layout.rs`).
- **Panneaux flottants** (`Workspace::fit_docks_to_min_center_size`, commits `c9944b7`, `c0cbcf0` et `fa1b915`).
  - Les panneaux ouverts se placent à côté du centre, dans l’ordre où ils ont été ouverts, tant que le centre garde sa taille minimale.
  - Les autres flottent par-dessus le centre, contre leur bord, avec une ombre.
- **Fermetures automatiques.**
  - Un panneau flottant se ferme quand on touche le centre, quand un volet prend le focus ou quand un autre dock s’ouvre.
  - Ouvrir la barre des fils ferme les docks flottants.
- **Boutons natifs.** Les boutons des panneaux et de la barre des fils passent dans la barre de navigation native. La barre d’état et le rail ne les montrent plus. Le bouton retour ferme le dernier panneau ouvert.

Le bureau ne fixe pas de taille minimale au centre : tout ce qui suit ne le concerne pas.

## 3. Combinaisons observées

| Configuration | Ouverture, dans l’ordre | Résultat |
| --- | --- | --- |
| Déplié paysage | Projet (240 points) | Ancré. |
| Déplié paysage | Barre des fils (300 points) | Ancrée. |
| Déplié paysage | Agent | Il flotte toujours. Largeur flexible : la moitié de l’espace de travail, moins que les 540 points du centre. |
| Déplié paysage | Fils, puis projet | Fils ancrée, projet flottant par-dessus l’éditeur, à côté d’elle. |
| Déplié paysage | Projet à gauche, puis fils | La barre des fils flotte par-dessus le panneau de projet et le cache. Capture 1. |
| Déplié paysage | Agent ancré à gauche, puis fils | Même chose, avec la partie droite de l’Agent visible. Capture de l’utilisateur du 17 décembre. |
| Déplié paysage | Agent (flottant), puis fils | L’Agent se ferme, la barre des fils s’ancre. |
| Déplié paysage | Fils, puis Agent | L’Agent flotte, réduit de 430 à 280 points. |
| Plié portrait | Projet, puis fils, puis terminal | Chaque panneau latéral flotte, et chaque ouverture ferme le panneau flottant précédent. Le terminal, en bas, s’ancre. |

## 4. Constats

| N° | Constat | Preuve | Cause |
| --- | --- | --- | --- |
| C1 | Un panneau flottant passe par-dessus un panneau ancré du même bord. La barre des fils couvre le dock gauche, qui reste ouvert et sélectionné dans la barre native. On voit son bord qui dépasse, ou rien du tout. Toucher son bouton le ferme au lieu de le montrer. Le titre de la fenêtre passe aussi sous la barre des fils. | Capture 1, capture de l’utilisateur | La barre des fils flotte contre le bord de la fenêtre, sans tenir compte des docks de ce bord. |
| C2 | Le même ensemble de panneaux donne des dispositions différentes selon l’ordre d’ouverture. Fermer un panneau en déplace un autre : fermer le projet ancre la barre des fils, et tout l’espace de travail glisse de 300 points. | Captures 1, 2 et 3 | La règle « l’ordre d’ouverture décide qui s’ancre ». |
| C3 | Un toucher change deux panneaux. Ouvrir la barre des fils ferme l’Agent flottant. Ouvrir un dock ferme la barre des fils flottante. | Simulateur, déplié et plié | Fermetures automatiques de la section 2. |
| C4 | Chaque bascule passe par une image intermédiaire, puis la disposition saute. À l’ouverture de la barre des fils, l’éditeur est d’abord écrasé à quelques colonnes. Une autre bascule montre un éditeur décalé, une autre un Agent à l’ancienne largeur. Chaque image dure de 25 à 80 ms dans un build de développement. | `bascules.mov` à 9,212 s, 11,890 s, 14,595 s et 19,408 s ; captures 1 à 4 | `fit_docks_to_min_center_size` s’exécute après la mise en page, à partir des bornes de l’image qui vient d’être dessinée. La décision ne s’applique qu’à l’image suivante. |
| C5 | Sous un panneau flottant, le centre reste visible en bande étroite, coupé en plein mot : 80 à 140 points en plié, la moitié d’un onglet en déplié. Aucun voile n’indique que le panneau est par-dessus, ni qu’un toucher sur le centre le fermera. | Simulateur | Seule une ombre distingue le panneau flottant. |
| C6 | La largeur d’un panneau flottant change selon le contexte : l’Agent passe de 430 à 280 points quand la barre des fils s’ouvre, puis revient à 430. | Capture 4 | La largeur flottante est la part flexible de la largeur actuelle de l’espace de travail. |
| C7 | Les réglages de placement n’ont plus de raccourci au toucher. Sur le bureau, le clic droit sur un bouton de panneau propose Dock Left, Right et Bottom, Flex Width ou Fixed Width, et Hide Button. Le clic droit sur le bouton de la barre des fils propose Left ou Right. Les boutons natifs n’ont pas de menu : l’appui long n’affiche que leur titre. | Code de `PanelButtons` (`dock.rs`) et de `sidebar_side_context_menu` | `NavigationBarItem` ne porte qu’une action. |
| C8 | Les modales (palette, ouverture rapide) s’affichent au-dessus de tout, centrées, sans décalage. Les Réglages s’ouvrent dans une fenêtre séparée qui couvre tout l’écran, ce qui est le sujet des fenêtres annexes encore ouvert. | Simulateur | Aucun défaut propre aux modales n’a été observé. |

## 5. Fonctions du bureau sur iOS

| Fonction | Sur iOS aujourd’hui |
| --- | --- |
| Ouvrir et fermer chaque panneau | Barre native. Quatre boutons visibles en déplié paysage, les autres dans « … ». |
| Changer le dock d’un panneau | Pas de menu sur le bouton. Possible dans Réglages › Panels (« Project Panel Dock », etc.), par « workspace: move focused panel to next position » dans la palette, ou dans `settings.json`. Vérifié : le panneau de projet passe à gauche. |
| Largeur flexible ou fixe | Pas de menu. Possible dans les Réglages (`agent.flexible`, `terminal.flexible`). |
| Masquer un bouton de panneau | Pas de menu. Possible dans les Réglages (`button: false`). |
| Côté de la barre des fils | Le bouton de la barre d’état est remplacé par le bouton natif. Le menu Left ou Right reste sur le bouton ◧ en bas de la barre des fils, par appui long (lu dans le code ; le simulateur ne permet pas de faire un appui long). Possible aussi dans Réglages › AI › Threads Sidebar Position. |
| Redimensionner un dock ou la barre des fils | Poignées au doigt, et actions « increase/decrease dock size ». |
| Zoomer un panneau | Bouton ⤢ dans l’en-tête du panneau. |
| Raccourcis (⌘B, ⌘R, ⌘J…) et menu View | Clavier matériel, et « … › View ». |
| Infobulles avec raccourci | Remplacées par le titre affiché à l’appui long. |

Aucune fonction n’est perdue. Celles du menu contextuel sont devenues difficiles à trouver : il faut passer par « … › Zed › Settings › Open Settings › Panels ».

## 6. Propositions

1. **Décider de la disposition avant de dessiner (C4).**
   - Calculer quels panneaux flottent au moment où un panneau s’ouvre ou se ferme, et quand la fenêtre change de taille.
   - Partir des tailles connues à cet instant : la fenêtre, ses marges, la barre des fils et les docks. Ne plus partir des bornes de l’image précédente.
   - Il n’y a alors plus d’image intermédiaire. Changement dans `workspace`, avec des tests GPUI qui vérifient la première image après chaque bascule.
2. **Ne jamais faire flotter un panneau par-dessus un panneau ancré (C1, C2, C3).**
   - À un même bord, les panneaux se rangent du bord vers le centre : la barre des fils, puis le dock.
   - Quand la place manque, c’est le panneau le plus proche du centre qui flotte. Il flotte à côté des panneaux ancrés de son bord.
   - Exemple : avec l’Agent ancré à gauche, ouvrir la barre des fils l’ancre contre le bord. L’Agent flotte alors à côté d’elle, par-dessus l’éditeur, et les deux restent visibles.
   - Un seul panneau flotte à la fois. Ouvrir la barre des fils ne ferme plus un dock qui peut flotter à côté d’elle.
3. **Voile sur le centre (C5).** Tant qu’un panneau flotte, un voile léger couvre la partie visible du centre, comme sous les barres latérales d’iPadOS. Il signale que le centre est en dessous, et le toucher ferme le panneau, comme aujourd’hui. Un glissement à l’ouverture est possible en plus.
4. **Largeur stable (C6).** Un panneau flottant garde sa largeur propre (sa taille enregistrée ou sa taille par défaut), limitée à la largeur de l’espace de travail. Elle ne dépend plus d’une part flexible.
5. **Menu à l’appui long sur les boutons natifs (C7).**
   - `NavigationBarItem` de `gpui_platform_ios` reçoit un menu facultatif, que UIKit affiche à l’appui long (`UIBarButtonItem.menu`).
   - `navigation_bar.rs` y met les entrées du clic droit du bureau : Dock Left, Right et Bottom ; Flex Width ou Fixed Width ; Hide Button. Pour la barre des fils : Left ou Right.

## 7. Décisions à prendre

1. **Règle pour deux panneaux du même bord quand la place manque.**
   - a. Le panneau le plus proche du centre flotte à côté de l’autre (recommandé, proposition 2).
   - b. Le dernier ouvert remplace l’autre sur ce bord.
   - c. Garder l’ordre d’ouverture, mais faire flotter le nouveau panneau à côté du panneau ancré plutôt que par-dessus.
2. **Fermetures automatiques.** Les garder quand deux panneaux flottants se chevaucheraient, les retirer sinon ?
3. **Voile et glissement.** Les ajouter ?
4. **Menu natif.** Les entrées proposées, ou seulement le choix du dock ?

## 8. Suite donnée

Décision du 17 décembre : les cinq propositions, avec la règle 1.a, le voile et le menu à l’appui long, sans glissement animé.

- `cf1a037` (`workspace`) : placement avant le dessin, barre des fils avant le dock de son bord, panneau flottant à côté et jamais par-dessus, largeur flottante stable, voile sur le centre. Ouvrir la barre des fils garde le dock de son bord.
- `b04750ff` (`gpui_platform_ios`) : `NavigationBarItem::menu`, menu natif à l’appui long.
- `0c274b2` (`workspace`, iOS) : `PanelButton::menu` et `SidebarButton::menu`, partagés avec le clic droit de la barre d’état, et menus de la barre native.

Vérifié dans le simulateur : plus d’image intermédiaire à l’ouverture et à la fermeture des panneaux (`artefacts/captures/panneaux/`), menus Dock Left, Right et Bottom, Flex et Fixed Width, Hide Button, et Left ou Right pour la barre des fils.

