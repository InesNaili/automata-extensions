# automata-extensions

Extensions pédagogiques pour [`automata-lib`](https://github.com/caleb531/automata) **9.2.0** : algorithmes sur les automates finis, relations entre langages, export graphique, expressions régulières, équations de langages, grammaires régulières, monoïdes et morphismes.

> **Documentation complète de toutes les classes et fonctions, avec un exemple exécuté pour chacune : [`docs/documentation_automata_extensions.pdf`](docs/documentation_automata_extensions.pdf).**

> Projet pédagogique, L2 MIN, Université Grenoble Alpes (UGA, Valence), 2026. La bibliothèque `automata-lib` n'est **jamais modifiée** : les extensions sont ajoutées dans un paquet séparé, `automata_extensions`, par héritage et mixins.

## Sommaire

1. [Fonctionnalités](#1-fonctionnalités)
2. [Installation](#2-installation)
3. [Démarrage rapide](#3-démarrage-rapide)
4. [Exemples](#4-exemples)
5. [Architecture](#5-architecture)
6. [Conventions](#6-conventions)
7. [Tests](#7-tests)
8. [Limites connues](#8-limites-connues)
9. [Références](#9-références)
10. [Licence et remerciements](#10-licence-et-remerciements)

---

## 1. Fonctionnalités

Le cahier des charges comporte 62 points en trois niveaux. Tous sont implémentés et testés. La colonne « N° » renvoie à la numérotation du sujet (§4.1).

Pour chaque algorithme, le principe, la complexité et les références sont détaillés dans [`docs/algorithmes.md`](docs/algorithmes.md).

Les algorithmes de ce tableau sont des méthodes de `ExtendedDFA` (automate déterministe) et, quand c'est précisé, de `ExtendedNFA` (non déterministe) ou `ExtendedGNFA` (généralisé).

### Parcours et structure du graphe

| N° | Méthode | Rôle |
|---|---|---|
| 1, 2 | `dfs`, `dfs_recursive`, `bfs`, `bfs_levels` | parcours en profondeur (itératif et récursif) et en largeur |
| 3, 4 | `accessible_states`, `is_accessible` | états accessibles depuis l'état initial |
| 5, 6 | `coaccessible_states`, `is_coaccessible` | états depuis lesquels on atteint un état final |
| 7, 8, 9 | `useful_states`, `trim`, `is_trim` | états utiles, émondage |
| 10 | `strongly_connected_components`, `is_strongly_connected` | composantes fortement connexes |
| 11, 12 | `has_cycle`, `has_cycle_from` | détection de cycle (global ou depuis un état) |
| 17, 18 | `reachable_states_from`, `predecessor_states` | atteignables depuis un état, prédécesseurs d'un état |
| 19 | `induced_subautomaton` | sous-automate induit par un ensemble d'états |

### Langages, simulation et décisions

| N° | Méthode | Rôle |
|---|---|---|
| 13, 14 | `is_empty`, `is_finite`, `is_infinite` | langage vide, fini, infini |
| 15, 16 | `accepte`, `trace`, `run` | reconnaissance d'un mot, trace d'exécution (aussi sur `ExtendedNFA`) |
| 20, 21, 22 | `is_complete`, `complete`, `complement` | complétion avec un puits, complément |
| 23 | `product` | produit cartésien (couples atteignables seulement) |
| 24, 25, 38 | `language_subset`, `language_equals`, `language_disjoint`, `is_universal` | inclusion, égalité, disjonction, universalité |
| 26 | `is_isomorphic`, `find_isomorphism` | isomorphisme (comparaison modulo renommage des états) |
| 27, 28 | `is_prefix_closed`, `largest_prefix_closed_sublanguage` | langage préfixe clos |
| — | `distinguishing_word` | mot qui sépare deux automates non équivalents |

### Minimisation, non-déterminisme, opérations sur les langages

| N° | Méthode | Rôle |
|---|---|---|
| 29 à 32 | `distinguishable_pairs`, `equivalence_classes`, `is_minimal`, `minimize` | états distinguables, classes, minimalité, minimisation |
| 33, 34 | `is_deterministic`, `epsilon_closure`, `epsilon_closure_set` | déterminisme, ε-fermeture (`ExtendedNFA`) |
| 35, 52 | `determinize` | construction des sous-ensembles |
| 36 | `reverse` | miroir (résultat non déterministe) |
| 37 | `has_epsilon_transitions`, `remove_epsilon_transitions` | suppression des transitions ε |
| 42, 43, 44 | `union`, `intersection`, `difference` | opérations ensemblistes |
| 45, 46 | `concatenate`, `star` | concaténation, étoile de Kleene (`ExtendedNFA`) |
| 47, 48 | `quotient_gauche`, `quotient_droit` | quotients par un mot |
| 50 | `brzozowski_automaton` | automate minimal par double renversement |

### Expressions régulières et équations

| N° | Fonction ou méthode | Rôle |
|---|---|---|
| 51 | `ExtendedNFA.from_regex_thompson` | expression régulière vers automate (construction de Thompson) |
| 39, 53 | `to_gnfa`, `eliminate_state`, `to_regex` | automate vers expression par élimination d'états |
| 54 | `to_regex_arden` | automate vers expression par système d'équations |
| 49 | `derivative`, `derivative_word`, `matches`, `nullable` | dérivées de Brzozowski (module `regex.derivees`) |
| 57, 58 | `arden`, `resoudre_systeme` | lemme d'Arden, systèmes d'équations rationnelles (module `regex.equations`) |
| — | `parse_regex`, `regex_symbols`, `regex_to_string` | analyseur, arbre syntaxique, écriture minimale |

### Export graphique

| N° | Méthode | Rôle |
|---|---|---|
| 40 | `to_dot`, `export_dot` | description Graphviz |
| 41 | `to_tikz`, `export_tikz`, `export_svg`, `export_pdf` | TikZ pour LaTeX, SVG et PDF (via Graphviz) |

### Algèbre et grammaires

| N° | Fonction ou méthode | Rôle |
|---|---|---|
| 59 | `myhill_nerode_classes` | classes de Myhill–Nerode |
| 60 | `residual_automaton` | automate résiduel |
| 62 | `transition_monoid`, `syntactic_monoid` | monoïde de transition et monoïde syntaxique (classe `TransitionMonoid`) |
| 61 | `is_morphism`, `find_morphism`, `is_congruence`, `quotient_automaton`, `projection` | morphismes et congruences d'automates |
| 55 | `RegularGrammar`, `to_grammar`, `to_nfa`, `generates`, `to_text` | grammaires régulières (linéaires à droite), conversion dans les deux sens |
| 56 | `parse`, `derive`, `count_derivations`, `ParseTree` | arbres de dérivation, dérivations, ambiguïté |

---

## 2. Installation

**Prérequis**

- Python 3 (développé et testé avec **Python 3.14.0**).
- `automata-lib` **9.2.0** (version exacte, indiquée dans `requirements.txt` et installée automatiquement).
- [Graphviz](https://graphviz.org/) (le programme `dot` dans le `PATH`), **seulement** pour `export_svg` et `export_pdf`. Les autres fonctionnalités n'en ont pas besoin.

**Installation en mode modifiable** (depuis la racine du projet, dans un environnement virtuel) :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

Pour les tests et la vérification du style, `python -m pip install -r requirements-dev.txt` ajoute `pytest` et `flake8`.

Sous Linux ou macOS, l'activation est `source .venv/bin/activate`.

Graphviz sous Windows : `winget install Graphviz.Graphviz`, puis vérifier avec `dot -V`.

**Vérification**

```powershell
python -c "from automata_extensions.fa import ExtendedDFA; print('ok')"
python -m pytest -q
```

---

## 3. Démarrage rapide

```python
from automata_extensions.fa import ExtendedDFA

# Mots sur {a, b} qui se terminent par « a »
automate = ExtendedDFA(
    states={'q0', 'q1'},
    input_symbols={'a', 'b'},
    transitions={
        'q0': {'a': 'q1', 'b': 'q0'},
        'q1': {'a': 'q1', 'b': 'q0'},
    },
    initial_state='q0',
    final_states={'q1'},
)

automate.accepte('ba')            # True
automate.accepte('ab')            # False
automate.trace('ba')              # ('q0', 'q0', 'q1')
automate.is_complete()            # True
automate.is_minimal()             # True
automate.complement().accepte('ba')   # False
automate.language_equals(automate)    # True
```

`ExtendedDFA` est une sous-classe de `DFA` : tout ce que fait `automata-lib` marche toujours, et les nouvelles méthodes s'y ajoutent.

---

## 4. Exemples

Chaque exemple de cette section existe aussi sous forme de scripts exécutables dans le dossier [`examples/`](examples/) :

| Script | Thème |
|---|---|
| `01_automates_de_base.py` | reconnaissance, parcours, accessibilité, `trim`, complément, minimisation |
| `02_operations_sur_les_langages.py` | union, intersection, différence, produit, comparaisons, quotients |
| `03_expressions_regulieres.py` | Thompson, déterminisation, `to_regex`, dérivées, Arden |
| `04_grammaires.py` | grammaires, dérivations, arbres, ambiguïté |
| `05_export_graphique.py` | DOT, TikZ, SVG, PDF |
| `06_algebre.py` | Myhill–Nerode, automate résiduel, congruences, monoïde syntaxique |
| `07_schemas.py` | génère les schémas de la section 4.8 dans `docs/images/` |

```powershell
python examples\01_automates_de_base.py
```

### 4.1 Expression régulière, automate et retour

```python
from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA.from_regex_thompson('(a|b)*abb', input_symbols={'a', 'b'})
nfa.accepts_input('aabb')       # True (méthode de la bibliothèque)

dfa = nfa.determinize().minimize()
dfa.to_regex()                  # expression régulière équivalente (élimination d'états)
dfa.to_regex_arden()            # idem, par le lemme d'Arden
```

### 4.2 Opérations sur les langages

```python
from automata_extensions.fa import ExtendedDFA

# Nombre pair de « a »
pair_de_a = ExtendedDFA(
    states={'p0', 'p1'}, input_symbols={'a', 'b'},
    transitions={'p0': {'a': 'p1', 'b': 'p0'}, 'p1': {'a': 'p0', 'b': 'p1'}},
    initial_state='p0', final_states={'p0'},
)
# Mots qui se terminent par « b »
fini_par_b = ExtendedDFA(
    states={'q0', 'q1'}, input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q0', 'b': 'q1'}, 'q1': {'a': 'q0', 'b': 'q1'}},
    initial_state='q0', final_states={'q1'},
)

somme = pair_de_a.union(fini_par_b)
commun = pair_de_a.intersection(fini_par_b)
reste = pair_de_a.difference(fini_par_b)

somme.accepte('b')       # True  (se termine par b)
commun.accepte('aab')    # True  (deux « a » et se termine par b)
commun.accepte('ab')     # False (un seul « a »)
reste.accepte('aa')      # True  (pair, ne se termine pas par b)

pair_de_a.language_subset(fini_par_b)       # False
pair_de_a.distinguishing_word(fini_par_b)   # un mot qui sépare les deux langages
```

Les alphabets doivent être identiques : sinon `ValueError`.

### 4.3 Dérivées de Brzozowski

```python
from automata_extensions.regex.syntaxe import parse_regex
from automata_extensions.regex.derivees import derivative, matches
from automata_extensions.regex.expressions import regex_to_string

r = parse_regex('(a|b)*abb')
matches(r, 'aabb')                                    # True
matches(r, 'abab')                                    # False
regex_to_string(derivative(parse_regex('ab*'), 'a'))  # 'b*'
```

### 4.4 Lemme d'Arden

```python
from automata_extensions.regex.equations import arden

# X = aX | b  a pour plus petite solution  X = a*b
regex_to_string(arden(parse_regex('a'), parse_regex('b')))   # 'a*b'
```

### 4.5 Grammaires et arbres de dérivation

```python
from automata_extensions.grammar import RegularGrammar

g = RegularGrammar(
    non_terminals={'S', 'A'},
    terminals={'a', 'b'},
    productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
    start_symbol='S',
)

print(g.to_text())
# S -> aS | bA
# A -> ε

g.generates('aab')          # True
g.derive('aab')             # ['S', 'aS', 'aaS', 'aabA', 'aab']
g.count_derivations('ab')   # 1  (une valeur > 1 signale une grammaire ambiguë)

print(g.parse('ab'))
# S
# ├── a
# └── S
#     ├── b
#     └── A
#         └── ε
```

Une règle `(A, 'a', B)` s'écrit `A -> aB`, `(A, 'a', None)` s'écrit `A -> a`, et `(A, '', None)` s'écrit `A -> ε`.

`g.to_nfa()` donne l'automate équivalent, et `automate.to_grammar()` fait le chemin inverse.

### 4.6 Export graphique

```python
automate.export_dot('automate.dot')
automate.export_svg('automate.svg')     # Graphviz requis
automate.export_pdf('automate.pdf')     # Graphviz requis
print(automate.to_tikz())               # code TikZ à coller dans un document LaTeX
```

Le fichier TikZ ne contient que la figure. Pour le compiler, le préambule du document LaTeX doit contenir :

```latex
\usepackage{tikz}
\usetikzlibrary{automata, positioning}
```

Si le programme `dot` est introuvable, `export_svg` et `export_pdf` lèvent une `RuntimeError` qui le dit clairement. Les arbres de dérivation s'exportent de la même façon (`arbre.export_svg('arbre.svg')`).

### 4.7 Monoïde syntaxique et morphismes

```python
monoide = automate.syntactic_monoid()
len(monoide)                      # nombre d'éléments
monoide.is_commutative()

classes = automate.myhill_nerode_classes()   # {mot représentant: quotient à gauche}
residuel = automate.residual_automaton()     # automate minimal, états nommés par leurs mots

phi = automate.find_morphism(autre)          # un morphisme ou None
automate.is_congruence(partition)            # True ou False
```

### 4.8 Schémas

Générés par `python examples\07_schemas.py` avec `export_svg`.

**Automate déterministe** : mots qui se terminent par `a`.

![Automate déterministe](docs/images/dfa_fini_par_a.svg)

**Automate non déterministe avec ε** : construction de Thompson de `(a|b)*abb`.

![Construction de Thompson](docs/images/nfa_thompson_abb.svg)

**Automate minimal** du même langage (4 états), après déterminisation et minimisation.

![Automate minimal](docs/images/dfa_minimal_abb.svg)

**Automate non minimal** (nombre pair de `a`, 4 états) et son **automate résiduel** (2 états).

![Non minimal](docs/images/dfa_pair_de_a_non_minimal.svg)
![Résiduel](docs/images/dfa_pair_de_a_residuel.svg)

**Arbre de dérivation** du mot `aab` dans la grammaire `S -> aS | bA`, `A -> ε`.

![Arbre de dérivation](docs/images/arbre_derivation_aab.svg)

---

## 5. Architecture

```
automata_extensions/
├── fa/
│   ├── base.py            ExtendedFA(AnalyseMixin, ExportMixin, ConversionMixin, FA)
│   ├── dfa.py             ExtendedDFA
│   ├── nfa.py             ExtendedNFA
│   ├── gnfa.py            ExtendedGNFA
│   ├── monoide.py         TransitionMonoid
│   └── mixins/
│       ├── analyse.py     AnalyseMixin     parcours, accessibilité, cycles
│       ├── export.py      ExportMixin      DOT, TikZ, SVG, PDF
│       └── conversion.py  ConversionMixin  automate -> GNFA, expression, grammaire
├── regex/
│   ├── syntaxe.py         arbre syntaxique, analyseur, construction de Thompson
│   ├── expressions.py     constructeurs simplifiants, écriture minimale
│   ├── derivees.py        dérivées de Brzozowski
│   └── equations.py       lemme d'Arden, systèmes d'équations
├── grammar/
│   ├── regular.py         RegularGrammar
│   └── tree.py            ParseTree, Node, Leaf
├── pda/, tm/              (réservés, vides pour l'instant)
examples/                  scripts d'exemples (01 à 07)
docs/algorithmes.md        principe et complexité des algorithmes
docs/images/               schémas générés par examples/07_schemas.py
tests/                     un fichier de tests par thème
pyproject.toml
```

**Principe.** Un *mixin* est une classe qui ne contient que des méthodes : pas de `__init__`, pas de donnée stockée. `ExtendedFA` l'assemble avec la classe de la bibliothèque. Il est placé **avant** elle dans l'héritage, donc nos méthodes sont trouvées en premier :

```python
class ExtendedFA(AnalyseMixin, ExportMixin, ConversionMixin, FA): ...
class ExtendedDFA(ExtendedFA, DFA): ...
class ExtendedNFA(ExtendedFA, NFA): ...
class ExtendedGNFA(ExtendedFA, GNFA): ...
```

L'ordre de résolution se voit avec `ExtendedDFA.__mro__`.

**Un algorithme, plusieurs types d'automates.** Les algorithmes de parcours sont écrits **une seule fois** dans `AnalyseMixin` et s'appuient sur de petites méthodes d'aide propres à chaque type d'automate (`_successors`, `_restrict_to`, `_aretes_etiquetees`). Un automate déterministe a pour transitions `{état: {lettre: état}}`, un non déterministe `{état: {lettre: {états}}}` avec la clé `''` pour ε : seul ce détail change d'un type à l'autre.

---

## 6. Conventions

- **Automates immuables.** Une méthode ne modifie jamais `self` : elle renvoie un nouvel objet de la même classe (`dfa2 = dfa.trim()`).
- **Résultats immuables.** Ensembles d'états en `frozenset`, suites en tuples, structures en classes `frozen=True` (`RegularGrammar`, `ParseTree`, `TransitionMonoid`).
- **Docstrings.** Chaque méthode a une docstring avec ses paramètres, ce qu'elle renvoie, sa **complexité** et ses exceptions.
- **Erreurs explicites.** `ValueError` pour une entrée invalide (alphabets différents, état inconnu, expression régulière mal écrite avec la position de l'erreur), `RuntimeError` si Graphviz est absent.
- **Noms.** Noms de méthodes en anglais comme dans le sujet, sauf `accepte`, `trace`, `quotient_gauche` et `quotient_droit`. Variables et commentaires en français.
- **Pas de collision silencieuse.** Pour chaque nouveau nom, on vérifie s'il existe déjà dans la bibliothèque. Quand le sujet demande notre propre version d'un algorithme qui existe (`complement`, `union`, `intersection`, `difference`, `to_regex`), c'est notre version qui est utilisée sur les `Extended...`.

---

## 7. Tests

```powershell
python -m pytest -q          # toute la suite : 1241 tests
python -m pytest tests\test_export.py -v
```

Chaque comportement est vérifié avec des valeurs **calculées à la main**. Quand c'est possible, un deuxième calcul indépendant sert d'arbitre : le module `re` de Python pour les expressions régulières, la bibliothèque `automata-lib` pour les automates, une définition brute ou une énumération exhaustive des mots courts pour les langages.

| Thème | Fichier |
|---|---|
| Automates déterministes et non déterministes (algorithmes du niveau 1 et 2) | `test_dfa_algorithms.py` |
| Analyseur et construction de Thompson | `test_regex_syntaxe.py`, `test_regex_nfa.py` |
| Export DOT, TikZ, SVG, PDF | `test_export.py` |
| Expressions, automate généralisé, élimination d'états | `test_regex_expressions.py`, `test_gnfa.py` |
| Dérivées de Brzozowski | `test_derivees.py` |
| Lemme d'Arden et systèmes | `test_arden.py` |
| Classes de Myhill–Nerode, automate résiduel | `test_nerode.py` |
| Monoïde syntaxique | `test_monoide.py` |
| Morphismes et congruences | `test_morphismes.py` |
| Grammaires régulières | `test_grammaire_reguliere.py` |
| Arbres de dérivation | `test_arbres_derivation.py` |

Les tests de SVG et de PDF sont ignorés (`skip`) si Graphviz n'est pas installé.

---

## 8. Limites connues

- Les algorithmes d'analyse (`trim`, `useful_states`, etc.) ne sont **pas adaptés** à `ExtendedGNFA` (il a un seul `final_state`). Sur cet automate, seuls `to_gnfa`, `eliminate_state` et `to_regex` sont fournis.
- `to_regex` et `to_regex_arden` ne gèrent que des symboles d'**un seul caractère**, et des étiquettes sans les caractères spéciaux `| * + ? ( )`.
- `to_grammar` lève `ValueError` si un symbole a plusieurs caractères.
- `complement`, `union`, `intersection` et `difference` n'acceptent pas les paramètres `retain_names` et `minify` de la bibliothèque (un appel avec ces paramètres lève une `TypeError`).
- Dans `ParseTree`, les parcours sont itératifs, mais l'égalité et le hachage de très grands arbres (plus de 1000 niveaux) sont récursifs.

---

## 9. Références

- Hopcroft, Motwani, Ullman, *Introduction to Automata Theory, Languages, and Computation*.
- Sipser, *Introduction to the Theory of Computation*.
- Brzozowski, J. A. (1964), « Derivatives of regular expressions », *Journal of the ACM*.
- [`docs/algorithmes.md`](docs/algorithmes.md) : explication de chaque algorithme et tableau récapitulatif des complexités.
- Documentation d'[`automata-lib`](https://caleb531.github.io/automata/).
- Sujet du projet : `projet_automata_06.pdf` (UGA, 2026).

---

## 10. Licence et remerciements

Ce projet est publié sous **licence MIT** (fichier [`LICENSE`](LICENSE)).

Il repose sur la bibliothèque [`automata-lib`](https://github.com/caleb531/automata) de **Caleb Evans**, également sous licence MIT, qui n'est jamais modifiée : ce dépôt ne contient que des extensions ajoutées par héritage. Merci à son auteur et à ses contributeurs.

## Vidéo de démonstration

La vidéo de présentation du projet (`NAILI_Ines`) est disponible :

- dans ce dépôt : [`NAILI_Ines.mp4`](NAILI_Ines.mp4)
- sur YouTube : *([lien à ajouter](https://youtu.be/mNwganjihCU))*

Le notebook utilisé pour la démonstration est [`demo_video.ipynb`](demo_video.ipynb).


## Auteur

Projet réalisé par **NAILI Ines**, L2 MIN, Université Grenoble Alpes (UGA, Valence), 2026.

Une partie du code a été écrite avec l'aide d'une IA (Claude) : chaque algorithme a été discuté, testé et validé par l'auteur.