# Ergonomie tactile, deuxième passe

Suite de `spec/ergonomie-tactile.md` (lots 1 à 12). Les règles de `AGENTS.md` s'appliquent : changements dans le code de Zed ou de GPUI, génériques, sans contournement ni changement cassant, avec leurs tests GPUI, et une entrée dans `gpui/RELEASE_NOTES.md` pour chaque changement de GPUI.

## Constats sur l'iPhone Duo

1. Le clavier logiciel s'ouvre dès qu'un champ de texte prend le focus, par exemple le champ « Search all threads » à l'ouverture de la liste des fils. La navigation en devient pénible.
2. Le bouton retour natif ne ferme que le panneau qui a le focus. Un panneau ouvert par « View > Toggle Left/Right Dock » ne le prend pas, et la liste des fils n'est pas un panneau. On reste bloqué avec des panneaux ouverts.
3. Les séparateurs des panneaux (6 points) et des volets (4 points) ne se saisissent pas au doigt, et demandent un appui long avant de glisser.
4. Les boutons proches des coins de l'écran restent difficiles à toucher.

## Décisions

| | Décision |
| --- | --- |
| Clavier | Il s'ouvre au toucher d'un champ de texte modifiable. Zed l'ouvre aussi de lui-même pour un nouveau fichier, la palette de commandes et les recherches (fichiers, onglets, recherche dans le fichier et dans le projet). Jamais ailleurs. |
| Retour | Le bouton retour et le glissé depuis le bord ferment d'abord une fenêtre modale, puis les panneaux ouverts, le dernier ouvert en premier, liste des fils comprise, puis reviennent en arrière dans le fichier. |
| Liste des fils | Son bouton rejoint le groupe natif des panneaux de la bande verticale. |
| Coins | Revue mesurée de chaque commande proche d'un coin, plié et déplié, en portrait et en paysage, avant tout correctif. |

## Lots

### Lot 13. Le clavier sur demande

**GPUI (`gpui_platform_ios`).** Un `TextInputStateChange::FocusGained` ne montre plus le clavier logiciel. Seul `PlatformWindow::show_soft_keyboard`, appelé par `Window::request_virtual_keyboard`, le montre. C'est le contrat déjà écrit dans la documentation de `EntityInputHandler` : un composant demande le clavier lors d'un geste d'édition. Avec un clavier matériel relié, la vue de saisie devient tout de même le premier répondeur dès le focus, pour que les touches tapées arrivent dans le champ. iOS ne montre alors pas de clavier à l'écran. La détection passe par une API publique (par exemple `GCKeyboard.coalescedKeyboard` du framework GameController), suivie à la connexion et à la déconnexion.

**Zed.** `Window::request_virtual_keyboard` est appelé là où l'utilisateur ouvre quelque chose pour taper : `workspace::NewFile` (`crates/zed/src/zed.rs`), la palette de commandes, la recherche de fichiers, le sélecteur d'onglets, la barre de recherche du fichier et la recherche du projet. L'éditeur le demande déjà au toucher de son texte (Zed `7b7aeb9`).

**Tests.** Un test GPUI de la plateforme iOS ou de la logique pure qui décide de montrer le clavier. Dans Zed, un test par point d'entrée avec `VisualTestContext::virtual_keyboard_requests`, et un test qui vérifie que le focus de la liste des fils ne demande pas le clavier.

### Lot 14. Le retour ferme les panneaux

**Zed.** Le workspace retient l'ordre dans lequel les panneaux et la liste des fils se sont ouverts. `BackAction` (`crates/zed/src/zed/ios/back_button.rs`) ferme, dans l'ordre : la fenêtre modale, le dernier panneau ouvert encore ouvert, la liste des fils, puis revient en arrière dans le volet actif. Le glissé depuis le bord suit la même logique, puisqu'il passe par `BackNavigation`. Le symbole reste une croix tant qu'il y a quelque chose à fermer.

**Tests.** Tests GPUI du workspace : ouverture de deux panneaux et de la liste des fils sans focus, puis fermetures successives dans l'ordre inverse, puis retour dans l'historique.

### Lot 15. La liste des fils dans le groupe natif

**Zed.** `PlatformPanelButtons` reçoit aussi le bouton de la liste des fils, son état ouvert et son action, en tête des boutons des panneaux. `navigation_bar.rs` l'affiche dans le groupe natif avec un symbole SF, et la barre d'état ne le montre plus quand la plateforme l'affiche. Sur le bureau, rien ne change.

