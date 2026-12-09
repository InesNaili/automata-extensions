# Algorithmes et complexité
 
Ce document explique, pour chaque famille d'algorithmes de `automata_extensions`, l'idée de la méthode, sa complexité et les cas limites traités. Les numéros renvoient au cahier des charges du sujet (§4.1). Les complexités sont aussi écrites dans les docstrings.
 
**Notations**
 
| Symbole | Sens |
|---|---|
| `\|Q\|` | nombre d'états |
| `\|E\|` | nombre de transitions |
| `\|Σ\|` | taille de l'alphabet |
| `\|Q1\|`, `\|Q2\|` | nombre d'états des deux automates d'une opération binaire |
| `\|mot\|` | longueur du mot lu |
| `\|M\|` | nombre d'éléments d'un monoïde |
| `\|P\|`, `\|N\|` | nombre de règles et de non-terminaux d'une grammaire |
| `n` | taille d'un arbre (expression régulière, arbre de dérivation) |
 
**Principe commun.** Les algorithmes de parcours sont écrits une seule fois dans `AnalyseMixin` et s'appuient sur `_successors(état)`, propre à chaque type d'automate. Les parcours en profondeur sont **itératifs** (une pile explicite) : ils ne dépendent donc pas de la limite de récursion de Python. Une méthode ne modifie jamais l'automate : elle renvoie un nouvel objet.
 
---
 
## 1. Parcours et accessibilité
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 1, 2, 17 | `dfs`, `dfs_recursive`, `bfs`, `bfs_levels`, `reachable_states_from` | Parcours depuis un état en visitant les successeurs par ordre trié (résultat reproductible). `bfs_levels` regroupe les états par distance à l'état de départ. | O(\|Q\| + \|E\|) |
| 3, 4 | `accessible_states`, `is_accessible` | Ensemble des états atteints par un parcours depuis l'état initial. | O(\|Q\| + \|E\|) |
| 5, 6 | `coaccessible_states`, `is_coaccessible` | On part des états finaux et on remonte les prédécesseurs. | O(\|Q\| (\|Q\| + \|E\|)) |
| 7, 8, 9 | `useful_states`, `trim`, `is_trim` | Utiles = accessibles ∩ coaccessibles. `trim` ne garde que les états utiles et les transitions entre eux. | O(\|Q\| (\|Q\| + \|E\|)) |
| 10 | `strongly_connected_components` | Deux parcours (type Kosaraju) : un parcours de l'automate, puis un parcours du graphe inversé dans l'ordre de fin. | O(\|Q\| + \|E\|) |
| 11, 12 | `has_cycle`, `has_cycle_from` | Parcours en profondeur où chaque état est « en cours » ou « terminé ». Un cycle apparaît quand on retombe sur un état en cours. | O(\|Q\| + \|E\|) |
| 18 | `predecessor_states` | Les états qui ont une transition vers l'état donné. | O(\|Q\| + \|E\|) |
| 19 | `induced_subautomaton` | Restriction à un ensemble d'états, avec vérification des arguments. | O(\|Q\| + \|E\|) |
 
**Cas limites**
- L'état initial est toujours accessible, et un état final est toujours coaccessible.
- Un **losange** (un état atteint par deux chemins) n'est pas un cycle : c'est pour cela qu'un état « terminé » est distingué d'un état « en cours ».
- Une boucle sur un état est un cycle, et une transition ε compte comme une transition.
- `trim` sur un langage vide garde seulement l'état initial, sans état final (choix provisoire, question posée au professeur).
 
**Point faible connu.** `coaccessible_states` appelle `_predecessors`, qui parcourt tous les états à chaque appel : d'où O(\|Q\| (\|Q\| + \|E\|)) au lieu des O(\|Q\| + \|E\|) du cours. On pourrait calculer une seule fois le dictionnaire des prédécesseurs. Choix assumé : version simple et lisible, sans optimisation prématurée.
 
---
 
