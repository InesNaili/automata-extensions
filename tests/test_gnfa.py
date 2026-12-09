"""Tests de `ExtendedGNFA`, de `to_gnfa` et de `to_regex` (n°39 et n°53)."""

import itertools
import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA

from automata_extensions.fa import (
    ExtendedDFA, ExtendedGNFA, ExtendedNFA,
)

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]


def _dfa_exemple():
    """Les mots qui se terminent par a. Même automate que dans le cours."""
    return ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0',
        final_states={'q1'},
    )


def _nfa_exemple():
    """q0 -a,b,ε-> q1 ; q1 -a-> q1 ; q1 -b-> q2. Final : q2."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols=AB,
        transitions={'q0': {'a': {'q1'}, 'b': {'q1'}, '': {'q1'}},
                     'q1': {'a': {'q1'}, 'b': {'q2'}},
                     'q2': {}},
        initial_state='q0',
        final_states={'q2'},
    )


def _transitions(automate):
    return {origine: dict(par_cible)
            for origine, par_cible in automate.transitions.items()}


def _accepte_regex(texte, mot):
    """Arbitre : le module `re` de Python (sauf pour ε et ∅)."""
    if texte == '∅':
        return False
    if texte == 'ε':
        return mot == ''
    return re.fullmatch(texte, mot) is not None


def _accepte_gnfa(g, mot):
    """Arbitre indépendant : lit `mot` dans l'automate généralisé `g`.

    La bibliothèque ne sait pas lire un mot dans un GNFA (sa méthode
    `accepts_input` lève NotImplementedError). On suit donc les
    transitions, et le module `re` de Python vérifie chaque étiquette sur
    la partie du mot qu'elle lit.
    """
    n = len(mot)
    atteints = [set() for _ in range(n + 1)]
    atteints[0].add(g.initial_state)
    for i in range(n + 1):
        pile = list(atteints[i])
        while pile:
            origine = pile.pop()
            for cible, etiquette in g.transitions.get(origine, {}).items():
                if etiquette is None:
                    continue
                for j in range(i, n + 1):
                    if cible not in atteints[j] and re.fullmatch(
                            etiquette, mot[i:j]):
                        atteints[j].add(cible)
                        if j == i:
                            pile.append(cible)
    return g.final_state in atteints[n]


# ---------------------------------------------------------------------------
# to_gnfa
# ---------------------------------------------------------------------------

def test_to_gnfa_deterministe_a_la_main():
    g = _dfa_exemple().to_gnfa()
    assert isinstance(g, ExtendedGNFA)
    assert g.states == {'q0', 'q1', 'debut', 'fin'}
    assert (g.initial_state, g.final_state) == ('debut', 'fin')
    assert _transitions(g) == {
        'debut': {'q0': '', 'q1': None, 'fin': None},
        'q0': {'q0': 'b', 'q1': 'a', 'fin': None},
        'q1': {'q0': 'b', 'q1': 'a', 'fin': ''},
    }


def test_to_gnfa_reunit_les_lettres_et_epsilon():
    g = _nfa_exemple().to_gnfa()
    assert _transitions(g)['q0']['q1'] == '(a|b)?'
    assert _transitions(g)['q1']['q2'] == 'b'
    assert _transitions(g)['q2']['fin'] == ''


def test_to_gnfa_noms_deja_pris():
    automate = ExtendedDFA(
        states={'debut', 'fin'}, input_symbols={'a'},
        transitions={'debut': {'a': 'fin'}, 'fin': {'a': 'fin'}},
        initial_state='debut', final_states={'fin'},
    )
    g = automate.to_gnfa()
    assert (g.initial_state, g.final_state) == ('debut_', 'fin_')
    assert g.states == {'debut', 'fin', 'debut_', 'fin_'}


def test_to_gnfa_etat_initial_et_final():
    automate = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                           transitions={'q0': {'a': {'q0'}}},
                           initial_state='q0', final_states={'q0'})
    assert _transitions(automate.to_gnfa()) == {
        'debut': {'q0': '', 'fin': None},
        'q0': {'q0': 'a', 'fin': ''},
    }


def test_to_gnfa_refuse_les_symboles_de_plusieurs_caracteres():
    automate = ExtendedDFA(
        states={'q0'}, input_symbols={'ab'},
        transitions={'q0': {'ab': 'q0'}},
        initial_state='q0', final_states={'q0'},
    )
    with pytest.raises(ValueError, match='un seul caractère'):
        automate.to_gnfa()


@pytest.mark.parametrize('fabrique', [_dfa_exemple, _nfa_exemple])
def test_to_gnfa_meme_langage_que_l_automate(fabrique):
    """Le langage de l'automate généralisé est celui de l'automate."""
    automate = fabrique()
    g = automate.to_gnfa()
    for mot in MOTS[:63]:                       # mots de longueur <= 5
        assert _accepte_gnfa(g, mot) == automate.accepts_input(mot), mot


def test_to_gnfa_ne_modifie_pas_l_automate():
    automate = _nfa_exemple()
    avant = (automate.states, automate.final_states, automate.initial_state)
    automate.to_gnfa()
    assert avant == (automate.states, automate.final_states,
                     automate.initial_state)


def test_to_gnfa_d_un_automate_generalise_est_lui_meme():
    g = _dfa_exemple().to_gnfa()
    assert g.to_gnfa() is g


# ---------------------------------------------------------------------------
# eliminate_state (n°39)
# ---------------------------------------------------------------------------

def test_eliminate_state_a_la_main():
    g = _dfa_exemple().to_gnfa().eliminate_state('q1')
    assert g.states == {'debut', 'q0', 'fin'}
    assert _transitions(g) == {
        'debut': {'q0': '', 'fin': None},
        'q0': {'q0': 'b|aa*b', 'fin': 'aa*'},
    }


def test_eliminate_state_puis_dernier_etat():
    g = _dfa_exemple().to_gnfa().eliminate_state('q1').eliminate_state('q0')
    assert _transitions(g) == {'debut': {'fin': '(b|aa*b)*aa*'}}


def test_eliminate_state_erreurs():
    g = _dfa_exemple().to_gnfa()
    with pytest.raises(ValueError, match='pas un état'):
        g.eliminate_state('zzz')
    with pytest.raises(ValueError, match='initial ou final'):
        g.eliminate_state('debut')
    with pytest.raises(ValueError, match='initial ou final'):
        g.eliminate_state('fin')


def test_eliminate_state_ne_modifie_pas_l_original():
    g = _dfa_exemple().to_gnfa()
    avant = (g.states, _transitions(g))
    nouveau = g.eliminate_state('q0')
    assert (g.states, _transitions(g)) == avant
    assert isinstance(nouveau, ExtendedGNFA)
    assert 'q0' not in nouveau.states


@pytest.mark.parametrize('fabrique', [_dfa_exemple, _nfa_exemple])
def test_eliminate_state_conserve_le_langage(fabrique):
    """Le langage est le même avant et après chaque élimination."""
    g = fabrique().to_gnfa()
    for etat in sorted(g.states - {g.initial_state, g.final_state}):
        h = g.eliminate_state(etat)
        for mot in MOTS[:63]:
            assert _accepte_gnfa(h, mot) == _accepte_gnfa(g, mot), (etat, mot)


# ---------------------------------------------------------------------------
# to_regex (n°53)
# ---------------------------------------------------------------------------

def test_to_regex_deterministe_a_la_main():
    assert _dfa_exemple().to_regex() == 'b*a(a|bb*a)*'


def test_to_regex_choix_de_l_ordre():
    automate = _dfa_exemple()
    assert automate.to_regex(order=['q0', 'q1']) == 'b*a(a|bb*a)*'
    assert automate.to_regex(order=['q1', 'q0']) == '(b|aa*b)*aa*'
    assert automate.to_regex(order=iter(['q1', 'q0'])) == '(b|aa*b)*aa*'


@pytest.mark.parametrize('ordre', [['q0'], ['q0', 'q0'], ['q0', 'q2'],
                                   ['q0', 'q1', 'debut']])
def test_to_regex_ordre_invalide(ordre):
    with pytest.raises(ValueError, match='order'):
        _dfa_exemple().to_regex(order=ordre)


def test_to_regex_langage_vide():
    sans_final = ExtendedDFA(
        states={'q0'}, input_symbols={'a'}, transitions={'q0': {'a': 'q0'}},
        initial_state='q0', final_states=set())
    assert sans_final.to_regex() == '∅'
    inaccessible = ExtendedNFA(
        states={'q0', 'q1'}, input_symbols={'a'},
        transitions={'q0': {'a': {'q0'}}, 'q1': {}},
        initial_state='q0', final_states={'q1'})
    assert inaccessible.to_regex() == '∅'


def test_to_regex_mot_vide_seul():
    automate = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                           transitions={'q0': {}}, initial_state='q0',
                           final_states={'q0'})
    assert automate.to_regex() == 'ε'


def test_to_regex_langage_de_un_seul_etat_avec_boucle():
    automate = ExtendedNFA(states={'q0'}, input_symbols={'a'},
                           transitions={'q0': {'a': {'q0'}}},
                           initial_state='q0', final_states={'q0'})
    assert automate.to_regex() == 'a*'


def test_to_regex_ne_depend_pas_de_l_ordre_de_construction():
    direct = ExtendedNFA(
        states={'q0', 'q1', 'q2'}, input_symbols=AB,
        transitions={'q0': {'a': {'q1', 'q2'}}, 'q1': {'b': {'q0'}}, 'q2': {}},
        initial_state='q0', final_states={'q2'})
    inverse = ExtendedNFA(
        states={'q2', 'q1', 'q0'}, input_symbols=AB,
        transitions={'q2': {}, 'q1': {'b': {'q0'}}, 'q0': {'a': {'q2', 'q1'}}},
        initial_state='q0', final_states={'q2'})
    assert direct.to_regex() == inverse.to_regex()


EXPRESSIONS = [
    'a', 'ab', 'a|b', 'a*', 'a+', 'a?', '(a|b)*abb', 'a(b|a)*b', '(ab)*|b+',
    '((a|b)a?)*', 'a*b*a*', '(a?b)+', '(a|b)(a|b)?(a|b)', '(a*)*',
    'ε', '∅', 'a∅', 'a|∅', '(ε|a)b',
]


@pytest.mark.parametrize('texte', EXPRESSIONS)
def test_to_regex_aller_retour_avec_thompson(texte):
    """regex -> automate de Thompson -> regex : même langage."""
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    retour = ExtendedNFA.from_regex_thompson(automate.to_regex(),
                                             input_symbols=AB)
    for mot in MOTS:
        assert retour.accepts_input(mot) == automate.accepts_input(mot), mot


@pytest.mark.parametrize(
    'texte',
    [e for e in EXPRESSIONS if e not in ('ε', '∅', 'a∅', 'a|∅')])
def test_to_regex_contre_re_de_python(texte):
    """Arbitre : le module `re` de Python lit l'expression produite."""
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    resultat = automate.to_regex()
    for mot in MOTS:
        attendu = automate.accepts_input(mot)
        assert _accepte_regex(resultat, mot) == attendu, mot


