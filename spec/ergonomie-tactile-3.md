# Ergonomie tactile, troisième passe

Suite de `spec/ergonomie-tactile-2.md` (lots 13 à 18). Les règles de `AGENTS.md` s'appliquent : changements dans le code de Zed ou de GPUI, génériques, sans contournement ni changement cassant, avec leurs tests GPUI, et une entrée dans `gpui/RELEASE_NOTES.md` pour chaque changement de GPUI.

## Constats sur l'iPhone Duo

1. Sur un petit écran, le workspace réserve au centre une taille minimale (60 colonnes et 8 lignes de la police du code, `crates/zed/src/zed/ios/layout.rs`). Un panneau ou la liste des fils qui la réduirait est masqué sans rien montrer (`Dock::closed_for_space`, `MultiWorkspace::sidebar_closed_for_space`). Pour Zed, il reste ouvert.
2. Ouvrir la liste des fils masque donc le panneau de projet, et la liste prend sa place avec un message presque identique. Le message semble changer de place.
3. Changer le côté de la liste des fils peut masquer la liste et faire revenir le panneau de projet. « Rien ne s'affiche. »
4. Le retour ferme le dernier panneau ouvert, même masqué. Toucher la croix ne change alors rien à l'écran, et la liste des fils semble impossible à replier.
5. Les boutons `visible_on_hover` (par exemple « … » et « Nouveau fil » des en-têtes de projet de la liste des fils) n'apparaissent qu'au survol. Au doigt, on ne les voit pas.

## Décisions

| | Décision |
| --- | --- |
| Panneaux | Modèle d'iPadOS. Un panneau qui ne tient pas à côté de l'éditeur s'affiche par-dessus, à son bord et à sa taille. Aucun panneau n'est plus masqué sans qu'on le voie. |
| Boutons au survol | Avec un pointeur grossier (un doigt), les boutons révélés au survol restent visibles. |

## Règles du modèle

- Seule une taille minimale du centre active ce modèle. Sans elle, le réglage par défaut, rien ne change : c'est le cas du bureau.
- Un panneau ouvert est toujours visible. Il est **juxtaposé** (à côté du centre, comme aujourd'hui) ou **superposé** (par-dessus le centre, à son bord).
- Les panneaux d'un même axe (gauche, droite et liste des fils, ou bas) sont placés dans l'ordre où ils se sont ouverts, que le workspace retient déjà pour le retour (`Workspace::opened_panels`). Le plus ancien est juxtaposé s'il laisse au centre sa taille minimale, puis le suivant, et ainsi de suite. Les autres sont superposés. Ouvrir un panneau ne déplace donc jamais ceux qui sont déjà là.
- Quand la fenêtre change de taille (rotation, pliage), les panneaux sont replacés avec la même règle. Rien ne se ferme.
- Un panneau superposé se ferme quand on touche le centre, comme les barres latérales d'iPadOS, même si le centre a déjà le focus. Comme un panneau zoomé dans Zed, il se ferme aussi quand un volet du centre prend le focus et quand on ouvre un autre panneau.
- Les boutons des panneaux, le retour et la session voient un panneau superposé comme ouvert, puisqu'il l'est.

## Lots

### Lot 19. Les panneaux par-dessus l'éditeur

**Zed (`crates/workspace`).** `Dock::closed_for_space` et `Dock::opened_explicitly` laissent la place à un état `floating` du dock ouvert. `Workspace::fit_docks_to_min_center_size` applique les règles ci-dessus axe par axe, avec `opened_panels` pour l'ordre (`DockFit` ne garde que la taille déjà placée). `render_dock` ne place plus un dock superposé dans la rangée. Le workspace le dessine au-dessus du centre, à son bord, avec sa taille (pour un panneau de taille souple, la part qu'il prendrait de la largeur), une ombre et `occlude`, sous le panneau zoomé. `dismiss_zoomed_items_to_reveal` ferme aussi les docks superposés autres que celui qu'on révèle. `handle_pane_focused` ferme les docks superposés quand un volet du centre prend le focus, et le centre les ferme quand on le touche (`capture_any_mouse_down`), même s'il a déjà le focus. `capture_dock_state` n'a plus de cas particulier.

**Zed (`crates/zed/src/zed/ios/layout.rs`).** La documentation du module décrit le nouveau modèle.