## 2. Langage, simulation et décisions
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 13 | `is_empty` | Le langage est vide si aucun état accessible n'est final. | O(\|Q\| + \|E\|) |
| 14 | `is_finite`, `is_infinite` | Le langage est infini s'il existe un **cycle formé d'états utiles** : il se répète autant de fois qu'on veut sur un chemin qui mène à un état final. | O(\|Q\| (\|Q\| + \|E\|)) |
| 15, 16 | `accepte`, `trace`, `run` | Simulation lettre par lettre. Sur un automate non déterministe, on suit l'ensemble des états actifs (ε-fermeture comprise). | O(\|mot\| (\|Q\| + \|E\|)) |
| 20 | `is_complete` | Chaque état a une transition pour chaque lettre. | O(\|Q\| \|Σ\|) |
| 21 | `complete` | Ajout d'un état puits et des transitions manquantes. | O(\|Q\| \|Σ\|) |
| 22 | `complement` | **Compléter d'abord**, puis échanger états finaux et non finaux. | O(\|Q\| \|Σ\|) |
| 38 | `is_universal` | Le complément est vide. | O(\|Q\| \|Σ\|) |
 
**Cas limites**
- Le langage vide est fini. Un cycle dans un puits, ou un cycle inaccessible, ne rend pas le langage infini : c'est pourquoi `has_cycle` ne suffit pas pour `is_infinite`.
- Oublier de compléter avant d'échanger les états finaux est l'erreur classique du complément (§4.9 du sujet).
- Un mot qui bloque sur un automate partiel est refusé ; la trace s'arrête alors avant la fin du mot.
- Sur un automate non déterministe, la trace est un tuple d'**ensembles** d'états.
 
---
 
## 3. Produit et relations entre langages
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 23 | `product(autre, condition)` | Les états sont des couples (état de A, état de B). On part du couple des états initiaux et on ne crée que les couples **atteignables** (construction paresseuse). Un couple est final selon `condition(x, y)`. | O(\|Q1\| \|Q2\| \|Σ\|) |
| 42, 43, 44 | `union`, `intersection`, `difference` | Produit avec la condition `x ou y`, `x et y`, `x et non y`. | O(\|Q1\| \|Q2\| \|Σ\|) |
| 24 | `language_subset` | L1 ⊆ L2 si L1 \ L2 est vide. | O(\|Q1\| \|Q2\| \|Σ\|) |
| 25 | `language_equals`, `is_equivalent` | Double inclusion. | O(\|Q1\| \|Q2\| \|Σ\|) |
| — | `language_disjoint` | L1 ∩ L2 est vide. | O(\|Q1\| \|Q2\| \|Σ\|) |
| 26 | `find_isomorphism`, `is_isomorphic` | On associe les états en parcourant les deux automates en parallèle depuis les états initiaux, et on s'arrête dès que la correspondance est incohérente. Chaque transition est comparée une fois. | O(\|Q\| \|Σ\|) |
| — | `distinguishing_word` | Parcours en largeur du produit jusqu'au premier couple où un seul état est final : le mot est le plus court possible, et le premier dans l'ordre alphabétique parmi les plus courts. | O(\|Q1\| \|Q2\| \|Σ\|) |
 
**Cas limites**
- Les deux automates sont d'abord **complétés** : un mot absent d'un automate partiel doit être traité comme un mot refusé.
- Les alphabets doivent être identiques : sinon `ValueError`.
- Pour l'isomorphisme, seules les parties **accessibles** sont comparées, et les automates ne sont pas complétés : une transition absente d'un côté doit l'être de l'autre. Comparer aussi les états inaccessibles reviendrait à tester l'isomorphisme de graphes quelconques, bien plus difficile.
- Deux automates isomorphes reconnaissent le même langage, mais deux automates équivalents ne sont pas forcément isomorphes (ils peuvent avoir des tailles différentes).
- Deux automates **minimaux complets** d'un même langage sont toujours isomorphes.
 
---
 