@pytest.mark.parametrize('ordre', list(itertools.permutations(['q0', 'q1'])))
def test_to_regex_tous_les_ordres_donnent_le_meme_langage(ordre):
    automate = _dfa_exemple()
    resultat = automate.to_regex(order=ordre)
    for mot in MOTS:
        attendu = automate.accepts_input(mot)
        assert _accepte_regex(resultat, mot) == attendu, mot


def test_to_regex_automate_deterministe_plus_grand():
    """Nombre de b multiple de 3, sur {a, b} : 3 états, tous les ordres."""
    automate = ExtendedDFA(
        states={'r0', 'r1', 'r2'}, input_symbols=AB,
        transitions={'r0': {'a': 'r0', 'b': 'r1'},
                     'r1': {'a': 'r1', 'b': 'r2'},
                     'r2': {'a': 'r2', 'b': 'r0'}},
        initial_state='r0', final_states={'r0'})
    for ordre in itertools.permutations(['r0', 'r1', 'r2']):
        resultat = automate.to_regex(order=ordre)
        for mot in MOTS:
            attendu = mot.count('b') % 3 == 0
            assert _accepte_regex(resultat, mot) == attendu, (ordre, mot)


# ---------------------------------------------------------------------------
# Automate généralisé écrit à la main, et comparaison avec la bibliothèque
# ---------------------------------------------------------------------------

def _gnfa_de_la_bibliotheque():
    """Mêmes états et étiquettes que `GNFA.from_dfa` (valeurs relevées)."""
    return ExtendedGNFA(
        states={'q0', 'q1', 0, 1},
        input_symbols=AB,
        transitions={
            'q0': {'q1': 'a', 'q0': 'b', 1: None},
            'q1': {'q1': 'a', 'q0': 'b', 1: ''},
            0: {'q0': '', 'q1': None, 1: None},
        },
        initial_state=0,
        final_state=1,
    )


def test_to_regex_d_un_gnfa_ecrit_a_la_main_contre_la_bibliotheque():
    ours = _gnfa_de_la_bibliotheque().to_regex()
    eux = GNFA.from_dfa(DFA(
        states={'q0', 'q1'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1'})).to_regex()
    assert eux == 'b*a(bb*a|a)*'                       # relevé sur la machine
    for mot in MOTS:
        assert _accepte_regex(ours, mot) == _accepte_regex(eux, mot), mot
