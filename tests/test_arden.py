"""Tests du lemme d'Arden, des systèmes d'équations et de `to_regex_arden`."""

import itertools
import re

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.regex.derivees import matches
from automata_extensions.regex.equations import arden, resoudre_systeme
from automata_extensions.regex.expressions import (
    alternative, concatenation, regex_to_string,
)
from automata_extensions.regex.syntaxe import (
    Concat, Empty, Epsilon, Star, Symbol,
)

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]
a, b = Symbol('a'), Symbol('b')


def _accepte_regex(texte, mot):
    """Arbitre : le module `re` de Python (sauf pour ε et ∅)."""
    if texte == '∅':
        return False
    if texte == 'ε':
        return mot == ''
    return re.fullmatch(texte, mot) is not None


def _dfa_exemple():
    """Les mots qui se terminent par a."""
    return ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0',
        final_states={'q1'},
    )


# ---------------------------------------------------------------------------
# Lemme d'Arden
# ---------------------------------------------------------------------------

def test_arden_a_la_main():
    assert arden(a, b) == Concat((Star(a), b))
    assert arden(a, Epsilon()) == Star(a)
    assert arden(Epsilon(), b) == b               # X = X ∪ b : plus petite = b
    assert arden(None, b) == b                    # X = b
    assert arden(a, None) == Empty()              # X = aX : seule solution ∅
    assert arden(None, None) == Empty()


@pytest.mark.parametrize('coefficient, constante', [
    (a, b), (Concat((a, b)), Epsilon()), (alternative(a, b), a),
    (Star(a), b), (None, a), (a, None),
])
def test_arden_verifie_l_equation(coefficient, constante):
    """X = A·X ∪ B, vérifié mot par mot sur la solution trouvée."""
    solution = arden(coefficient, constante)
    membre_droit = alternative(concatenation(coefficient, solution), constante)
    for mot in MOTS:
        assert matches(solution, mot) == matches(
            membre_droit if membre_droit is not None else Empty(), mot), mot


# ---------------------------------------------------------------------------
# Système d'équations
# ---------------------------------------------------------------------------

def _systeme_exemple():
    """X0 = a X1 ∪ b X0 ; X1 = a X1 ∪ b X0 ∪ ε (mots finissant par a)."""
    coefficients = {(0, 1): a, (0, 0): b, (1, 1): a, (1, 0): b}
    return coefficients, {1: Epsilon()}


def test_systeme_a_la_main():
    coefficients, constantes = _systeme_exemple()
    solution = resoudre_systeme([0, 1], coefficients, constantes)
    assert regex_to_string(solution[0]) == 'b*a(a|bb*a)*'
    assert regex_to_string(solution[1]) == '(a|bb*a)*'


def test_systeme_a_la_main_autre_ordre():
    coefficients, constantes = _systeme_exemple()
    solution = resoudre_systeme([1, 0], coefficients, constantes)
    assert regex_to_string(solution[0]) == '(b|aa*b)*aa*'
    assert regex_to_string(solution[1]) == 'a*|a*b(b|aa*b)*aa*'


@pytest.mark.parametrize('ordre', [[0, 1], [1, 0]])
def test_systeme_les_deux_ordres_donnent_le_meme_langage(ordre):
    coefficients, constantes = _systeme_exemple()
    solution = resoudre_systeme(ordre, coefficients, constantes)
    for mot in MOTS:
        assert matches(solution[0], mot) == (mot.endswith('a')), mot


def test_systeme_sans_constante_toutes_les_solutions_sont_vides():
    solution = resoudre_systeme([0, 1], {(0, 1): a, (1, 0): b, (1, 1): a}, {})
    assert solution == {0: None, 1: None}


def test_systeme_une_inconnue():
    solution = resoudre_systeme([0], {(0, 0): a}, {0: b})
    assert solution[0] == Concat((Star(a), b))
    assert resoudre_systeme([0], {}, {0: Epsilon()}) == {0: Epsilon()}


def test_systeme_ne_modifie_pas_les_donnees():
    coefficients, constantes = _systeme_exemple()
    avant = (dict(coefficients), dict(constantes))
    resoudre_systeme([0, 1], coefficients, constantes)
    assert (coefficients, constantes) == avant


# ---------------------------------------------------------------------------
# to_regex_arden sur les automates
# ---------------------------------------------------------------------------

def test_to_regex_arden_deterministe_a_la_main():
    assert _dfa_exemple().to_regex_arden() == 'b*a(a|bb*a)*'


def test_to_regex_arden_choix_de_l_ordre():
    automate = _dfa_exemple()
    assert automate.to_regex_arden(order=['q0', 'q1']) == 'b*a(a|bb*a)*'
    assert automate.to_regex_arden(order=['q1', 'q0']) == '(b|aa*b)*aa*'


