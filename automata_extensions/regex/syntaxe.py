"""Expressions régulières : analyse syntaxique et construction de Thompson.

Syntaxe acceptée :
  - un symbole : tout caractère qui n'est pas un caractère réservé ;
  - ``\\`` suivi d'un caractère : ce caractère, pris comme un symbole ;
  - ``|`` : union ; ``*``, ``+``, ``?`` : étoile, plus, option ;
  - la concaténation est implicite ; les parenthèses regroupent ;
  - ``ε`` ou ``()`` : le mot vide ; ``∅`` : le langage vide.
Priorités : ``*``, ``+``, ``?`` puis concaténation puis ``|``.
Une expression vide, ou une alternative vide (``a|``), est une erreur.
"""

from dataclasses import dataclass
from typing import Dict, FrozenSet, Optional, Set, Tuple

RESERVES = frozenset('|*+?()\\ε∅')


@dataclass(frozen=True)
class Symbol:
    """Un symbole de l'alphabet."""
    letter: str


@dataclass(frozen=True)
class Epsilon:
    """Le mot vide."""


@dataclass(frozen=True)
class Empty:
    """Le langage vide."""


@dataclass(frozen=True)
class Concat:
    """Concaténation de deux facteurs ou plus, dans l'ordre."""
    factors: Tuple


@dataclass(frozen=True)
class Alternative:
    """Union de deux branches ou plus."""
    branches: Tuple


@dataclass(frozen=True)
class Star:
    """Étoile de Kleene : zéro répétition ou plus."""
    inner: object


@dataclass(frozen=True)
class Plus:
    """Une répétition ou plus."""
    inner: object


@dataclass(frozen=True)
class Option:
    """Zéro ou une occurrence."""
    inner: object


class _Analyseur:
    """Analyseur par descente récursive."""

    def __init__(self, texte: str):
        self.texte = texte
        self.pos = 0

    def courant(self) -> Optional[str]:
        if self.pos < len(self.texte):
            return self.texte[self.pos]
        return None

    def analyser(self):
        noeud = self.alternative()
        if self.pos < len(self.texte):
            raise ValueError(
                f"Parenthèse fermante sans ouvrante à la position {self.pos}."
            )
        return noeud

    def alternative(self):
        branches = [self.concatenation()]
        while self.courant() == '|':
            self.pos += 1
            branches.append(self.concatenation())
        if len(branches) == 1:
            return branches[0]
        return Alternative(tuple(branches))

    def concatenation(self):
        facteurs = []
        while self.courant() not in (None, '|', ')'):
            facteurs.append(self.repetition())
        if not facteurs:
            raise ValueError(f"Opérande manquant à la position {self.pos}.")
        if len(facteurs) == 1:
            return facteurs[0]
        return Concat(tuple(facteurs))

    def repetition(self):
        noeud = self.atome()
        while self.courant() in ('*', '+', '?'):
            operateur = self.courant()
            self.pos += 1
            if operateur == '*':
                noeud = Star(noeud)
            elif operateur == '+':
                noeud = Plus(noeud)
            else:
                noeud = Option(noeud)
        return noeud

    def atome(self):
        c = self.courant()
        debut = self.pos
        if c in ('*', '+', '?'):
            raise ValueError(
                f"Opérateur {c!r} sans opérande à la position {self.pos}."
            )
        if c == '(':
            self.pos += 1
            if self.courant() == ')':
                self.pos += 1
                return Epsilon()
            noeud = self.alternative()
            if self.courant() != ')':
                raise ValueError(
                    f"Parenthèse ouvrante à la position {debut} jamais fermée."
                )
            self.pos += 1
            return noeud
        if c == '\\':
            if self.pos + 1 >= len(self.texte):
                raise ValueError(
                    f"Échappement en fin d'expression à la position {debut}."
                )
            self.pos += 2
            return Symbol(self.texte[debut + 1])
        self.pos += 1
        if c == 'ε':
            return Epsilon()
        if c == '∅':
            return Empty()
        return Symbol(c)


def parse_regex(texte: str):
    """Analyse `texte` et renvoie l'arbre syntaxique de l'expression.

    Lève une ValueError, avec la position de l'erreur, si l'expression est
    mal formée.

    Complexité : O(n) en temps, n étant la longueur de `texte` (chaque
    caractère est lu une seule fois). La profondeur de récursion est
    proportionnelle à l'imbrication des parenthèses.
    """
    return _Analyseur(texte).analyser()


def regex_symbols(noeud) -> FrozenSet[str]:
    """Renvoie l'ensemble des symboles qui apparaissent dans l'arbre."""
    if isinstance(noeud, Symbol):
        return frozenset({noeud.letter})
    if isinstance(noeud, (Epsilon, Empty)):
        return frozenset()
    if isinstance(noeud, Concat):
        enfants = noeud.factors
    elif isinstance(noeud, Alternative):
        enfants = noeud.branches
    else:
        enfants = (noeud.inner,)
    return frozenset().union(*[regex_symbols(e) for e in enfants])


def thompson(
    noeud
) -> Tuple[Set[str], Dict[str, Dict[str, Set[str]]], str, str]:
    """Construit l'automate de Thompson d'un arbre d'expression régulière.

    Renvoie (états, transitions, état initial, état final). Les états
    s'appellent q0, q1, ... dans l'ordre de création : les états des
    sous-expressions sont créés avant ceux qu'on ajoute autour d'elles.
    La clé '' désigne une transition epsilon. L'automate a un seul état
    final, sans transition sortante, et son état initial n'a aucune
    transition entrante.

    Complexité : O(n) en temps et en espace, n étant la taille de l'arbre :
    chaque noeud ajoute au plus 2 états et 4 transitions.
    """
    transitions: Dict[str, Dict[str, Set[str]]] = {}

    def nouvel_etat() -> str:
        nom = f'q{len(transitions)}'
        transitions[nom] = {}
        return nom

    def relier(origine: str, lettre: str, cible: str) -> None:
        transitions[origine].setdefault(lettre, set()).add(cible)

    def construire(n) -> Tuple[str, str]:
        if isinstance(n, Symbol):
            debut, fin = nouvel_etat(), nouvel_etat()
            relier(debut, n.letter, fin)
            return debut, fin
        if isinstance(n, Epsilon):
            debut, fin = nouvel_etat(), nouvel_etat()
            relier(debut, '', fin)
            return debut, fin
        if isinstance(n, Empty):
            return nouvel_etat(), nouvel_etat()
        if isinstance(n, Concat):
            morceaux = [construire(f) for f in n.factors]
            for (_, fin), (debut, _) in zip(morceaux, morceaux[1:]):
                relier(fin, '', debut)
            return morceaux[0][0], morceaux[-1][1]
        if isinstance(n, Alternative):
            morceaux = [construire(b) for b in n.branches]
            debut, fin = nouvel_etat(), nouvel_etat()
            for debut_b, fin_b in morceaux:
                relier(debut, '', debut_b)
                relier(fin_b, '', fin)
            return debut, fin
        debut_i, fin_i = construire(n.inner)
        debut, fin = nouvel_etat(), nouvel_etat()
        relier(debut, '', debut_i)
        relier(fin_i, '', fin)
        if isinstance(n, (Star, Plus)):
            relier(fin_i, '', debut_i)
        if isinstance(n, (Star, Option)):
            relier(debut, '', fin)
        return debut, fin

    initial, final = construire(noeud)
    return set(transitions), transitions, initial, final
