"""Tests de la grammaire régulière et des conversions automate <-> grammaire
(n°55)."""

import dataclasses
import itertools
import re

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar.regular import RegularGrammar

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]


def _a_etoile_b():
    """Le langage a*b : S -> aS | bA, A -> ε."""
    return RegularGrammar(
        non_terminals={'S', 'A'}, terminals=AB,
        productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
        start_symbol='S')


def _a_plus():
    """Le langage a+ : S -> aS | a (règle terminale, sans ε)."""
    return RegularGrammar(
        non_terminals={'S'}, terminals={'a'},
        productions={('S', 'a', 'S'), ('S', 'a', None)}, start_symbol='S')


def _dfa_fin_par_a():
    return ExtendedDFA(
        states={'q0', 'q1'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1'})


# ---------------------------------------------------------------------------
# RegularGrammar : validation, immutabilité, texte
# ---------------------------------------------------------------------------

def test_grammaire_normalise_ses_ensembles():
    g = _a_etoile_b()
    assert isinstance(g.non_terminals, frozenset)
    assert isinstance(g.terminals, frozenset)
    assert isinstance(g.productions, frozenset)
    assert g.start_symbol == 'S'


@pytest.mark.parametrize('arguments, message', [
    (dict(non_terminals={'S'}, terminals={'a'}, productions=set(),
          start_symbol='X'), "axiome 'X'"),
    (dict(non_terminals={'S'}, terminals={'ab'}, productions=set(),
          start_symbol='S'), 'un seul caractère'),
    (dict(non_terminals={'S'}, terminals={'a'},
          productions={('X', 'a', None)}, start_symbol='S'),
     "'X' n'est pas un non-terminal"),
    (dict(non_terminals={'S'}, terminals={'a'},
          productions={('S', 'b', None)}, start_symbol='S'),
     "'b' n'est pas un terminal"),
    (dict(non_terminals={'S'}, terminals={'a'},
          productions={('S', 'a', 'Z')}, start_symbol='S'),
     "'Z' n'est pas un non-terminal"),
    (dict(non_terminals={'S'}, terminals={'a'},
          productions={('S', '', 'S')}, start_symbol='S'), 'règle en ε'),
    (dict(non_terminals={'S'}, terminals={'a'},
          productions={('S', 'a')}, start_symbol='S'), 'mal formée'),
])
def test_grammaire_refuse_les_arguments_invalides(arguments, message):
    with pytest.raises(ValueError, match=message):
        RegularGrammar(**arguments)


def test_grammaire_est_immuable_et_hachable():
    g = _a_etoile_b()
    with pytest.raises(dataclasses.FrozenInstanceError):
        g.start_symbol = 'A'
    assert hash(g) == hash(_a_etoile_b())
    assert g == _a_etoile_b()
    assert g != _a_plus()


def test_rules_of():
    g = _a_etoile_b()
    assert g.rules_of('S') == {('a', 'S'), ('b', 'A')}
    assert g.rules_of('A') == {('', None)}


def test_texte_a_la_main():
    assert _a_etoile_b().to_text() == 'S -> aS | bA\nA -> ε\n'
    assert str(_a_plus()) == 'S -> a | aS\n'


def test_texte_axiome_en_premier_et_ordre_naturel():
    g = RegularGrammar(
        non_terminals={'q2', 'q10', 'q1'}, terminals=AB,
        productions={('q10', 'b', 'q2'), ('q10', 'a', 'q10'),
                     ('q10', '', None), ('q2', 'a', 'q1')},
        start_symbol='q10')
    assert g.to_text() == ('q10 -> a q10 | b q2 | ε\n'
                           'q1 -> ∅\n'
                           'q2 -> a q1\n')


def test_texte_ne_depend_pas_de_l_ordre_de_construction():
    regles = [('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None),
              ('A', 'a', 'S')]
    un = RegularGrammar({'S', 'A'}, AB, regles, 'S')
    deux = RegularGrammar({'A', 'S'}, AB, list(reversed(regles)), 'S')
    assert un.to_text() == deux.to_text()


# ---------------------------------------------------------------------------
# generates
# ---------------------------------------------------------------------------

def test_generates_a_la_main():
    g = _a_etoile_b()
    assert all(g.generates(m) for m in ['b', 'ab', 'aab', 'aaaab'])
    assert not any(g.generates(m) for m in ['', 'a', 'ba', 'bb', 'abb', 'aba'])


def test_generates_regle_terminale_et_mot_vide():
    plus = _a_plus()
    assert plus.generates('a') and plus.generates('aaa')
    assert not plus.generates('') and not plus.generates('b')
    vide = RegularGrammar({'S'}, {'a'}, {('S', '', None)}, 'S')
    assert vide.generates('') and not vide.generates('a')


def test_generates_non_terminal_sans_regle():
    g = RegularGrammar({'S'}, {'a'}, set(), 'S')
    assert not g.generates('') and not g.generates('a')


# ---------------------------------------------------------------------------
# Grammaire -> automate
# ---------------------------------------------------------------------------

def test_to_nfa_a_la_main():
    automate = _a_etoile_b().to_nfa()
    assert isinstance(automate, ExtendedNFA)
    assert automate.states == {'S', 'A'}
    assert automate.input_symbols == AB
    assert automate.initial_state == 'S'
    assert automate.final_states == {'A'}
    assert {e: {x: set(c) for x, c in t.items()}
            for e, t in automate.transitions.items()} == {
        'S': {'a': {'S'}, 'b': {'A'}}, 'A': {}}


def test_to_nfa_avec_regle_terminale_ajoute_un_etat_final():
    automate = _a_plus().to_nfa()
    assert automate.states == {'S', 'fin'}
    assert automate.final_states == {'fin'}
    assert {e: {x: set(c) for x, c in t.items()}
            for e, t in automate.transitions.items()} == {
        'S': {'a': {'S', 'fin'}}, 'fin': {}}


def test_to_nfa_nom_de_l_etat_final_deja_pris():
    g = RegularGrammar({'fin'}, {'a'}, {('fin', 'a', None)}, 'fin')
    assert g.to_nfa().states == {'fin', 'fin_'}


@pytest.mark.parametrize('fabrique', [_a_etoile_b, _a_plus])
def test_to_nfa_meme_langage_que_la_grammaire(fabrique):
    g = fabrique()
    automate = g.to_nfa()
    for mot in MOTS:
        if set(mot) <= g.terminals:
            assert automate.accepts_input(mot) == g.generates(mot), mot


# ---------------------------------------------------------------------------
# Automate -> grammaire
# ---------------------------------------------------------------------------

def test_to_grammar_deterministe_a_la_main():
    g = _dfa_fin_par_a().to_grammar()
    assert isinstance(g, RegularGrammar)
    assert g.start_symbol == 'q0'
    assert g.non_terminals == {'q0', 'q1'}
    assert g.productions == {
        ('q0', 'a', 'q1'), ('q0', 'b', 'q0'),
        ('q1', 'a', 'q1'), ('q1', 'b', 'q0'), ('q1', '', None)}
    assert g.to_text() == 'q0 -> a q1 | b q0\nq1 -> a q1 | b q0 | ε\n'


def test_to_grammar_langage_vide_et_mot_vide():
    vide = ExtendedDFA(
        states={'q0'}, input_symbols={'a'}, transitions={'q0': {'a': 'q0'}},
        initial_state='q0', final_states=set())
    assert vide.to_grammar().to_text() == 'q0 -> a q0\n'
    assert not any(vide.to_grammar().generates(m) for m in ['', 'a', 'aa'])
    mot_vide = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                           transitions={'q0': {}}, initial_state='q0',
                           final_states={'q0'})
    assert mot_vide.to_grammar().to_text() == 'q0 -> ε\n'


def test_to_grammar_etats_nommes_comme_les_lettres():
    automate = ExtendedDFA(
        states={'a', 'b'}, input_symbols=AB,
        transitions={'a': {'a': 'b', 'b': 'a'}, 'b': {'a': 'b', 'b': 'a'}},
        initial_state='a', final_states={'b'})
    g = automate.to_grammar()
    for mot in MOTS:
        assert g.generates(mot) == automate.accepts_input(mot), mot


def test_to_grammar_etats_ensembles():
    """Après une déterminisation, les états sont des frozenset."""
    plein, vide = frozenset({'q0', 'q1'}), frozenset()
    automate = ExtendedDFA(
        states={plein, vide}, input_symbols={'a'},
        transitions={plein: {'a': vide}, vide: {'a': vide}},
        initial_state=plein, final_states={plein})
    assert automate.to_grammar().to_text() == (
        '{q0, q1} -> a {} | ε\n{} -> a {}\n')


def test_to_grammar_refuse_les_symboles_de_plusieurs_caracteres():
    automate = ExtendedDFA(
        states={'q0'}, input_symbols={'ab'}, transitions={'q0': {'ab': 'q0'}},
        initial_state='q0', final_states={'q0'})
    with pytest.raises(ValueError, match='un seul caractère'):
        automate.to_grammar()


def test_to_grammar_ne_modifie_pas_l_automate():
    automate = _dfa_fin_par_a()
    avant = (automate.states, automate.final_states, automate.initial_state)
    automate.to_grammar()
    assert avant == (automate.states, automate.final_states,
                     automate.initial_state)


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
    'ε', '∅', 'a∅', 'a|∅', '(ε|a)b',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_to_grammar_avec_transitions_epsilon(texte):
    """Les automates de Thompson ont des transitions epsilon : on les
    supprime, puis la grammaire engendre le même langage."""
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    g = automate.to_grammar()
    for mot in MOTS:
        assert g.generates(mot) == automate.accepts_input(mot), mot


@pytest.mark.parametrize('texte', [e for e in EXPRESSIONS
                                   if 'ε' not in e and '∅' not in e])
def test_to_grammar_contre_re_de_python(texte):
    g = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB).to_grammar()
    motif = re.compile(texte)
    for mot in MOTS:
        assert g.generates(mot) == bool(motif.fullmatch(mot)), mot


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_aller_retour_automate_grammaire_automate(texte):
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    retour = automate.to_grammar().to_nfa()
    for mot in MOTS:
        assert retour.accepts_input(mot) == automate.accepts_input(mot), mot
