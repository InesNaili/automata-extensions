"""Équations rationnelles : lemme d'Arden et systèmes d'équations.

Un système associé à un automate a une inconnue X_q par état : X_q est le
langage des mots qui mènent de q à un état final. Il s'écrit
    X_q = Σ a·X_r   (une transition q -a-> r)   +   ε   (si q est final).
Les coefficients sont des expressions régulières placées à gauche des
inconnues. La valeur `None` représente le langage vide.
"""

from typing import Dict, Hashable, Optional, Sequence, Tuple

from .expressions import alternative, concatenation, etoile
from .syntaxe import Empty


def arden(coefficient, constante):
    """Résout X = A·X ∪ B : la plus petite solution est X = A*·B.

    C'est le lemme d'Arden. La solution est unique si le mot vide n'est pas
    dans le langage de A ; sinon, A*·B est la plus petite solution.

    Paramètres
    ----------
    coefficient : arbre d'expression ou None
        A, le coefficient de l'inconnue (None : langage vide).
    constante : arbre d'expression ou None
        B, le terme constant (None : langage vide).

    Retourne
    --------
    arbre d'expression
        A*·B, simplifié (`Empty()` si le langage est vide).

    Complexité
    ----------
    O(n) pour des expressions de taille n.

    Références
    ----------
    Arden (1961) ; Hopcroft, Motwani & Ullman.
    """
    resultat = concatenation(etoile(coefficient), constante)
    return Empty() if resultat is None else resultat


def resoudre_systeme(
    inconnues: Sequence[Hashable],
    coefficients: Dict[Tuple[Hashable, Hashable], object],
    constantes: Dict[Hashable, object],
) -> Dict[Hashable, Optional[object]]:
    """Résout un système d'équations rationnelles X_i = Σ A_ij·X_j ∪ B_i.

    Méthode de Gauss-Jordan avec le lemme d'Arden. On traite les inconnues
    dans l'ordre donné. Pour l'inconnue X_i :
      1. on applique Arden à son équation : les coefficients A_ij (j ≠ i)
         et B_i sont précédés de A_ii* ;
      2. on remplace X_i dans toutes les autres équations par sa valeur.
    À la fin, chaque équation se réduit à X_k = B_k.

    Paramètres
    ----------
    inconnues : séquence d'identifiants
        Les inconnues, dans l'ordre d'élimination.
    coefficients : dict {(i, j): expression}
        Le coefficient A_ij de X_j dans l'équation de X_i. Les couples
        absents valent le langage vide.
    constantes : dict {i: expression}
        Le terme constant B_i de chaque équation (absent : langage vide).

    Retourne
    --------
    dict {i: expression ou None}
        La plus petite solution de chaque inconnue (`None` : langage vide).
        Les dictionnaires reçus ne sont pas modifiés.

    Complexité
    ----------
    O(m³) opérations sur les expressions, m étant le nombre d'inconnues ; la
    taille des expressions peut croître de façon exponentielle dans le pire
    cas.

    Références
    ----------
    Hopcroft, Motwani & Ullman, résolution par le lemme d'Arden.
    """
    a = {couple: noeud for couple, noeud in coefficients.items()
         if noeud is not None}
    b = {i: noeud for i, noeud in constantes.items() if noeud is not None}
    for i in inconnues:
        boucle = etoile(a.pop((i, i), None))
        for j in inconnues:
            if j != i and (i, j) in a:
                a[(i, j)] = concatenation(boucle, a[(i, j)])
        if i in b:
            b[i] = concatenation(boucle, b[i])
        for k in inconnues:
            if k == i or (k, i) not in a:
                continue
            facteur = a.pop((k, i))
            for j in inconnues:
                if j != i and (i, j) in a:
                    a[(k, j)] = alternative(
                        a.get((k, j)), concatenation(facteur, a[(i, j)]))
            if i in b:
                b[k] = alternative(b.get(k), concatenation(facteur, b[i]))
    return {i: b.get(i) for i in inconnues}