**Tests.** Le test `test_platform_shows_panel_buttons` couvre le bouton de la liste des fils.

### Lot 16. Les poignées de redimensionnement au doigt

**GPUI.** Une API générique pour les poignées de redimensionnement. Un élément qui se déclare poignée prend une zone de toucher d'au moins 24 points sans changer sa mise en page, comme `min_touch_target`, et prend un glissé au doigt dès le premier contact, sans appui long, par le mécanisme des glissés au doigt réclamés (`TouchDragEvent`). À la souris, rien ne change.

**Zed.** Les poignées des panneaux (`crates/workspace/src/dock.rs`) et des volets (`crates/workspace/src/pane_group.rs`) l'utilisent.

**Tests.** Tests GPUI de l'API : un glissé au doigt qui démarre dans la zone élargie redimensionne sans appui long, et un glissé hors de la zone fait défiler. Test du workspace : un glissé au doigt sur la poignée d'un panneau change sa taille.

### Lot 17. Revue mesurée des coins

Pour chaque posture (plié, déplié portrait, déplié paysage), la liste des commandes dont la zone de toucher entre dans un coin arrondi de l'écran ou en est à moins de 44 points, avec leurs cadres mesurés et une capture. Le rapport va dans `artefacts/revue-coins.md`. Les correctifs viendront ensuite, à partir de ce rapport.

## Organisation

Les lots 13 à 16 sont faits en parallèle par des sous-agents qui partagent l'arbre de travail. Chacun ne modifie que ses fichiers, lance seulement les commandes Cargo de ses crates, et committe son lot sans inclure `zed/Cargo.lock`. Le simulateur est réservé à la revue des coins (lot 17) pendant ce temps. La vérification de chaque lot dans le simulateur se fait ensuite.

## Avancement

| Lot | GPUI | Zed | Vérifié dans le simulateur |
| --- | --- | --- | --- |
| 13. Clavier sur demande | `622027d6` | `b75fb77` | Déplié paysage : la liste des fils ne l'ouvre plus, la palette l'ouvre, le retour le ferme. Le test natif de saisie passe. |
| 14. Le retour ferme les panneaux | | `ce9275b`, `fb9186a` | Déplié paysage : liste des fils, panneau du bas puis panneau de droite fermés dans l'ordre inverse de leur ouverture. |
| 15. Liste des fils dans le groupe natif | | `ce9275b` | Déplié paysage : en tête du groupe, sélectionnée quand elle est ouverte. |
| 16. Poignées au doigt | `01a42993` | `640c997`, `ec16a4c` | Déplié paysage : panneau du bas et séparateur de volets, dans les deux sens, sans appui long. |
| 17. Revue des coins | | | Rapport dans `artefacts/revue-coins.md`. Rayons de 55 points à l'intérieur, 8 et 59 à l'extérieur. |
| 18. Commandes hors des coins du bas | | `2618cbb`, `38803e1` | Déplié paysage : la barre d'état passe au-dessus de l'indicateur d'accueil. Déplié portrait : la barre native du haut affiche la liste des fils, l'agent et le terminal, le « … » range les autres panneaux et les menus, la barre d'état ne garde que ses indicateurs, à 38 points du bas. Plié : la bande verticale porte les panneaux, la barre d'état est à 38 points du bas. Dans les deux postures, un panneau ouvert depuis la barre native se ferme par le retour. |

### Décisions prises en cours de route

- Le clavier se demande aussi pour les variantes de `NewFile` en volet scindé, et le sélecteur d'onglets du volet courant, qui n'a pas de champ, ne le demande pas. Avec un clavier matériel relié (`GCKeyboard`), la vue de saisie prend la frappe dès le focus.
- Le retour ferme le dernier panneau ouvert, même si un autre a le focus. Une liste des fils masquée faute de place garde sa place dans l'ordre.
- La zone de saisie des poignées fait 24 points. Un simple toucher dans cette zone revient à la poignée.
- Les boutons à icône de la liste des fils prennent le texte de leur infobulle, et le menu d'un projet s'appelle « Project Options ».
- Lot 18, validé par l'utilisateur : le fond des barres du bas descend jusqu'au bord, et leurs commandes passent au-dessus de l'indicateur d'accueil. En déplié portrait, la barre native du haut affiche aussi les boutons de panneaux.
