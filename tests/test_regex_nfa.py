"""Tests de `ExtendedNFA.from_regex_thompson` et `ExtendedNFA.union`."""

import itertools
import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedNFA

AB = {'a', 'b'}
MOTS = [''.join(p) for n in range(7)
        for p in itertools.product('ab', repeat=n)]


def _thompson(texte, alphabet=AB):
    return ExtendedNFA.from_regex_thompson(texte, input_symbols=alphabet)


def _transitions(automate):
    """Transitions sous forme de dictionnaires ordinaires (pour comparer)."""
    return {
        etat: {lettre: set(cibles) for lettre, cibles in par_lettre.items()}
        for etat, par_lettre in automate.transitions.items()
    }


# ---------------------------------------------------------------------------
# from_regex_thompson
# ---------------------------------------------------------------------------

def test_from_regex_thompson_symbole_a_la_main():
    automate = ExtendedNFA.from_regex_thompson('a')
    assert isinstance(automate, ExtendedNFA)
    assert automate.states == {'q0', 'q1'}
    assert automate.input_symbols == {'a'}
    assert automate.initial_state == 'q0'
    assert automate.final_states == {'q1'}
    assert _transitions(automate) == {'q0': {'a': {'q1'}}, 'q1': {}}


def test_from_regex_thompson_union_a_la_main():
    automate = ExtendedNFA.from_regex_thompson('a|b')
    assert automate.states == {f'q{i}' for i in range(6)}
    assert automate.initial_state == 'q4'
    assert automate.final_states == {'q5'}
    assert _transitions(automate)['q4'] == {'': {'q0', 'q2'}}


def test_alphabet_par_defaut():
    assert ExtendedNFA.from_regex_thompson('(a|b)*c').input_symbols == {
        'a', 'b', 'c'}


def test_alphabet_plus_grand_que_l_expression():
    automate = ExtendedNFA.from_regex_thompson(
        'a', input_symbols={'a', 'b', 'c'})
    assert automate.input_symbols == {'a', 'b', 'c'}
    assert automate.accepts_input('a')
    assert not automate.accepts_input('b')


def test_alphabet_insuffisant():
    with pytest.raises(ValueError, match="'b'"):
        ExtendedNFA.from_regex_thompson('ab', input_symbols={'a'})


def test_erreur_de_syntaxe_est_propagee():
    with pytest.raises(ValueError, match='position 0'):
        ExtendedNFA.from_regex_thompson('(a')


@pytest.mark.parametrize('texte, acceptes, refuses', [
    ('(a|b)*abb', ['abb', 'aabb', 'babb', 'ababb'], ['', 'ab', 'abba', 'bb']),
    ('a(b|a)*b', ['ab', 'aab', 'abab'], ['', 'a', 'b', 'ba', 'aba']),
    ('(ab)*', ['', 'ab', 'abab'], ['a', 'aba', 'ba']),
    ('a?b', ['b', 'ab'], ['', 'a', 'aab']),
    ('ε', [''], ['a', 'b']),
    ('∅', [], ['', 'a', 'b']),
    ('(ε|a)b', ['b', 'ab'], ['', 'a', 'aab']),
])
def test_langage_a_la_main(texte, acceptes, refuses):
    automate = _thompson(texte)
    assert all(automate.accepts_input(m) for m in acceptes)
    assert not any(automate.accepts_input(m) for m in refuses)


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_langage_contre_re_de_python(texte):
    automate = _thompson(texte)
    motif = re.compile(texte)
    for mot in MOTS:
        assert automate.accepts_input(mot) == bool(motif.fullmatch(mot)), mot


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_langage_contre_la_bibliotheque(texte):
    """Arbitre : `NFA.from_regex` de la bibliothèque."""
    nous = _thompson(texte)
    eux = NFA.from_regex(texte, input_symbols=AB)
    for mot in MOTS:
        assert nous.accepts_input(mot) == eux.accepts_input(mot), mot


def test_determinisation_et_minimisation_de_abb():
    """Le minimal de (a|b)*abb a 4 états (classes : ε, a, ab, abb)."""
    deterministe = _thompson('(a|b)*abb').determinize()
    assert all(deterministe.accepte(m) == bool(re.fullmatch('(a|b)*abb', m))
               for m in MOTS)
    assert len(deterministe.minimize().states) == 4


# ---------------------------------------------------------------------------
# union
# ---------------------------------------------------------------------------

def test_union_a_la_main():
    union = _thompson('a').union(_thompson('b'))
    assert isinstance(union, ExtendedNFA)
    assert len(union.states) == 5            # 2 + 2 + le nouvel état initial
    assert union.initial_state == 'union'
    assert union.final_states == {(0, 'q1'), (1, 'q1')}
    assert _transitions(union)['union'] == {'': {(0, 'q0'), (1, 'q0')}}
    assert [m for m in MOTS if union.accepts_input(m)] == ['a', 'b']


@pytest.mark.parametrize('texte1, texte2', list(
    itertools.product(['a', 'ab', 'a*', '(a|b)*abb', '∅', 'ε'], repeat=2)))
def test_union_definition_par_force_brute(texte1, texte2):
    premier, second = _thompson(texte1), _thompson(texte2)
    union = premier.union(second)
    for mot in MOTS:
        assert union.accepts_input(mot) == (
            premier.accepts_input(mot) or second.accepts_input(mot)), mot


def test_union_contre_la_bibliotheque():
    nous = _thompson('(a|b)*abb').union(_thompson('a*'))
    eux = NFA.union(NFA.from_regex('(a|b)*abb', input_symbols=AB),
                    NFA.from_regex('a*', input_symbols=AB))
    for mot in MOTS:
        assert nous.accepts_input(mot) == eux.accepts_input(mot), mot


def test_union_alphabets_differents():
    union = ExtendedNFA.from_regex_thompson('a').union(
        ExtendedNFA.from_regex_thompson('b'))
    assert union.input_symbols == {'a', 'b'}
    assert union.accepts_input('a') and union.accepts_input('b')


def test_union_avec_automates_de_la_bibliotheque():
    nfa = NFA.from_regex('ab', input_symbols=AB)
    dfa = DFA.from_nfa(NFA.from_regex('b*', input_symbols=AB))
    que_des_b = {m for m in MOTS if set(m) <= {'b'}}
    for autre, attendu in ((nfa, {'ab'}), (dfa, que_des_b)):
        union = _thompson('a').union(autre)
        assert {m for m in MOTS if union.accepts_input(m)} == attendu | {'a'}


def test_union_avec_lui_meme():
    automate = _thompson('(ab)*')
    union = automate.union(automate)
    assert len(union.states) == 2 * len(automate.states) + 1
    assert all(union.accepts_input(m) == automate.accepts_input(m)
               for m in MOTS)


def test_union_ne_modifie_pas_les_originaux():
    premier, second = _thompson('a*'), _thompson('ab')
    avant = [(a.states, _transitions(a), a.initial_state, a.final_states)
             for a in (premier, second)]
    premier.union(second)
    apres = [(a.states, _transitions(a), a.initial_state, a.final_states)
             for a in (premier, second)]
    assert avant == apres