@pytest.mark.parametrize('ordre', [['q0'], ['q0', 'q0'], ['q0', 'q2'],
                                   ['q0', 'q1', 'q2']])
def test_to_regex_arden_ordre_invalide(ordre):
    with pytest.raises(ValueError, match='order'):
        _dfa_exemple().to_regex_arden(order=ordre)


def test_to_regex_arden_langage_vide_et_mot_vide():
    sans_final = ExtendedDFA(
        states={'q0'}, input_symbols={'a'}, transitions={'q0': {'a': 'q0'}},
        initial_state='q0', final_states=set())
    assert sans_final.to_regex_arden() == '∅'
    mot_vide = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                           transitions={'q0': {}}, initial_state='q0',
                           final_states={'q0'})
    assert mot_vide.to_regex_arden() == 'ε'
    boucle = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                         transitions={'q0': {'a': {'q0'}}},
                         initial_state='q0', final_states={'q0'})
    assert boucle.to_regex_arden() == 'a*'


def test_to_regex_arden_refuse_les_symboles_de_plusieurs_caracteres():
    automate = ExtendedDFA(
        states={'q0'}, input_symbols={'ab'}, transitions={'q0': {'ab': 'q0'}},
        initial_state='q0', final_states={'q0'})
    with pytest.raises(ValueError, match='un seul caractère'):
        automate.to_regex_arden()


def test_to_regex_arden_ne_depend_pas_de_l_ordre_de_construction():
    direct = ExtendedNFA(
        states={'q0', 'q1', 'q2'}, input_symbols=AB,
        transitions={'q0': {'a': {'q1', 'q2'}}, 'q1': {'b': {'q0'}}, 'q2': {}},
        initial_state='q0', final_states={'q2'})
    inverse = ExtendedNFA(
        states={'q2', 'q1', 'q0'}, input_symbols=AB,
        transitions={'q2': {}, 'q1': {'b': {'q0'}}, 'q0': {'a': {'q2', 'q1'}}},
        initial_state='q0', final_states={'q2'})
    assert direct.to_regex_arden() == inverse.to_regex_arden()


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
    'ε', '∅', 'a∅', 'a|∅', '(ε|a)b',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_to_regex_arden_meme_langage_que_l_automate(texte):
    """Automates de Thompson (avec transitions epsilon) : on relit le
    résultat avec Thompson et on compare mot par mot."""
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    retour = ExtendedNFA.from_regex_thompson(automate.to_regex_arden(),
                                             input_symbols=AB)
    for mot in MOTS:
        assert retour.accepts_input(mot) == automate.accepts_input(mot), mot


@pytest.mark.parametrize('texte', [e for e in EXPRESSIONS
                                   if e not in ('ε', '∅', 'a∅', 'a|∅')])
def test_to_regex_arden_contre_re_de_python(texte):
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    resultat = automate.to_regex_arden()
    for mot in MOTS:
        attendu = automate.accepts_input(mot)
        assert _accepte_regex(resultat, mot) == attendu, mot


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_arden_et_elimination_d_etats_donnent_le_meme_langage(texte):
    """Deux méthodes différentes pour le même automate."""
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    par_arden = ExtendedNFA.from_regex_thompson(automate.to_regex_arden(),
                                                input_symbols=AB)
    par_elimination = ExtendedNFA.from_regex_thompson(automate.to_regex(),
                                                      input_symbols=AB)
    for mot in MOTS:
        attendu = par_elimination.accepts_input(mot)
        assert par_arden.accepts_input(mot) == attendu, mot


def test_to_regex_arden_automate_deterministe_plus_grand():
    """Nombre de b multiple de 3 : 3 états, tous les ordres."""
    automate = ExtendedDFA(
        states={'r0', 'r1', 'r2'}, input_symbols=AB,
        transitions={'r0': {'a': 'r0', 'b': 'r1'},
                     'r1': {'a': 'r1', 'b': 'r2'},
                     'r2': {'a': 'r2', 'b': 'r0'}},
        initial_state='r0', final_states={'r0'})
    for ordre in itertools.permutations(['r0', 'r1', 'r2']):
        resultat = automate.to_regex_arden(order=ordre)
        for mot in MOTS:
            attendu = mot.count('b') % 3 == 0
            assert _accepte_regex(resultat, mot) == attendu, (ordre, mot)


def test_to_regex_arden_ne_modifie_pas_l_automate():
    automate = _dfa_exemple()
    avant = (automate.states, automate.final_states, automate.initial_state)
    automate.to_regex_arden()
    assert avant == (automate.states, automate.final_states,
                     automate.initial_state)
