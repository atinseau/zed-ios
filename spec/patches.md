# Registre des modifications iOS

Ces repères relient les adaptations principales à leurs commits d’origine. Pour inventorier tout l’écart d’un fork après fusion, comparer son arbre à la révision amont intégrée avec `git diff --stat <révision> HEAD`. Vérifier les comportements même si Git a fusionné un fichier sans conflit.

| Comportement | Repères dans le fork | Vérification à chaque mise à jour sensible |
| --- | --- | --- |
| Application Zed sur iOS et disposition Duo | Zed, `crates/zed/src/zed/ios`, `38803e1`, `1c6f3b4` | Compiler les deux cibles, ouvrir un projet, plier et déplier, vérifier les docks et le clavier. |
| SSH et terminal distant | Zed, `3d4b92d`, `e485e7e`, `171aa0b` | Relancer le serveur de la version, ouvrir un shell, saisir, effacer, redimensionner et reconnecter. |
| Extensions et grammaires | Zed, `0db0f66`, `59653ac` | Vérifier Pulley, installer une extension et ouvrir un fichier colorisé. |
| Saisie et accessibilité | Zed, `049aa08`, `7b7aeb9`. GPUI, `41e3f7a5`, `622027d6`, `dcf116b9` | Tester UIKit, le clavier logiciel et matériel, les éléments annoncés par VoiceOver. |
| Gestes, barres et fenêtres | GPUI, `01a42993`, `b04750ff`, `7aa9caef`, `48bf35d4` | Tests GPUI des cibles tactiles, appui long, fenêtres et test UIKit de la pile. Vérifier le menu de débordement sur Duo. |
| Aperçu Markdown | Zed, `786df3d` repris de [zed#67345](https://github.com/zed-industries/zed/pull/67345) et `aa29963` à proposer | Comparer la version intégrée en amont et tester le défilement vers un titre dès l’ouverture d’un long document. |

Conserver les adaptations liées aux contraintes de la plateforme. Proposer séparément à l’amont les améliorations générales de GPUI et de Zed, avec leurs tests. Pour une reprise de pull request, garder la référence et l’auteur. Lorsque l’amont fournit le même comportement, supprimer le code redondant lors de la fusion, conserver la couverture de test et mettre ce tableau à jour. L’historique publié des forks reste intact.