## 4. Minimisation
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 29 | `distinguishable_pairs` | Raffinement itératif : un couple est distinguable s'il sépare un état final d'un non final, ou si une même lettre mène à un couple distinguable. Au plus \|Q\| passages. | O(\|Q\|³ \|Σ\|) |
| 30 | `equivalence_classes` | Deux états non distinguables sont équivalents : on regroupe. | O(\|Q\|³ \|Σ\|) |
| 31 | `is_minimal` | Tous les états sont accessibles, chaque classe contient un seul état et, pour un automate incomplet, aucun état n'est « mort » (non coaccessible). | O(\|Q\|³ \|Σ\|) |
| 32 | `minimize` | On retire les états inaccessibles, on complète, puis on fusionne chaque classe d'équivalence en un seul état. Si l'automate de départ était incomplet, le résultat est émondé. | O(\|Q\|³ \|Σ\|) |
| 50 | `brzozowski_automaton` | Renverser, déterminiser, renverser, déterminiser. Le résultat est l'automate minimal complet. | exponentielle au pire (deux déterminisations) |
 
**Cas limites**
- Un état inaccessible rend l'automate non minimal, même s'il est seul de sa classe.
- Un automate complet peut avoir un seul état puits et rester minimal.
- `brzozowski_automaton` et `minimize` doivent donner le même langage avec le même nombre d'états (deux automates minimaux complets d'un même langage sont isomorphes) : les tests comparent les deux.
 
---
 
