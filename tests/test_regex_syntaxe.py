"""Tests de l'analyseur d'expressions régulières et de la construction de
Thompson (module `automata_extensions.regex.syntaxe`)."""

import dataclasses
import itertools
import re

import pytest

from automata_extensions.regex.syntaxe import (
    Alternative, Concat, Empty, Epsilon, Option, Plus, Star, Symbol,
    parse_regex, regex_symbols, thompson,
)

a, b, c = Symbol('a'), Symbol('b'), Symbol('c')


# ---------------------------------------------------------------------------
# Analyse syntaxique : arbres attendus (calculés à la main)
# ---------------------------------------------------------------------------

def test_analyse_un_symbole():
    assert parse_regex('a') == a


def test_analyse_concatenation_a_plat():
    assert parse_regex('abc') == Concat((a, b, c))


def test_analyse_alternative_a_plat():
    assert parse_regex('a|b|c') == Alternative((a, b, c))


def test_priorite_concatenation_sur_union():
    assert parse_regex('ab|c') == Alternative((Concat((a, b)), c))


def test_priorite_etoile_sur_concatenation():
    assert parse_regex('ab*') == Concat((a, Star(b)))


def test_parentheses_changent_la_priorite():
    assert parse_regex('(ab)*') == Star(Concat((a, b)))
    assert parse_regex('a(b|c)') == Concat((a, Alternative((b, c))))


def test_parentheses_inutiles():
    assert parse_regex('(a)') == a
    assert parse_regex('((a))') == a


def test_plus_et_option():
    assert parse_regex('a+') == Plus(a)
    assert parse_regex('a?') == Option(a)


def test_operateurs_empiles():
    assert parse_regex('a*+') == Plus(Star(a))
    assert parse_regex('a**') == Star(Star(a))


def test_mot_vide_et_langage_vide():
    assert parse_regex('ε') == Epsilon()
    assert parse_regex('()') == Epsilon()
    assert parse_regex('()*') == Star(Epsilon())
    assert parse_regex('∅') == Empty()


@pytest.mark.parametrize('texte, lettre', [
    (r'\*', '*'), (r'\|', '|'), (r'\(', '('), (r'\\', '\\'), (r'\ε', 'ε'),
])
def test_echappement(texte, lettre):
    assert parse_regex(texte) == Symbol(lettre)


def test_noeuds_immuables_et_hachables():
    noeud = parse_regex('a(b|c)*')
    assert hash(noeud) == hash(parse_regex('a(b|c)*'))
    with pytest.raises(dataclasses.FrozenInstanceError):
        a.letter = 'z'


# ---------------------------------------------------------------------------
# Analyse syntaxique : erreurs, avec la position
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('texte, position', [
    ('(a', 0),        # parenthèse jamais fermée
    ('a(b', 1),
    ('((a)', 0),
    ('a)', 1),        # parenthèse fermante sans ouvrante
    ('(a))', 3),
    ('*a', 0),        # opérateur sans opérande
    ('+', 0),
    ('a|*', 2),
    ('a|', 2),        # branche vide
    ('|a', 0),
    ('a||b', 2),
    ('(|a)', 1),
    ('', 0),          # expression vide
    ('a\\', 1),       # échappement final
])
def test_erreurs_avec_position(texte, position):
    with pytest.raises(ValueError, match=f'position {position}'):
        parse_regex(texte)


def test_symboles_de_l_expression():
    assert regex_symbols(parse_regex('(a|b)*c\\*')) == {'a', 'b', 'c', '*'}
    assert regex_symbols(parse_regex('ε')) == frozenset()
    assert regex_symbols(parse_regex('∅')) == frozenset()
    assert isinstance(regex_symbols(parse_regex('a')), frozenset)


# ---------------------------------------------------------------------------
# Thompson : structure (calculée à la main)
# ---------------------------------------------------------------------------

def test_thompson_symbole():
    etats, trans, initial, final = thompson(parse_regex('a'))
    assert etats == {'q0', 'q1'}
    assert trans == {'q0': {'a': {'q1'}}, 'q1': {}}
    assert (initial, final) == ('q0', 'q1')


def test_thompson_mot_vide():
    _, trans, initial, final = thompson(parse_regex('ε'))
    assert trans == {'q0': {'': {'q1'}}, 'q1': {}}
    assert (initial, final) == ('q0', 'q1')


def test_thompson_langage_vide():
    etats, trans, initial, final = thompson(parse_regex('∅'))
    assert etats == {'q0', 'q1'}
    assert trans == {'q0': {}, 'q1': {}}


def test_thompson_concatenation():
    _, trans, initial, final = thompson(parse_regex('ab'))
    assert trans == {
        'q0': {'a': {'q1'}},
        'q1': {'': {'q2'}},
        'q2': {'b': {'q3'}},
        'q3': {},
    }
    assert (initial, final) == ('q0', 'q3')