**Tests.** Les tests GPUI du workspace qui portaient sur la fermeture pour manque de place sont réécrits : un dock qui ne tient pas est superposé et reste ouvert, l'ordre d'ouverture décide lequel, un redimensionnement replace les docks sans en fermer, le focus du centre et l'ouverture d'un autre dock ferment le dock superposé, la session garde les docks ouverts, et sans taille minimale rien ne change.

### Lot 20. La liste des fils par-dessus l'espace de travail

**Zed (`crates/workspace`).** `MultiWorkspace` remplace `sidebar_closed_for_space`, `sidebar_kept_open` et `sidebar_fitted_width` par un état superposé de la liste, que le workspace actif fixe en plaçant ses panneaux : la liste entre dans l'axe horizontal avec les docks de gauche et de droite, à sa place dans `opened_panels`. Superposée, la liste se dessine par-dessus l'espace de travail, à son bord, avec une ombre. `sidebar_open` ne dépend plus de la place. Le focus d'un volet du centre et l'ouverture d'un dock ferment la liste superposée, et l'ouvrir ferme les docks superposés.

**Tests.** `test_sidebar_hides_while_it_leaves_too_little_room` devient un test de la liste superposée : déplié elle est juxtaposée, plié elle est superposée et reste ouverte, déplié de nouveau elle est juxtaposée. Un test reprend le cas du constat 2 : panneau de projet ouvert, puis liste des fils, sans que le panneau de projet ne disparaisse.

### Lot 21. Les boutons révélés au survol, visibles au toucher

**Zed (`crates/ui`).** `ButtonLike` retient le groupe de `visible_on_hover` et ne cache le bouton, au rendu, que si le pointeur principal de la fenêtre n'est pas grossier, comme `ListItem` le fait déjà pour ce qu'il révèle au survol. `IconButton`, `Button` et `Disclosure` en profitent. À la souris, rien ne change.

**Tests.** Test GPUI dans `crates/ui` : un bouton révélé par le survol d'un autre élément ne prend pas de clic à la souris tant que ce groupe n'est pas survolé, et en prend un avec un pointeur grossier.

### Correctif trouvé en vérifiant le cas sans projet

Le workspace réduit la taille enregistrée de ses docks à sa largeur quand ses bornes changent. Pendant l'image où la liste des fils s'ouvre à côté d'un iPhone Duo plié, avant de passer par-dessus, l'espace de travail ne fait que 82 points, et le panneau de projet restait ensuite à 76 points. Avec une taille minimale du centre, un dock qui ne tient pas passe par-dessus le centre, sans dépasser la largeur du workspace, donc le workspace ne réduit plus les tailles enregistrées. Le bureau garde ce comportement.

## Vérification

Chaque lot est vérifié dans le simulateur « Zed – Duo QA », plié et déplié, en reprenant les scènes des constats : sans projet, panneau de projet ouvert, puis liste des fils, puis liste à droite, puis retour.

## Avancement

| Lot | Zed | Vérifié dans le simulateur |
| --- | --- | --- |
| 19. Panneaux par-dessus l'éditeur | `c9944b7` | Déplié paysage : panneau de projet juxtaposé, agent ouvert ensuite par-dessus l'éditeur, fermé au toucher de l'éditeur. Plié : panneau de projet par-dessus l'éditeur, fermé au toucher de l'éditeur même quand l'éditeur a déjà le focus, et à l'ouverture du terminal. |
| 20. Liste des fils par-dessus l'espace de travail | `c0cbcf0` | Déplié paysage : panneau de projet ouvert, puis liste des fils par-dessus l'espace de travail, le panneau reste en place, le retour ferme la liste puis le panneau. Plié : liste par-dessus l'espace de travail, fermée au toucher de l'éditeur. |
| 21. Boutons révélés au survol, visibles au toucher | `179fc05` | Déplié paysage et plié : « + » et « … » visibles sur chaque en-tête de projet de la liste des fils, et un toucher simple sur « … » ouvre le menu du projet. Liste passée à droite en plié : elle reste visible, par-dessus l'espace de travail. |
| Correctif : tailles des docks conservées | `fa1b915` | Déplié paysage sans projet : panneau de projet à 240 points après des ouvertures de la liste des fils en plié, liste à gauche puis à droite par-dessus l'espace de travail, panneau en place, retours dans l'ordre, sans panique dans la console. Plié sans projet (version précédant le correctif) : panneau de projet, liste des fils, passage à droite et retour. |