## 5. Non-déterminisme et opérations sur les langages
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 33 | `is_deterministic` | Pas de transition ε, et au plus un état d'arrivée par (état, lettre). Un automate incomplet peut être déterministe. | O(\|E\|) |
| 34 | `epsilon_closure`, `epsilon_closure_set` | États atteignables en suivant seulement des transitions ε (l'état lui-même est inclus). | O(\|Q\| + \|E\|) |
| 35, 52 | `determinize` | Construction par sous-ensembles : l'état de départ est l'ε-fermeture de l'état initial, et on ne construit que les sous-ensembles atteignables. | O(2^\|Q\| \|Σ\| (\|Q\| + \|E\|)) au pire |
| 36 | `reverse` | Inversion des transitions, échange des états initiaux et finaux (wrapper de la bibliothèque). Le résultat est non déterministe. | linéaire |
| 37 | `remove_epsilon_transitions` | Pour chaque état, on propage les transitions via les ε-fermetures. | O(\|Q\| \|Σ\| (\|Q\| + \|E\|)) |
| 45 | `concatenate` | Transitions ε des états finaux de A vers l'état initial de B. | O(\|Q1\| + \|Q2\| + \|E1\| + \|E2\|) |
| 46 | `star` | Nouvel état initial et final, transitions ε en boucle. | O(\|Q\| + \|E\|) |
| 47 | `quotient_gauche` | `u⁻¹L` : on lit `u` depuis l'état initial et on change l'état initial. | O(\|Q\| \|Σ\| + \|u\|) |
| 48 | `quotient_droit` | `L·u⁻¹` : les états finaux deviennent ceux depuis lesquels la lecture de `u` mène à un état final. | O(\|Q\| (\|Σ\| + \|u\|)) |
 
**Cas limites**
- Le nombre d'états de `determinize` peut être exponentiel : le langage « la 3ᵉ lettre avant la fin est `a` » a besoin de 2³ = 8 états, et plus généralement 2ᵏ pour la k-ième lettre avant la fin. Un test le vérifie.
- `reverse` utilise `NFA.from_dfa` puis le `reverse` de la bibliothèque. Un automate déterministe partiel est accepté.
- Le quotient à droite est construit directement (et non par `reverse`) pour que le résultat reste déterministe.
 
---
 
## 6. Expressions régulières
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| — | `parse_regex` | Analyseur récursif descendant. Grammaire : alternative < concaténation < répétition (`*`, `+`, `?`) < atome. Les erreurs donnent la position. | O(n), n = longueur du texte |
| 51 | `from_regex_thompson` | Chaque nœud de l'arbre ajoute au plus 2 états et 4 transitions : symbole, alternative, concaténation (transition ε), étoile. | O(n) |
| 49 | `derivative`, `derivative_word`, `matches`, `nullable` | La dérivée de `r` par `a` reconnaît ce qui reste à lire après `a`. Un mot est reconnu si sa dérivée contient le mot vide. Les constructeurs simplifiants gardent les expressions courtes. | O(n²) par dérivée |
| 39 | `eliminate_state` | On supprime un état `k` en recollant, pour chaque couple (i, j) : `R_ij ∪ R_ik · R_kk* · R_kj`. | O(\|Q\|²) opérations d'expressions |
| 53 | `to_gnfa`, `to_regex` | Automate généralisé avec un état initial et un état final uniques, puis élimination des états un par un. | O(\|Q\|³) opérations d'expressions |
| 54, 57, 58 | `arden`, `resoudre_systeme`, `to_regex_arden` | `X = A·X ∪ B` a pour plus petite solution `A*·B`. Un système est résolu par Gauss-Jordan : une équation par état, une inconnue éliminée à la fois. | O(m³) opérations d'expressions pour m inconnues |
 
**Cas limites**
- La **taille** des expressions obtenues peut croître de façon exponentielle (c'est le cas dans le pire cas pour les deux conversions). L'écriture est minimisée : parenthèses seulement quand c'est nécessaire.
- `∅` est représenté par `Empty`, ε par `Epsilon`. Les constructeurs simplifient : `∅·r = ∅`, `ε·r = r`, `r|r = r`, `(r*)* = r*`.
- Les caractères réservés `| * + ? ( ) \ ε ∅` ne sont pas utilisables comme symboles.
- `to_regex` et la méthode d'Arden ne gèrent que des symboles d'un seul caractère.
- Les deux conversions donnent des expressions différentes d'un même langage : les tests les comparent avec le module `re` de Python sur tous les mots courts.
 
---
 
## 7. Export graphique
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 40 | `to_dot`, `export_dot` | Texte Graphviz. Les états et les transitions sont triés, donc le résultat est identique d'un lancement à l'autre. Les transitions parallèles sont fusionnées sur une seule arête (`a,b`). | O(\|Q\| log \|Q\| + \|E\| log \|E\|) |
| 41 | `to_tikz`, `export_tikz`, `export_svg`, `export_pdf` | TikZ : disposition en grille. SVG et PDF : le programme `dot` de Graphviz convertit le texte DOT. | celle de `to_dot`, plus le temps de `dot` |
 
**Cas limites**
- Les caractères spéciaux (`"`, `\`, `_`, `&`...) sont échappés, pour DOT comme pour LaTeX.
- Si `dot` est introuvable, `export_svg` et `export_pdf` lèvent une `RuntimeError` avec un message clair, sans créer de fichier.
- Les noms d'états de type ensemble ou tuple (obtenus par déterminisation ou produit) sont écrits de façon lisible.
 
---
 
## 8. Algèbre : Myhill–Nerode, monoïdes, morphismes
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 59 | `myhill_nerode_classes` | Deux mots sont équivalents si leurs quotients à gauche sont égaux. Chaque classe est désignée par son plus petit mot (le plus court, puis le premier dans l'ordre alphabétique). | O(\|Q\|³ \|Σ\|), plus O(\|Q\| \|Σ\|) par quotient |
| 60 | `residual_automaton` | Les états sont les quotients `u⁻¹L`. Transition `u⁻¹L → (ua)⁻¹L` ; un état est final s'il contient le mot vide. Le résultat est l'automate minimal. | O(\|Q\|³ \|Σ\|) |
| 62 | `transition_monoid`, `syntactic_monoid` | Chaque mot induit une fonction des états dans les états ; ces fonctions, composées, forment un monoïde. Le monoïde **syntaxique** est celui de l'automate minimal complet. | O(\|M\| \|Σ\| \|Q\|), avec \|M\| ≤ \|Q\|^\|Q\| |
| 61 | `is_morphism`, `find_morphism` | Une fonction des états vers les états qui envoie l'état initial sur l'état initial et préserve transitions et états finaux. | O(\|Q\| \|Σ\|) |
| 61 | `is_congruence`, `quotient_automaton`, `projection` | Une partition est une congruence si deux états du même bloc vont dans le même bloc par chaque lettre, avec les mêmes états finaux. `quotient_automaton` fusionne les blocs ; `projection` envoie chaque état sur son bloc. | O(\|Q\| \|Σ\|) |
 
**Cas limites**
- Le nombre de classes de Myhill–Nerode est égal au nombre d'états de l'automate minimal complet (théorème de Myhill–Nerode).
- Le monoïde syntaxique ne dépend que du langage, pas de l'automate de départ. Pour « nombre pair de `a` », c'est Z/2, avec 2 éléments.
- Un morphisme *strict* garantit des langages égaux ; un morphisme non strict garantit seulement L(A) ⊆ L(B).
- Avec les classes d'équivalence d'un automate complet, `quotient_automaton` redonne l'automate minimal.
 
---
 
## 9. Grammaires et arbres de dérivation
 
| N° | Méthode | Idée | Complexité |
|---|---|---|---|
| 55 | `to_grammar` | États = non-terminaux. Transition `q -a-> r` = règle `q → a r`, état final = règle `q → ε`. Les transitions ε sont supprimées d'abord. | O(\|Q\| + \|E\|) |
| 55 | `to_nfa` | Règle `A → aB` = transition `A -a-> B` ; règle `A → a` = transition vers un état final supplémentaire ; règle `A → ε` = état final. | O(\|N\| + \|P\|) |
| 55 | `generates` | Simulation : on suit l'ensemble des non-terminaux possibles. | O(\|mot\| \|P\|) |
| 56 | `derivation`, `derive` | Calcul à rebours des non-terminaux qui peuvent produire chaque suffixe, puis choix, de gauche à droite, de la première règle qui reste utile. | O(\|mot\| \|P\|) |
| 56 | `parse` | Arbre construit à partir de la dérivation. | O(\|mot\| \|P\|) |
| 56 | `count_derivations` | Comptage par programmation dynamique : une valeur > 1 signale une grammaire ambiguë. | O(\|mot\| \|P\|) opérations sur des entiers |
| 56 | `ParseTree.word`, `size`, `height`, `to_text`, `to_dot` | Parcours itératifs de l'arbre. | O(n) |
 
**Cas limites**
- Pour une grammaire linéaire à droite, un seul non-terminal est présent à chaque étape : la dérivation gauche et la dérivation droite sont **identiques** (`leftmost_derivation` et `rightmost_derivation` sont des alias de `derive`).
- Si plusieurs dérivations existent, on choisit toujours la première règle dans un ordre fixe : le résultat est le même à chaque lancement.
- Un mot non engendré donne `None` (`parse`, `derive`) ou 0 (`count_derivations`).
- Les parcours de l'arbre sont itératifs : un mot de 3000 lettres ne fait pas déborder la pile (vérifié dans les tests).
 
---
 
## 10. Récapitulatif des coûts dominants
 
| Famille | Coût | Remarque |
|---|---|---|
| Parcours, accessibilité, cycles, composantes | linéaire, O(\|Q\| + \|E\|) | |
| Coaccessibilité, trim, langage infini | O(\|Q\| (\|Q\| + \|E\|)) | améliorable en linéaire |
| Complétion, complément | O(\|Q\| \|Σ\|) | |
| Produit, union, intersection, différence, inclusion, égalité | O(\|Q1\| \|Q2\| \|Σ\|) | |
| Minimisation | O(\|Q\|³ \|Σ\|) | l'algorithme de Hopcroft ferait O(\|Σ\| \|Q\| log \|Q\|) |
| Déterminisation, automate de Brzozowski | exponentielle au pire | seuls les sous-ensembles atteignables sont construits |
| Conversion automate → expression | O(\|Q\|³) opérations d'expressions | l'expression peut devenir exponentielle |
| Simulation d'un mot | O(\|mot\| (\|Q\| + \|E\|)) | |
| Grammaires : reconnaissance, dérivation, comptage | O(\|mot\| \|P\|) | |
 
## Références
 
- Hopcroft, Motwani, Ullman, *Introduction to Automata Theory, Languages, and Computation*.
- Sipser, *Introduction to the Theory of Computation*.
- Brzozowski, J. A. (1964), « Derivatives of regular expressions », *Journal of the ACM*.
- Pin, J.-É., *Mathematical Foundations of Automata Theory*.
 