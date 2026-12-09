"""Tests des dérivées de Brzozowski (module `regex.derivees`)."""

import itertools
import re

import pytest

from automata_extensions.regex.derivees import (
    derivative, derivative_word, matches, nullable,
)
from automata_extensions.regex.syntaxe import Empty, Epsilon, parse_regex

MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]


# ---------------------------------------------------------------------------
# Dérivées calculées à la main
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('texte, lettre, attendu', [
    ('a', 'a', 'ε'),
    ('a', 'b', '∅'),
    ('ε', 'a', '∅'),
    ('∅', 'a', '∅'),
    ('ab', 'a', 'b'),
    ('ab', 'b', '∅'),
    ('a|b', 'a', 'ε'),
    ('a|b', 'b', 'ε'),
    ('a|b', 'c', '∅'),
    ('ab|ac', 'a', 'b|c'),
    ('a*', 'a', 'a*'),
    ('a*', 'b', '∅'),
    ('a*b', 'a', 'a*b'),
    ('a*b', 'b', 'ε'),
    ('(ab)*', 'a', 'b(ab)*'),
    ('(ab)*', 'b', '∅'),
    ('a+', 'a', 'a*'),
    ('a?', 'a', 'ε'),
    ('a?b', 'a', 'b'),
    ('a?b', 'b', 'ε'),
    ('(a|b)*abb', 'a', '(a|b)*abb|bb'),
    ('(a|b)*abb', 'b', '(a|b)*abb'),
])
def test_derivee_a_la_main(texte, lettre, attendu):
    assert derivative(parse_regex(texte), lettre) == parse_regex(attendu)


def test_derivee_vide_est_le_noeud_empty():
    assert derivative(parse_regex('a'), 'b') == Empty()
    assert derivative(Empty(), 'a') == Empty()
    assert isinstance(derivative(Epsilon(), 'a'), Empty)


@pytest.mark.parametrize('lettre', ['', 'ab', 'abc', None, 3])
def test_derivee_refuse_ce_qui_n_est_pas_une_lettre(lettre):
    with pytest.raises(ValueError, match='un seul caractère'):
        derivative(parse_regex('a'), lettre)


def test_derivee_ne_modifie_pas_l_expression():
    noeud = parse_regex('(a|b)*abb')
    copie = parse_regex('(a|b)*abb')
    derivative(noeud, 'a')
    assert noeud == copie


# ---------------------------------------------------------------------------
# Dérivée par un mot
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('texte, mot, attendu', [
    ('abc', '', 'abc'),
    ('abc', 'a', 'bc'),
    ('abc', 'ab', 'c'),
    ('abc', 'abc', 'ε'),
    ('abc', 'ba', '∅'),
    ('abc', 'abcd', '∅'),
    ('(ab)*', 'abab', '(ab)*'),
])
def test_derivee_par_un_mot_a_la_main(texte, mot, attendu):
    assert derivative_word(parse_regex(texte), mot) == parse_regex(attendu)


def test_derivee_par_un_mot_est_la_derivee_lettre_par_lettre():
    noeud = parse_regex('(a|b)*abb')
    pas_a_pas = noeud
    for lettre in 'abbab':
        pas_a_pas = derivative(pas_a_pas, lettre)
    assert derivative_word(noeud, 'abbab') == pas_a_pas


# ---------------------------------------------------------------------------
# Appartenance
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('texte, acceptes, refuses', [
    ('(a|b)*abb', ['abb', 'aabb', 'babb', 'ababb'], ['', 'ab', 'abba', 'bb']),
    ('a(b|a)*b', ['ab', 'aab', 'abab'], ['', 'a', 'b', 'ba', 'aba']),
    ('(ab)*', ['', 'ab', 'abab'], ['a', 'aba', 'ba']),
    ('a?b', ['b', 'ab'], ['', 'a', 'aab']),
    ('ε', [''], ['a']),
    ('∅', [], ['', 'a']),
    ('a∅', [], ['', 'a']),
    ('(ε|a)b', ['b', 'ab'], ['', 'a', 'aab']),
])
def test_appartenance_a_la_main(texte, acceptes, refuses):
    noeud = parse_regex(texte)
    assert all(matches(noeud, m) for m in acceptes)
    assert not any(matches(noeud, m) for m in refuses)


def test_nullable():
    assert nullable(parse_regex('a*'))
    assert nullable(parse_regex('(a|ε)b*'))
    assert not nullable(parse_regex('ab*'))
    assert not nullable(parse_regex('∅'))


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_appartenance_contre_re_de_python(texte):
    """Arbitre : le module `re` de Python, sur les mots de longueur <= 6."""
    noeud, motif = parse_regex(texte), re.compile(texte)
    for mot in MOTS:
        assert matches(noeud, mot) == bool(motif.fullmatch(mot)), mot


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_definition_de_la_derivee(texte):
    """Le langage de D_a(r) est { w | aw ∈ L(r) }, vérifié par force brute."""
    noeud, motif = parse_regex(texte), re.compile(texte)
    for lettre in 'ab':
        derivee = derivative(noeud, lettre)
        for mot in MOTS[:63]:                   # mots de longueur <= 5
            assert matches(derivee, mot) == bool(
                motif.fullmatch(lettre + mot)), (lettre, mot)
