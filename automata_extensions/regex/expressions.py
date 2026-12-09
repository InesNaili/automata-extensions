"""Construction simplifiée et écriture d'expressions régulières.

Les fonctions `concatenation`, `alternative` et `etoile` travaillent sur les
arbres de `syntaxe.py`. La valeur `None` représente le langage vide : elle
absorbe la concaténation et est neutre pour l'alternative. Le mot vide n'est
jamais écrit à l'intérieur d'une expression : `ε|x` devient `x?`, `εx`
devient `x`, `ε*` devient `ε`. Le mot vide n'apparaît donc que comme
expression entière.
"""

from .syntaxe import (
    Alternative, Concat, Empty, Epsilon, Option, Plus, RESERVES, Star, Symbol,
)


def _vide(noeud) -> bool:
    return noeud is None or isinstance(noeud, Empty)


def contient_epsilon(noeud) -> bool:
    """Indique si le langage de l'expression contient le mot vide.

    Complexité : O(n), n étant la taille de l'arbre.
    """
    if isinstance(noeud, (Epsilon, Star, Option)):
        return True
    if isinstance(noeud, Plus):
        return contient_epsilon(noeud.inner)
    if isinstance(noeud, Concat):
        return all(contient_epsilon(f) for f in noeud.factors)
    if isinstance(noeud, Alternative):
        return any(contient_epsilon(b) for b in noeud.branches)
    return False


def concatenation(gauche, droite):
    """Concatène deux expressions en les simplifiant.

    `None` (langage vide) absorbe, `ε` est neutre, et les concaténations
    sont mises à plat : (ab)c devient abc.

    Complexité : O(n) (copie des facteurs).
    """
    if _vide(gauche) or _vide(droite):
        return None
    if isinstance(gauche, Epsilon):
        return droite
    if isinstance(droite, Epsilon):
        return gauche
    facteurs = []
    for noeud in (gauche, droite):
        if isinstance(noeud, Concat):
            facteurs.extend(noeud.factors)
        else:
            facteurs.append(noeud)
    return Concat(tuple(facteurs))


def alternative(gauche, droite):
    """Réunit deux expressions en les simplifiant.

    `None` est neutre, les doublons sont supprimés, les alternatives sont
    mises à plat, et le mot vide est exprimé par une option : `a|ε` donne
    `a?`, et `a*|ε` donne `a*`. L'ordre d'apparition des branches est
    conservé.

    Complexité : O(n²) dans le pire cas (recherche des doublons).
    """
    if _vide(gauche):
        return None if _vide(droite) else droite
    if _vide(droite):
        return gauche
    branches = []
    epsilon = False
    for noeud in (gauche, droite):
        if isinstance(noeud, Alternative):
            morceaux = noeud.branches
        else:
            morceaux = (noeud,)
        for morceau in morceaux:
            if isinstance(morceau, Epsilon):
                epsilon = True
                continue
            if isinstance(morceau, Option):
                epsilon = True
                interieur = morceau.inner
                if isinstance(interieur, Alternative):
                    sous = interieur.branches
                else:
                    sous = (interieur,)
            else:
                sous = (morceau,)
            for element in sous:
                if element not in branches:
                    branches.append(element)
    if not branches:
        return Epsilon()
    if epsilon and any(contient_epsilon(b) for b in branches):
        epsilon = False
    corps = branches[0] if len(branches) == 1 else Alternative(tuple(branches))
    return Option(corps) if epsilon else corps


def etoile(noeud):
    """Renvoie l'étoile de Kleene de l'expression, simplifiée.

    ∅* et ε* donnent ε ; (x*)*, (x+)* et (x?)* donnent x*.

    Complexité : O(1).
    """
    if _vide(noeud) or isinstance(noeud, Epsilon):
        return Epsilon()
    if isinstance(noeud, Star):
        return noeud
    if isinstance(noeud, (Plus, Option)):
        return Star(noeud.inner)
    return Star(noeud)


# Niveaux de priorité : alternative < concaténation < opérateurs < atomes.
_ALTERNATIVE, _CONCATENATION, _OPERATEUR, _ATOME = 0, 1, 2, 3


def regex_to_string(noeud) -> str:
    """Écrit l'arbre en texte, avec le minimum de parenthèses.

    Le texte est relu à l'identique par `parse_regex`. Les symboles
    réservés sont échappés par `\\`. Le mot vide s'écrit `ε` et le langage
    vide `∅`.

    Complexité : O(n), n étant la taille de l'arbre.
    """
    return _ecrire(noeud, _ALTERNATIVE)


def _ecrire(noeud, minimum: int) -> str:
    if isinstance(noeud, Symbol):
        lettre = noeud.letter
        texte, niveau = ('\\' if lettre in RESERVES else '') + lettre, _ATOME
    elif isinstance(noeud, Epsilon):
        texte, niveau = 'ε', _ATOME
    elif isinstance(noeud, Empty):
        texte, niveau = '∅', _ATOME
    elif isinstance(noeud, Concat):
        texte = ''.join(_ecrire(f, _CONCATENATION) for f in noeud.factors)
        niveau = _CONCATENATION
    elif isinstance(noeud, Alternative):
        texte = '|'.join(_ecrire(b, _ALTERNATIVE) for b in noeud.branches)
        niveau = _ALTERNATIVE
    else:
        operateur = {Star: '*', Plus: '+', Option: '?'}[type(noeud)]
        texte = _ecrire(noeud.inner, _ATOME) + operateur
        niveau = _OPERATEUR
    return f'({texte})' if niveau < minimum else texte
