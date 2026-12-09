"""Tests de la construction simplifiée et de l'écriture des expressions
(module `automata_extensions.regex.expressions`)."""

import itertools
import random
import re

import pytest

from automata_extensions.regex.expressions import (
    alternative, concatenation, contient_epsilon, etoile, regex_to_string,
)
from automata_extensions.regex.syntaxe import (
    Alternative, Concat, Empty, Epsilon, Option, Plus, Star, Symbol,
    parse_regex,
)

a, b, c = Symbol('a'), Symbol('b'), Symbol('c')
eps = Epsilon()


# ---------------------------------------------------------------------------
# concatenation
# ---------------------------------------------------------------------------

def test_concatenation_simple():
    assert concatenation(a, b) == Concat((a, b))


def test_concatenation_langage_vide_absorbe():
    assert concatenation(None, a) is None
    assert concatenation(a, None) is None
    assert concatenation(Empty(), a) is None


def test_concatenation_epsilon_neutre():
    assert concatenation(eps, a) == a
    assert concatenation(a, eps) == a
    assert concatenation(eps, eps) == eps


def test_concatenation_mise_a_plat():
    assert concatenation(Concat((a, b)), c) == Concat((a, b, c))
    assert concatenation(a, Concat((b, c))) == Concat((a, b, c))
    assert concatenation(Concat((a, b)), Concat((c, a))) == Concat(
        (a, b, c, a))


# ---------------------------------------------------------------------------
# alternative
# ---------------------------------------------------------------------------

def test_alternative_simple_ordre_conserve():
    assert alternative(a, b) == Alternative((a, b))
    assert alternative(b, a) == Alternative((b, a))


def test_alternative_langage_vide_neutre():
    assert alternative(None, a) == a
    assert alternative(a, None) == a
    assert alternative(None, None) is None
    assert alternative(Empty(), a) == a


def test_alternative_doublons():
    assert alternative(a, a) == a
    assert alternative(Alternative((a, b)), a) == Alternative((a, b))


def test_alternative_mise_a_plat():
    assert alternative(Alternative((a, b)), c) == Alternative((a, b, c))
    assert alternative(a, Alternative((b, c))) == Alternative((a, b, c))


def test_alternative_avec_epsilon_donne_une_option():
    assert alternative(eps, a) == Option(a)
    assert alternative(a, eps) == Option(a)
    assert alternative(Alternative((a, b)), eps) == Option(Alternative((a, b)))
    assert alternative(Option(a), b) == Option(Alternative((a, b)))


def test_alternative_epsilon_deja_dans_le_langage():
    assert alternative(eps, Star(a)) == Star(a)
    assert alternative(Option(a), a) == Option(a)
    assert alternative(eps, Option(a)) == Option(a)
    assert alternative(eps, Concat((Star(a), Star(b)))) == Concat(
        (Star(a), Star(b)))


def test_alternative_epsilon_seul():
    assert alternative(eps, eps) == eps


# ---------------------------------------------------------------------------
# etoile
# ---------------------------------------------------------------------------

def test_etoile_cas_particuliers():
    assert etoile(None) == eps
    assert etoile(Empty()) == eps
    assert etoile(eps) == eps
    assert etoile(a) == Star(a)
    assert etoile(Star(a)) == Star(a)
    assert etoile(Plus(a)) == Star(a)
    assert etoile(Option(a)) == Star(a)
    assert etoile(Concat((a, b))) == Star(Concat((a, b)))


@pytest.mark.parametrize('texte, attendu', [
    ('a', False), ('a*', True), ('a?', True), ('a+', False), ('(a*)+', True),
    ('ab', False), ('a*b*', True), ('a*b', False), ('a|b*', True),
    ('a|b', False), ('ε', True), ('(a|b)?c', False),
])
def test_contient_epsilon(texte, attendu):
    assert contient_epsilon(parse_regex(texte)) is attendu


# ---------------------------------------------------------------------------
# Écriture
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('noeud, texte', [
    (a, 'a'),
    (Concat((a, b)), 'ab'),
    (Alternative((Concat((a, b)), c)), 'ab|c'),
    (Concat((Alternative((a, b)), c)), '(a|b)c'),
    (Star(a), 'a*'),
    (Star(Concat((a, b))), '(ab)*'),
    (Star(Alternative((a, b))), '(a|b)*'),
    (Star(Star(a)), '(a*)*'),
    (Plus(Alternative((a, b))), '(a|b)+'),
    (Option(a), 'a?'),
    (Option(Concat((a, b))), '(ab)?'),
    (Concat((Star(a), b)), 'a*b'),
    (Epsilon(), 'ε'),
    (Empty(), '∅'),
    (Symbol('*'), '\\*'),
    (Symbol('ε'), '\\ε'),
    (Concat((Star(b), a, Star(Alternative((a, Concat((b, Star(b), a))))))),
     'b*a(a|bb*a)*'),
])
def test_ecriture_a_la_main(noeud, texte):
    assert regex_to_string(noeud) == texte


# ---------------------------------------------------------------------------
# Propriétés sur des expressions aléatoires (graine fixe)
# ---------------------------------------------------------------------------

def _aleatoire(hasard, profondeur):
    """Arbre construit par les fonctions de simplification (ou None)."""
    if profondeur == 0 or hasard.random() < 0.25:
        return hasard.choice([a, b, eps, None])
    choix = hasard.choice(['concat', 'alt', 'etoile'])
    gauche = _aleatoire(hasard, profondeur - 1)
    if choix == 'etoile':
        return etoile(gauche)
    droite = _aleatoire(hasard, profondeur - 1)
    operation = concatenation if choix == 'concat' else alternative
    return operation(gauche, droite)


def _accepte(noeud, mot):
    if noeud is None:
        return False
    if noeud == eps:
        return mot == ''
    return re.fullmatch(regex_to_string(noeud), mot) is not None


MOTS = [''.join(m) for n in range(6)
        for m in itertools.product('ab', repeat=n)]


def test_ecriture_puis_lecture_redonne_le_meme_arbre():
    hasard = random.Random(2026)
    for _ in range(300):
        noeud = _aleatoire(hasard, 4)
        if noeud is not None:
            assert parse_regex(regex_to_string(noeud)) == noeud


def test_alternative_est_l_union_des_langages():
    hasard = random.Random(1)
    for _ in range(150):
        x, y = _aleatoire(hasard, 3), _aleatoire(hasard, 3)
        resultat = alternative(x, y)
        for mot in MOTS:
            attendu = _accepte(x, mot) or _accepte(y, mot)
            assert _accepte(resultat, mot) == attendu


def test_concatenation_est_la_concatenation_des_langages():
    hasard = random.Random(2)
    for _ in range(150):
        x, y = _aleatoire(hasard, 3), _aleatoire(hasard, 3)
        resultat = concatenation(x, y)
        for mot in MOTS:
            attendu = any(_accepte(x, mot[:i]) and _accepte(y, mot[i:])
                          for i in range(len(mot) + 1))
            assert _accepte(resultat, mot) == attendu


def test_etoile_est_l_etoile_du_langage():
    hasard = random.Random(3)
    for _ in range(150):
        x = _aleatoire(hasard, 3)
        resultat = etoile(x)

        def dans_etoile(mot):
            if mot == '':
                return True
            return any(_accepte(x, mot[:i]) and dans_etoile(mot[i:])
                       for i in range(1, len(mot) + 1))
        for mot in MOTS:
            assert _accepte(resultat, mot) == dans_etoile(mot)
