"""Arbres de dérivation : nœuds, feuilles et export (texte, DOT, SVG, PDF)."""

from dataclasses import dataclass
from pathlib import Path
from typing import Hashable, Iterator, Tuple, Union

from ..fa.mixins.export import (
    Chemin, _echapper_dot, _nom_affichage, convertir_dot,
)


@dataclass(frozen=True)
class Leaf:
    """Une feuille : un terminal, ou `ε` pour le mot vide."""

    symbol: str


@dataclass(frozen=True)
class Node:
    """Un nœud interne : un non-terminal et ses enfants, de gauche à droite."""

    label: Hashable
    children: Tuple[Union["Node", Leaf], ...]

    def __post_init__(self):
        enfants = tuple(self.children)
        if not all(isinstance(e, (Node, Leaf)) for e in enfants):
            raise ValueError(
                "Les enfants d'un Node sont des Node ou des Leaf.")
        object.__setattr__(self, 'children', enfants)


def _etiquette(noeud) -> str:
    if isinstance(noeud, Leaf):
        return noeud.symbol
    return _nom_affichage(noeud.label)


@dataclass(frozen=True)
class ParseTree:
    """Arbre de dérivation (immuable), de racine `root`.

    Les parcours sont itératifs : un arbre très profond (un mot de
    plusieurs milliers de lettres) ne fait pas déborder la pile de Python.
    (L'égalité et le hachage de deux arbres, eux, sont récursifs.)
    """

    root: Node

    def __post_init__(self):
        if not isinstance(self.root, Node):
            raise ValueError("La racine d'un arbre de dérivation est un Node.")

    def _preordre(self) -> Iterator[Union[Node, Leaf]]:
        pile = [self.root]
        while pile:
            noeud = pile.pop()
            yield noeud
            if isinstance(noeud, Node):
                pile.extend(reversed(noeud.children))

    @property
    def word(self) -> str:
        """Le mot lu aux feuilles, de gauche à droite (`ε` est ignoré).

        Complexité : O(n), n étant le nombre de nœuds.
        """
        return ''.join(n.symbol for n in self._preordre()
                       if isinstance(n, Leaf) and n.symbol != 'ε')

    @property
    def size(self) -> int:
        """Le nombre de nœuds (feuilles comprises). Complexité : O(n)."""
        return sum(1 for _ in self._preordre())

    @property
    def height(self) -> int:
        """La longueur (en arêtes) du plus long chemin de la racine à une
        feuille. Complexité : O(n)."""
        hauteur = 0
        pile = [(self.root, 0)]
        while pile:
            noeud, profondeur = pile.pop()
            hauteur = max(hauteur, profondeur)
            if isinstance(noeud, Node):
                pile.extend((e, profondeur + 1) for e in noeud.children)
        return hauteur

    def to_text(self) -> str:
        """Écrit l'arbre en retrait, une ligne par nœud.

        Exemple (grammaire S -> aS | bA, A -> ε, mot « ab ») ::

            S
            ├── a
            └── S
                ├── b
                └── A
                    └── ε

        Complexité : O(n).
        """
        lignes = [_etiquette(self.root)]
        pile = [(e, '', i == len(self.root.children) - 1)
                for i, e in reversed(list(enumerate(self.root.children)))]
        while pile:
            noeud, prefixe, dernier = pile.pop()
            lignes.append(prefixe + ('└── ' if dernier else '├── ')
                          + _etiquette(noeud))
            if isinstance(noeud, Node):
                sous_prefixe = prefixe + ('    ' if dernier else '│   ')
                n = len(noeud.children)
                for i in reversed(range(n)):
                    pile.append((noeud.children[i], sous_prefixe, i == n - 1))
        return '\n'.join(lignes) + '\n'

    def __str__(self) -> str:
        return self.to_text()

    def to_dot(self) -> str:
        """Renvoie la description Graphviz (DOT) de l'arbre.

        Les nœuds sont numérotés dans l'ordre d'un parcours en profondeur
        (n0 est la racine). Les non-terminaux sont des cercles, les feuilles
        du texte simple, et `ordering=out` garde l'ordre des enfants.

        Complexité : O(n).
        """
        noeuds, aretes = [], []
        pile = [(self.root, None)]
        while pile:
            noeud, parent = pile.pop()
            numero = len(noeuds)
            noeuds.append(noeud)
            if parent is not None:
                aretes.append((parent, numero))
            if isinstance(noeud, Node):
                pile.extend((e, numero) for e in reversed(noeud.children))
        lignes = ['digraph arbre {', '    ordering=out;',
                  '    node [shape=circle];']
        for numero, noeud in enumerate(noeuds):
            etiquette = _echapper_dot(_etiquette(noeud))
            forme = ', shape=plaintext' if isinstance(noeud, Leaf) else ''
            lignes.append(f'    n{numero} [label="{etiquette}"{forme}];')
        lignes += [f'    n{p} -> n{e};' for p, e in aretes]
        lignes.append('}')
        return '\n'.join(lignes) + '\n'

    def export_dot(self, chemin: Chemin) -> None:
        """Écrit la description DOT dans le fichier `chemin` (UTF-8)."""
        Path(chemin).write_text(self.to_dot(), encoding='utf-8')

    def export_svg(self, chemin: Chemin) -> None:
        """Écrit le dessin de l'arbre au format SVG (Graphviz requis).

        Lève une RuntimeError si le programme `dot` est introuvable.
        """
        convertir_dot(self.to_dot(), chemin, 'svg')

    def export_pdf(self, chemin: Chemin) -> None:
        """Écrit le dessin de l'arbre au format PDF (Graphviz requis).

        Lève une RuntimeError si le programme `dot` est introuvable.
        """
        convertir_dot(self.to_dot(), chemin, 'pdf')
