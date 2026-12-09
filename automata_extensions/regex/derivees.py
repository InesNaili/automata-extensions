"""Dérivées de Brzozowski d'expressions régulières.

La dérivée d'une expression r par une lettre a est une expression qui
reconnaît le langage a⁻¹L(r) = { w | aw ∈ L(r) } : ce qui reste à lire après
avoir lu a. Un mot appartient au langage si, après l'avoir dérivé lettre par
lettre, l'expression obtenue reconnaît le mot vide.
"""

from .expressions import (
    alternative, concatenation, contient_epsilon, etoile,
)
from .syntaxe import (
    Alternative, Concat, Empty, Epsilon, Option, Plus, Star, Symbol,
)

# Nom donné dans le cahier des charges (§2.3) : « nullable ».
nullable = contient_epsilon


def derivative(noeud, lettre: str):
    """Renvoie la dérivée de l'expression `noeud` par la lettre `lettre`.

    Règles (ν(r) : « r reconnaît le mot vide ») :
      D_a(∅) = D_a(ε) = ∅ ;  D_a(b) = ε si b = a, sinon ∅ ;
      D_a(r|s) = D_a(r) | D_a(s) ;
      D_a(rs) = D_a(r)s, plus D_a(s) si ν(r) ;
      D_a(r*) = D_a(r)r* ;  D_a(r+) = D_a(r)r* ;  D_a(r?) = D_a(r).
    Le résultat est simplifié avec `concatenation`, `alternative` et
    `etoile` : ∅ absorbe, ε est neutre, pas de doublons.

    Paramètres
    ----------
    noeud : arbre d'expression (voir `parse_regex`)
        L'expression à dériver.
    lettre : str
        Une lettre : une chaîne d'un seul caractère.

    Retourne
    --------
    arbre d'expression
        Un nouvel arbre (`Empty()` si le langage dérivé est vide).
        L'expression d'origine n'est pas modifiée.

    Lève
    ----
    ValueError
        Si `lettre` n'est pas une chaîne d'un seul caractère.

    Complexité
    ----------
    O(n²) dans le pire cas, n étant la taille de l'arbre : chaque noeud est
    visité une fois, mais la simplification d'une concaténation ou d'une
    alternative recopie ses facteurs ou ses branches.

    Références
    ----------
    Brzozowski (1964), « Derivatives of regular expressions ».
    """
    if not isinstance(lettre, str) or len(lettre) != 1:
        raise ValueError("`lettre` doit être une chaîne d'un seul caractère.")
    resultat = _deriver(noeud, lettre)
    return Empty() if resultat is None else resultat


def _deriver(noeud, lettre):
    """Méthode d'aide : comme `derivative`, mais `None` désigne ∅."""
    if isinstance(noeud, (Empty, Epsilon)):
        return None
    if isinstance(noeud, Symbol):
        return Epsilon() if noeud.letter == lettre else None
    if isinstance(noeud, Alternative):
        resultat = None
        for branche in noeud.branches:
            resultat = alternative(resultat, _deriver(branche, lettre))
        return resultat
    if isinstance(noeud, Concat):
        premier, reste = noeud.factors[0], noeud.factors[1:]
        suite = reste[0] if len(reste) == 1 else Concat(reste)
        resultat = concatenation(_deriver(premier, lettre), suite)
        if contient_epsilon(premier):
            resultat = alternative(resultat, _deriver(suite, lettre))
        return resultat
    if isinstance(noeud, Star):
        return concatenation(_deriver(noeud.inner, lettre), noeud)
    if isinstance(noeud, Plus):
        return concatenation(_deriver(noeud.inner, lettre),
                             etoile(noeud.inner))
    if isinstance(noeud, Option):
        return _deriver(noeud.inner, lettre)
    raise TypeError(f"Noeud d'expression inconnu : {noeud!r}.")


def derivative_word(noeud, mot: str):
    """Renvoie la dérivée de l'expression par un mot, lettre après lettre.

    La dérivée par le mot vide est l'expression elle-même. Le langage
    obtenu est { w | mot·w ∈ L(noeud) }.

    Complexité
    ----------
    O(|mot| · T), où T est le coût d'une dérivée (voir `derivative`).
    """
    for lettre in mot:
        noeud = derivative(noeud, lettre)
        if isinstance(noeud, Empty):
            break
    return noeud


def matches(noeud, mot: str) -> bool:
    """Indique si `mot` appartient au langage de l'expression.

    On dérive l'expression par le mot, puis on teste si le résultat
    reconnaît le mot vide.

    Complexité
    ----------
    Celle de `derivative_word`, plus O(n) pour le test final.
    """
    return nullable(derivative_word(noeud, mot))