def test_thompson_union():
    _, trans, initial, final = thompson(parse_regex('a|b'))
    assert trans == {
        'q0': {'a': {'q1'}},
        'q1': {'': {'q5'}},
        'q2': {'b': {'q3'}},
        'q3': {'': {'q5'}},
        'q4': {'': {'q0', 'q2'}},
        'q5': {},
    }
    assert (initial, final) == ('q4', 'q5')


def test_thompson_etoile():
    _, trans, initial, final = thompson(parse_regex('a*'))
    assert trans == {
        'q0': {'a': {'q1'}},
        'q1': {'': {'q3', 'q0'}},
        'q2': {'': {'q0', 'q3'}},
        'q3': {},
    }
    assert (initial, final) == ('q2', 'q3')


def test_thompson_plus_sans_saut():
    _, trans, initial, _ = thompson(parse_regex('a+'))
    assert trans['q2'] == {'': {'q0'}}          # pas de saut direct vers q3
    assert trans['q1'] == {'': {'q3', 'q0'}}


def test_thompson_option_sans_retour():
    _, trans, _, _ = thompson(parse_regex('a?'))
    assert trans['q2'] == {'': {'q0', 'q3'}}
    assert trans['q1'] == {'': {'q3'}}          # pas de retour vers q0


@pytest.mark.parametrize('texte, nombre', [
    ('a', 2), ('ab', 4), ('a|b', 6), ('a*', 4), ('a+', 4), ('a?', 4),
    ('(a|b)*abb', 14),
])
def test_thompson_nombre_d_etats(texte, nombre):
    etats, _, _, _ = thompson(parse_regex(texte))
    assert len(etats) == nombre


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', 'a**', '(a*)*',
    'ε', '∅', 'a∅', 'a|∅', '(ε|a)b', '()*',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_thompson_proprietes_structurelles(texte):
    etats, trans, initial, final = thompson(parse_regex(texte))
    # final sans sortie
    assert trans[final] == {}
    cibles = {t for par_lettre in trans.values()
              for ts in par_lettre.values() for t in ts}
    # initial sans entrée
    assert initial not in cibles
    assert cibles <= etats and set(trans) == etats
    lettres = {x for par_lettre in trans.values() for x in par_lettre}
    assert lettres <= regex_symbols(parse_regex(texte)) | {''}


def test_thompson_est_reproductible():
    texte = '(a|b)*abb'
    assert thompson(parse_regex(texte)) == thompson(parse_regex(texte))


# ---------------------------------------------------------------------------
# Thompson : langage reconnu (simulation de l'automate à transitions epsilon)
# ---------------------------------------------------------------------------

def _accepte(texte, mot):
    """Simule l'automate de Thompson de `texte` sur `mot` (définition)."""
    _, trans, initial, final = thompson(parse_regex(texte))

    def fermeture(ensemble):
        resultat, pile = set(ensemble), list(ensemble)
        while pile:
            for cible in trans[pile.pop()].get('', ()):
                if cible not in resultat:
                    resultat.add(cible)
                    pile.append(cible)
        return resultat

    courants = fermeture({initial})
    for lettre in mot:
        suivants = set()
        for etat in courants:
            suivants |= trans[etat].get(lettre, set())
        courants = fermeture(suivants)
    return final in courants


@pytest.mark.parametrize('texte, acceptes, refuses', [
    ('(a|b)*abb', ['abb', 'aabb', 'babb', 'ababb'], ['', 'ab', 'abba', 'bb']),
    ('a(b|a)*b', ['ab', 'aab', 'abab'], ['', 'a', 'b', 'ba', 'aba']),
    ('(ab)*', ['', 'ab', 'abab'], ['a', 'aba', 'ba']),
    ('a+', ['a', 'aaa'], ['', 'b']),
    ('a?b', ['b', 'ab'], ['', 'a', 'aab']),
    ('ε', [''], ['a']),
    ('∅', [], ['', 'a']),
    ('a∅', [], ['', 'a']),
    ('a|∅', ['a'], ['', 'b']),
    ('(ε|a)b', ['b', 'ab'], ['', 'a', 'aab']),
    ('a**', ['', 'a', 'aaa'], ['b']),
])
def test_thompson_langage_a_la_main(texte, acceptes, refuses):
    assert all(_accepte(texte, m) for m in acceptes)
    assert not any(_accepte(texte, m) for m in refuses)


def test_thompson_echappement_langage():
    assert _accepte(r'\*a', '*a')
    assert not _accepte(r'\*a', 'a')
    assert _accepte(r'a\|b', 'a|b')
    assert not _accepte(r'a\|b', 'a')


MOTS = [''.join(p) for n in range(7)
        for p in itertools.product('ab', repeat=n)]


@pytest.mark.parametrize('texte', [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
])
def test_thompson_langage_contre_re_de_python(texte):
    """Arbitre : le module `re` de Python, sur les mots de longueur <= 6."""
    motif = re.compile(texte)
    for mot in MOTS:
        assert _accepte(texte, mot) == bool(motif.fullmatch(mot)), mot
