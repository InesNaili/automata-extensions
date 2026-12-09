"""Tests des algorithmes d'analyse sur l'automate déterministe étendu."""

import itertools
import pytest
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata.fa.nfa import NFA
from automata.fa.dfa import DFA


def test_accessible_states():
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2'}


def test_accessible_states_etat_inaccessible():
    """q2 n'est atteint par aucune transition : il doit être exclu."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q1', 'b': 'q0'},
            'q2': {'a': 'q2', 'b': 'q2'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.accessible_states() == {'q0', 'q1'}


def test_accessible_states_un_seul_etat():
    """Le cas minimal : l'état initial est toujours accessible."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.accessible_states() == {'q0'}


def test_accessible_states_cycle():
    """Un cycle q0 -> q1 -> q2 -> q0 : l'algorithme doit s'arrêter."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2'}


def test_accessible_states_etat_puits():
    """Le puits est atteint par la lettre 'b' : il est donc accessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'puits'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'puits'},
            'q1': {'a': 'q1', 'b': 'puits'},
            'puits': {'a': 'puits', 'b': 'puits'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.accessible_states() == {'q0', 'q1', 'puits'}


def test_accessible_states_plusieurs_composantes():
    """Deux composantes séparées : seule celle de l'état initial compte."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.accessible_states() == {'q0', 'q1'}


def test_accessible_states_losange():
    """q3 est atteint par deux chemins : ce n'est pas un cycle."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q3'},
            'q2': {'a': 'q3'},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q3'},
        allow_partial=True
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2', 'q3'}


def test_accessible_states_chaine_longue():
    """Un long chemin q0 -> q1 -> q2 -> q3 -> q4."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q4'},
            'q4': {'a': 'q4'}
        },
        initial_state='q0',
        final_states={'q4'}
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2', 'q3', 'q4'}


def test_accessible_states_final_inaccessible():
    """Un état final que personne n'atteint n'est pas accessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q0'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.accessible_states() == {'q0'}


def test_accessible_states_etat_initial_renomme():
    """L'état initial ne s'appelle pas forcément q0."""
    automate = ExtendedDFA(
        states={'depart', 'fin'},
        input_symbols={'a'},
        transitions={
            'depart': {'a': 'fin'},
            'fin': {'a': 'fin'}
        },
        initial_state='depart',
        final_states={'fin'}
    )
    assert automate.accessible_states() == {'depart', 'fin'}


def test_accessible_states_retourne_un_frozenset():
    """Le PDF demande des structures immuables (§4.2)."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert isinstance(automate.accessible_states(), frozenset)


def test_accessible_states_ne_modifie_pas_l_automate():
    """Appeler la méthode ne doit rien changer à l'automate."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    premier = automate.accessible_states()
    deuxieme = automate.accessible_states()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres
    assert premier == deuxieme


def test_coaccessible_states():
    """q3 est accessible mais ne mène jamais à un état final."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q3'},
            'q1': {'a': 'q2'},
            'q2': {},
            'q3': {'a': 'q3', 'b': 'q3'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    assert automate.coaccessible_states() == {'q0', 'q1', 'q2'}


def test_coaccessible_states_aucun_etat_final():
    """Sans état final, aucun état n'est coaccessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states=set()
    )
    assert automate.coaccessible_states() == set()


def test_coaccessible_states_un_seul_etat():
    """Un état final est toujours coaccessible (chemin de longueur nulle)."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.coaccessible_states() == {'q0'}


def test_coaccessible_states_initial_non_coaccessible():
    """q0 boucle sans jamais atteindre un état final : il n'est pas
    coaccessible. q1 l'est, bien qu'aucun chemin de q0 n'y mène."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q0'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.coaccessible_states() == {'q1', 'q2'}


def test_coaccessible_states_cycle():
    """Un cycle q0 -> q1 -> q2 -> q0 : l'algorithme doit s'arrêter."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.coaccessible_states() == {'q0', 'q1', 'q2'}


def test_coaccessible_states_losange():
    """Deux chemins différents mènent au même état final."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q3'},
            'q2': {'a': 'q3'},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q3'},
        allow_partial=True
    )
    assert automate.coaccessible_states() == {'q0', 'q1', 'q2', 'q3'}


def test_coaccessible_states_plusieurs_finals_et_puits():
    """On part de tous les états finaux. Le puits q3 est accessible
    mais n'est pas coaccessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q1', 'b': 'q3'},
            'q2': {'a': 'q2', 'b': 'q3'},
            'q3': {'a': 'q3', 'b': 'q3'}
        },
        initial_state='q0',
        final_states={'q1', 'q2'}
    )
    assert automate.coaccessible_states() == {'q0', 'q1', 'q2'}


def test_coaccessible_states_retourne_un_frozenset():
    """Le PDF demande des structures immuables (§4.2)."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert isinstance(automate.coaccessible_states(), frozenset)


def test_coaccessible_states_ne_modifie_pas_l_automate():
    """Appeler la méthode ne doit rien changer à l'automate."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    premier = automate.coaccessible_states()
    deuxieme = automate.coaccessible_states()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres
    assert premier == deuxieme


def test_useful_states():
    """q3 (puits) est accessible mais pas coaccessible.
    q4 est coaccessible mais pas accessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q3'},
            'q1': {'a': 'q2'},
            'q2': {},
            'q3': {'a': 'q3', 'b': 'q3'},
            'q4': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    assert automate.useful_states() == {'q0', 'q1', 'q2'}


def test_trim_supprime_puits_et_etat_inaccessible():
    """q3 (puits) et q4 (inaccessible) disparaissent."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q3'},
            'q1': {'a': 'q2'},
            'q2': {},
            'q3': {'a': 'q3', 'b': 'q3'},
            'q4': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    emonde = automate.trim()
    assert emonde.states == {'q0', 'q1', 'q2'}
    assert emonde.transitions == {
        'q0': {'a': 'q1'},
        'q1': {'a': 'q2'},
        'q2': {}
    }
    assert emonde.initial_state == 'q0'
    assert emonde.final_states == {'q2'}


def test_trim_automate_deja_emonde():
    """Tous les états sont utiles : rien ne change."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    emonde = automate.trim()
    assert emonde.states == {'q0', 'q1'}
    assert emonde.transitions == {'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}}


def test_trim_etat_final_inaccessible():
    """q3 est final mais inaccessible : il disparaît avec q2."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q1', 'q3'}
    )
    emonde = automate.trim()
    assert emonde.states == {'q0', 'q1'}
    assert emonde.final_states == {'q1'}


def test_trim_ne_modifie_pas_l_automate():
    """L'automate d'origine garde tous ses états."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    automate.trim()
    assert automate.states == {'q0', 'q1', 'q2'}


def test_trim_retourne_un_extended_dfa():
    """Le résultat est de la même classe, donc on peut chaîner."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    emonde = automate.trim()
    assert isinstance(emonde, ExtendedDFA)
    assert emonde.trim().states == emonde.states


def test_trim_langage_vide():
    """Choix provisoire : on garde seulement l'état initial."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    emonde = automate.trim()
    assert emonde.states == {'q0'}
    assert emonde.final_states == set()


def test_is_complete_automate_complet():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q1', 'b': 'q0'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_complete() is True


def test_is_complete_automate_partiel():
    """L'automate du PDF : q0 n'a pas de transition par 'b'."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    assert automate.is_complete() is False


def test_is_complete_un_seul_etat():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.is_complete() is True


def test_is_complete_etat_sans_transition():
    """q1 n'a aucune transition."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    assert automate.is_complete() is False


def test_is_complete_lettre_manquante_dans_un_seul_etat():
    """q0 est complet, mais q1 n'a pas de transition par 'b'."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q0', 'b': 'q0'},
            'q1': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    assert automate.is_complete() is False


def test_complete_ajoute_un_puits():
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    resultat = automate.complete()
    assert resultat.states == {'q0', 'q1', 'q2', 'puits'}
    assert resultat.transitions == {
        'q0': {'a': 'q1', 'b': 'puits'},
        'q1': {'a': 'puits', 'b': 'q2'},
        'q2': {'a': 'q2', 'b': 'puits'},
        'puits': {'a': 'puits', 'b': 'puits'}
    }
    assert resultat.final_states == {'q2'}


def test_complete_automate_deja_complet():
    """Pas de puits ajouté si l'automate est déjà complet."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    resultat = automate.complete()
    assert resultat.states == {'q0', 'q1'}


def test_complete_nom_du_puits_deja_pris():
    """Un état s'appelle déjà 'puits' : le nouveau puits est renommé."""
    automate = ExtendedDFA(
        states={'q0', 'puits'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'puits'},
            'puits': {'a': 'puits'}
        },
        initial_state='q0',
        final_states={'puits'},
        allow_partial=True
    )
    resultat = automate.complete()
    assert resultat.states == {'q0', 'puits', 'puits_'}


def test_complete_resultat_est_complet():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q0'}},
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    assert automate.complete().is_complete() is True


def test_complete_ne_change_pas_le_langage():
    """On teste sur le résultat : le puits n'est jamais final."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    resultat = automate.complete()
    assert resultat.accepts_input('ab') is True
    assert resultat.accepts_input('abaa') is True
    assert resultat.accepts_input('b') is False
    assert resultat.accepts_input('aa') is False


def test_complete_ne_modifie_pas_l_automate():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q0'}},
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    automate.complete()
    assert automate.states == {'q0', 'q1'}
    assert automate.transitions == {'q0': {'a': 'q1'}, 'q1': {'b': 'q0'}}


def test_complete_puis_trim_redonne_l_automate_emonde():
    """complete() et trim() sont inverses l'un de l'autre."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    direct = automate.trim()
    aller_retour = automate.complete().trim()
    assert aller_retour.states == direct.states
    assert aller_retour.transitions == direct.transitions


def test_complete_retourne_un_extended_dfa():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )
    resultat = automate.complete()
    assert isinstance(resultat, ExtendedDFA)
    assert resultat.complete().states == resultat.states


def test_nfa_accessible_states_avec_epsilon():
    """q2 n'est atteint que par une transition epsilon."""
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': {'q0', 'q1'}, '': {'q2'}},
            'q1': {'b': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2'}


def test_nfa_accessible_states_chaine_d_epsilon():
    """Seulement des epsilon : q0 -> q1 -> q2."""
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.accessible_states() == {'q0', 'q1', 'q2'}


def test_nfa_accessible_states_etat_inaccessible():
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': {'q1'}},
            'q1': {},
            'q2': {'a': {'q1'}}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.accessible_states() == {'q0', 'q1'}


def test_nfa_coaccessible_states_avec_epsilon():
    """q1 mène à l'état final q2 par un epsilon, donc q0 aussi."""
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': {'q1'}},
            'q1': {'': {'q2'}},
            'q2': {},
            'q3': {'a': {'q3'}}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.coaccessible_states() == {'q0', 'q1', 'q2'}


def test_from_dfa_renvoie_un_extended_nfa():
    """La méthode de la bibliothèque renvoie-t-elle bien notre classe ?"""
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    nfa = ExtendedNFA.from_dfa(dfa)
    assert isinstance(nfa, ExtendedNFA)
    assert nfa.accessible_states() == dfa.accessible_states()


def test_complement_automate_complet():
    """Mêmes transitions, états finaux échangés."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q1', 'b': 'q0'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    resultat = automate.complement()
    assert resultat.states == {'q0', 'q1'}
    assert resultat.final_states == {'q0'}
    assert resultat.transitions == automate.transitions


def test_complement_automate_incomplet_ajoute_un_puits_final():
    """Le puits devient final : il accepte les mots qui bloquaient."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    resultat = automate.complement()
    assert resultat.states == {'q0', 'q1', 'q2', 'puits'}
    assert resultat.final_states == {'q0', 'q1', 'puits'}


def test_complement_inverse_le_langage():
    """Un mot est accepté par l'un si et seulement s'il est rejeté
    par l'autre."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    resultat = automate.complement()
    for mot in ['', 'a', 'b', 'ab', 'aba', 'abb', 'ba', 'aa', 'abaa']:
        assert (resultat.accepts_input(mot)
                != automate.complete().accepts_input(mot))


def test_complement_du_complement_redonne_le_meme_langage():
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    double = automate.complement().complement()
    for mot in ['', 'a', 'b', 'ab', 'aba', 'abb', 'ba', 'aa', 'abaa']:
        assert (double.accepts_input(mot)
                == automate.complete().accepts_input(mot))


def test_complement_sans_etat_final_accepte_tout():
    """Langage vide : son complément est l'ensemble de tous les mots."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0',
        final_states=set()
    )
    resultat = automate.complement()
    assert resultat.final_states == {'q0'}
    for mot in ['', 'a', 'b', 'abab']:
        assert resultat.accepts_input(mot) is True


def test_complement_tous_les_etats_finaux_accepte_rien():
    """Langage universel : son complément est le langage vide."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    resultat = automate.complement()
    assert resultat.final_states == set()
    for mot in ['', 'a', 'aaa']:
        assert resultat.accepts_input(mot) is False


def test_complement_ne_modifie_pas_l_automate():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q0'}},
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    automate.complement()
    assert automate.states == {'q0', 'q1'}
    assert automate.final_states == {'q1'}
    assert automate.transitions == {'q0': {'a': 'q1'}, 'q1': {'b': 'q0'}}


def test_complement_retourne_un_extended_dfa():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert isinstance(automate.complement(), ExtendedDFA)


def _mots_de_test():
    return ['', 'a', 'b', 'ab', 'ba', 'aab', 'bab', 'abab', 'baba',
            'bba', 'abb', 'aabb']


def _automate_mots_finissant_par_ab():
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q1', 'b': 'q2'},
            'q2': {'a': 'q1', 'b': 'q0'}
        },
        initial_state='q0',
        final_states={'q2'}
    )


def test_reverse_mot_inverse():
    """L'original accepte 'ab', le miroir accepte 'ba' et pas 'ab'."""
    automate = _automate_mots_finissant_par_ab()
    miroir = automate.reverse()
    assert automate.accepts_input('ab') is True
    assert miroir.accepts_input('ba') is True
    assert miroir.accepts_input('ab') is False


def test_reverse_propriete_du_miroir():
    """Le miroir accepte w si et seulement si l'original accepte w inversé."""
    automate = _automate_mots_finissant_par_ab()
    miroir = automate.reverse()
    for mot in _mots_de_test():
        assert miroir.accepts_input(mot) == automate.accepts_input(mot[::-1])


def test_reverse_mot_vide():
    """Langage a* : le mot vide est accepté, avant comme après."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q0', 'b': 'q1'},
            'q1': {'a': 'q1', 'b': 'q1'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    miroir = automate.reverse()
    assert miroir.accepts_input('') is True
    assert miroir.accepts_input('aaa') is True
    assert miroir.accepts_input('b') is False


def test_reverse_deux_fois_redonne_le_meme_langage():
    automate = _automate_mots_finissant_par_ab()
    double = automate.reverse().reverse()
    for mot in _mots_de_test():
        assert double.accepts_input(mot) == automate.accepts_input(mot)


def test_reverse_retourne_un_extended_nfa():
    miroir = _automate_mots_finissant_par_ab().reverse()
    assert isinstance(miroir, ExtendedNFA)
    assert not isinstance(miroir, ExtendedDFA)


def test_reverse_ne_modifie_pas_l_automate():
    automate = _automate_mots_finissant_par_ab()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.reverse()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_reverse_automate_incomplet():
    """L'automate du PDF (langage a b a*) est incomplet."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    miroir = automate.reverse()
    complet = automate.complete()
    for mot in ['', 'a', 'b', 'ab', 'ba', 'aba', 'abaa', 'aaba', 'abab']:
        assert miroir.accepts_input(mot) == complet.accepts_input(mot[::-1])


def _automate_du_pdf():
    """L'automate incomplet du PDF : langage a b a*."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )


def test_quotient_gauche_etat_initial():
    """Lire le mot depuis l'état initial donne le nouvel état initial."""
    automate = _automate_mots_finissant_par_ab()
    assert automate.quotient_gauche('').initial_state == 'q0'
    assert automate.quotient_gauche('a').initial_state == 'q1'
    assert automate.quotient_gauche('b').initial_state == 'q0'
    assert automate.quotient_gauche('ab').initial_state == 'q2'


def test_quotient_gauche_definition():
    """Le quotient accepte w si et seulement si l'original accepte uw."""
    automate = _automate_mots_finissant_par_ab()
    for u in ['', 'a', 'b', 'ab', 'ba', 'aab']:
        quotient = automate.quotient_gauche(u)
        for w in _mots_de_test():
            assert quotient.accepts_input(w) == automate.accepts_input(u + w)


def test_quotient_gauche_enchaine():
    """Quotienter par 'a' puis par 'b' revient à quotienter par 'ab'."""
    automate = _automate_mots_finissant_par_ab()
    deux_fois = automate.quotient_gauche('a').quotient_gauche('b')
    for w in _mots_de_test():
        assert deux_fois.accepts_input(w) == automate.accepts_input('ab' + w)


def test_quotient_gauche_mot_qui_bloque():
    """Le mot 'b' bloque (q0 n'a pas de transition par b) : langage vide."""
    quotient = _automate_du_pdf().quotient_gauche('b')
    for w in ['', 'a', 'b', 'ab', 'aba', 'baa']:
        assert quotient.accepts_input(w) is False


def test_quotient_gauche_lettre_hors_alphabet():
    with pytest.raises(ValueError):
        _automate_mots_finissant_par_ab().quotient_gauche('c')


def test_quotient_droit_etats_finaux():
    """Un état est final si lire le mot depuis lui mène à un état final."""
    automate = _automate_mots_finissant_par_ab()
    assert automate.quotient_droit('').final_states == {'q2'}
    assert automate.quotient_droit('b').final_states == {'q1'}
    assert automate.quotient_droit('ab').final_states == {'q0', 'q1', 'q2'}


def test_quotient_droit_definition():
    """Le quotient accepte w si et seulement si l'original accepte wu."""
    automate = _automate_mots_finissant_par_ab()
    for u in ['', 'a', 'b', 'ab', 'ba', 'aab']:
        quotient = automate.quotient_droit(u)
        for w in _mots_de_test():
            assert quotient.accepts_input(w) == automate.accepts_input(w + u)


def test_quotient_droit_automate_incomplet():
    """On compare avec la version complétée de l'automate du PDF."""
    automate = _automate_du_pdf()
    complet = automate.complete()
    for u in ['', 'a', 'b', 'ab']:
        quotient = automate.quotient_droit(u)
        for w in ['', 'a', 'b', 'ab', 'aba', 'abaa', 'ba']:
            assert quotient.accepts_input(w) == complet.accepts_input(w + u)


def test_quotient_droit_lettre_hors_alphabet():
    with pytest.raises(ValueError):
        _automate_mots_finissant_par_ab().quotient_droit('c')


def test_quotients_retournent_un_extended_dfa():
    automate = _automate_mots_finissant_par_ab()
    assert isinstance(automate.quotient_gauche('a'), ExtendedDFA)
    assert isinstance(automate.quotient_droit('a'), ExtendedDFA)


def test_quotients_ne_modifient_pas_l_automate():
    automate = _automate_du_pdf()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.quotient_gauche('a')
    automate.quotient_droit('a')
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _automate_avec_puits_et_inaccessible():
    """q3 est un puits (accessible, pas coaccessible).
    q4 mène à l'état final mais rien ne l'atteint (coaccessible,
    pas accessible)."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q3'},
            'q1': {'a': 'q2'},
            'q2': {},
            'q3': {'a': 'q3', 'b': 'q3'},
            'q4': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )


def test_is_accessible_etat_initial():
    assert _automate_avec_puits_et_inaccessible().is_accessible('q0') is True


def test_is_accessible_etat_atteignable():
    """Le puits est accessible : on peut l'atteindre depuis q0."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_accessible('q2') is True
    assert automate.is_accessible('q3') is True


def test_is_accessible_etat_inaccessible():
    assert _automate_avec_puits_et_inaccessible().is_accessible('q4') is False


def test_is_accessible_etat_inconnu():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_accessible('inconnu') is False


def test_is_coaccessible_etat_final():
    """Un état final est coaccessible (chemin de longueur nulle)."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_coaccessible('q2') is True


def test_is_coaccessible_etat_qui_mene_a_un_final():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_coaccessible('q0') is True
    assert automate.is_coaccessible('q1') is True
    assert automate.is_coaccessible('q4') is True


def test_is_coaccessible_puits():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_coaccessible('q3') is False


def test_is_coaccessible_etat_inconnu():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_coaccessible('inconnu') is False


def test_accessible_et_coaccessible_sont_deux_notions_differentes():
    """Erreur fréquente du PDF (§4.9) : confondre les deux."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_accessible('q3') is True
    assert automate.is_coaccessible('q3') is False
    assert automate.is_accessible('q4') is False
    assert automate.is_coaccessible('q4') is True


def test_appartenance_nfa_avec_epsilon():
    """q1 n'est atteint que par un epsilon. q3 mène à l'état final
    mais rien ne l'atteint."""
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q2'}},
            'q2': {},
            'q3': {'a': {'q2'}}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.is_accessible('q1') is True
    assert automate.is_accessible('q3') is False
    assert automate.is_coaccessible('q0') is True
    assert automate.is_coaccessible('q3') is True


def test_is_trim_automate_emonde():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_trim() is True


def test_is_trim_avec_puits():
    """q2 est un puits : accessible mais pas coaccessible."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q1', 'b': 'q2'},
            'q2': {'a': 'q2', 'b': 'q2'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_trim() is False


def test_is_trim_avec_etat_inaccessible():
    """q1 mène à l'état final mais rien ne l'atteint."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}, 'q1': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.is_trim() is False


def test_is_trim_un_seul_etat_final():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.is_trim() is True


def test_is_trim_apres_trim():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.is_trim() is False
    assert automate.trim().is_trim() is True


def test_is_trim_complete_ajoute_un_puits():
    """complete() et trim() sont inverses : compléter casse l'émondage."""
    automate = _automate_du_pdf()
    assert automate.is_trim() is True
    assert automate.complete().is_trim() is False


def test_is_trim_nfa_avec_epsilon():
    emonde = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    avec_etat_mort = ExtendedNFA(
        states={'q0', 'q1', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': {'q1', 'q3'}},
            'q1': {},
            'q3': {'a': {'q3'}}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert emonde.is_trim() is True
    assert avec_etat_mort.is_trim() is False


def test_is_empty_sans_etat_final():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states=set()
    )
    assert automate.is_empty() is True


def test_is_empty_etat_final_inaccessible():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_empty() is True


def test_is_empty_etat_final_accessible():
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q1'}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_empty() is False


def test_is_empty_etat_initial_final():
    """Le mot vide est accepté : le langage n'est pas vide."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.is_empty() is False


def test_is_empty_cycle_sans_etat_final():
    """Un cycle accessible ne suffit pas : il faut un état final."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q0'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.is_empty() is True


def test_is_empty_nfa_avec_epsilon():
    atteint = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'': {'q1'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )
    inatteint = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': {'q0'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert atteint.is_empty() is False
    assert inatteint.is_empty() is True


def test_is_empty_et_complement():
    """Le complément du langage vide est universel, et inversement."""
    vide = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states=set()
    )
    universel = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert vide.is_empty() is True
    assert vide.complement().is_empty() is False
    assert universel.is_empty() is False
    assert universel.complement().is_empty() is True


def test_reachable_states_from_etat_initial():
    """Depuis l'état initial, on retrouve les états accessibles."""
    automate = _automate_avec_puits_et_inaccessible()
    assert (automate.reachable_states_from('q0')
            == automate.accessible_states())


def test_reachable_states_from_etat_du_milieu():
    """Automate du PDF : q0 -a-> q1 -b-> q2 -a-> q2."""
    automate = _automate_du_pdf()
    assert automate.reachable_states_from('q0') == {'q0', 'q1', 'q2'}
    assert automate.reachable_states_from('q1') == {'q1', 'q2'}
    assert automate.reachable_states_from('q2') == {'q2'}


def test_reachable_states_from_puits():
    """Le puits ne mène qu'à lui-même."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.reachable_states_from('q3') == {'q3'}


def test_reachable_states_from_cycle():
    """Depuis q1, on fait le tour du cycle mais pas q3."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q0'},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.reachable_states_from('q1') == {'q0', 'q1', 'q2'}


def test_reachable_states_from_etat_inconnu():
    with pytest.raises(ValueError):
        _automate_du_pdf().reachable_states_from('inconnu')


def test_reachable_states_from_nfa_avec_epsilon():
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q2'}},
            'q2': {},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.reachable_states_from('q0') == {'q0', 'q1', 'q2'}
    assert automate.reachable_states_from('q1') == {'q1', 'q2'}


def test_reachable_states_from_retourne_un_frozenset():
    resultat = _automate_du_pdf().reachable_states_from('q0')
    assert isinstance(resultat, frozenset)


def test_reachable_states_from_et_coaccessibilite():
    """Un état est coaccessible si et seulement si un état final est
    atteignable depuis lui : vérification croisée de deux méthodes."""
    automate = _automate_avec_puits_et_inaccessible()
    for etat in automate.states:
        atteint_un_final = bool(
            automate.reachable_states_from(etat) & automate.final_states
        )
        assert (etat in automate.coaccessible_states()) == atteint_un_final


def test_predecessors_plusieurs():
    """q1 et q4 ont chacun une transition vers q2."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.predecessors('q2') == {'q1', 'q4'}


def test_predecessors_un_seul():
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.predecessors('q1') == {'q0'}


def test_predecessors_boucle_sur_lui_meme():
    """q3 boucle sur lui-même : il est son propre prédécesseur."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.predecessors('q3') == {'q0', 'q3'}


def test_predecessors_aucun():
    """Personne n'a de transition vers q0 ni vers q4."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.predecessors('q0') == set()
    assert automate.predecessors('q4') == set()


def test_predecessors_etat_inconnu():
    with pytest.raises(ValueError):
        _automate_du_pdf().predecessors('inconnu')


def test_predecessors_nfa_avec_epsilon():
    """Une transition epsilon compte comme prédécesseur."""
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.predecessors('q1') == {'q0'}
    assert automate.predecessors('q2') == {'q1'}


def test_predecessors_coherent_avec_les_successeurs():
    """p est prédécesseur de q si et seulement si q est successeur de p."""
    automate = _automate_avec_puits_et_inaccessible()
    for p in automate.states:
        for q in automate.states:
            assert ((p in automate.predecessors(q))
                    == (q in automate._successors(p)))


def test_predecessors_retourne_un_frozenset():
    assert isinstance(_automate_du_pdf().predecessors('q1'), frozenset)


def test_trace_mots_finissant_par_ab():
    automate = _automate_mots_finissant_par_ab()
    assert automate.trace('abba') == ('q0', 'q1', 'q2', 'q0', 'q1')
    assert automate.trace('ab') == ('q0', 'q1', 'q2')
    assert automate.trace('aab') == ('q0', 'q1', 'q1', 'q2')


def test_trace_mot_vide():
    """Le mot vide ne fait aucune transition : la trace est l'état initial."""
    assert _automate_mots_finissant_par_ab().trace('') == ('q0',)


def test_trace_longueur_quand_le_mot_est_lu_en_entier():
    automate = _automate_mots_finissant_par_ab()
    for mot in _mots_de_test():
        assert len(automate.trace(mot)) == len(mot) + 1


def test_trace_retourne_un_tuple():
    assert isinstance(_automate_mots_finissant_par_ab().trace('ab'), tuple)


def test_trace_mot_qui_bloque():
    """L'automate du PDF est incomplet : la trace s'arrête au blocage."""
    automate = _automate_du_pdf()
    assert automate.trace('b') == ('q0',)
    assert automate.trace('aa') == ('q0', 'q1')
    assert automate.trace('abab') == ('q0', 'q1', 'q2', 'q2')


def test_trace_lettre_hors_alphabet():
    """L'erreur est levée même si le mot bloque avant la mauvaise lettre."""
    with pytest.raises(ValueError):
        _automate_mots_finissant_par_ab().trace('c')
    with pytest.raises(ValueError):
        _automate_du_pdf().trace('bc')
    with pytest.raises(ValueError):
        _automate_du_pdf().accepte('c')


def test_accepte_mots_acceptes_et_rejetes():
    automate = _automate_mots_finissant_par_ab()
    assert automate.accepte('ab') is True
    assert automate.accepte('aab') is True
    assert automate.accepte('abab') is True
    assert automate.accepte('abba') is False
    assert automate.accepte('b') is False


def test_accepte_mot_vide():
    """Langage a* : le mot vide est accepté, 'b' ne l'est pas."""
    automate = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q0', 'b': 'q1'},
            'q1': {'a': 'q1', 'b': 'q1'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.accepte('') is True
    assert automate.accepte('aaa') is True
    assert automate.accepte('b') is False
    assert automate.accepte('ab') is False


def test_accepte_mot_qui_bloque():
    """Un mot qui bloque est rejeté, même si on était sur un état final."""
    automate = _automate_du_pdf()
    assert automate.accepte('b') is False
    assert automate.accepte('aa') is False
    assert automate.accepte('abab') is False
    assert automate.accepte('ab') is True
    assert automate.accepte('abaa') is True


def test_accepte_coherent_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre sur un automate complet."""
    automate = _automate_mots_finissant_par_ab()
    for mot in _mots_de_test():
        assert automate.accepte(mot) == automate.accepts_input(mot)


def test_accepte_automate_incomplet_comme_sa_version_complete():
    automate = _automate_du_pdf()
    complet = automate.complete()
    for mot in ['', 'a', 'b', 'ab', 'aba', 'abaa', 'aa', 'abab', 'ba']:
        assert automate.accepte(mot) == complet.accepts_input(mot)


def test_accepte_et_quotient_gauche():
    """Le quotient accepte w si et seulement si l'original accepte uw."""
    automate = _automate_mots_finissant_par_ab()
    for u in ['', 'a', 'ab', 'b']:
        quotient = automate.quotient_gauche(u)
        for w in _mots_de_test():
            assert quotient.accepte(w) == automate.accepte(u + w)


def test_run_mot_rejete():
    automate = _automate_mots_finissant_par_ab()
    assert automate.run('abba') == 'q0 → q1 → q2 → q0 → q1 → rejeté'


def test_run_mot_accepte():
    automate = _automate_mots_finissant_par_ab()
    assert automate.run('ab') == 'q0 → q1 → q2 → accepté'


def test_run_mot_bloque():
    automate = _automate_du_pdf()
    assert automate.run('b') == 'q0 → bloqué'
    assert automate.run('aa') == 'q0 → q1 → bloqué'


def test_trace_accepte_et_run_ne_modifient_pas_l_automate():
    automate = _automate_du_pdf()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.trace('aba')
    automate.accepte('aba')
    automate.run('aba')
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _automate_chaine():
    """q0 -a-> q1 -a-> q2, sans aucun cycle."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q1'}, 'q1': {'a': 'q2'}, 'q2': {}},
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )


def _automate_cycle_inaccessible():
    """Le cycle q2 <-> q3 n'est pas atteignable depuis q0."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )


def test_has_cycle_automate_sans_cycle():
    assert _automate_chaine().has_cycle() is False


def test_has_cycle_boucle_sur_un_etat():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.has_cycle() is True


def test_has_cycle_cycle_de_trois_etats():
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.has_cycle() is True


def test_has_cycle_losange_n_est_pas_un_cycle():
    """q3 est atteint par deux chemins, ce n'est pas un cycle."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q3'},
            'q2': {'a': 'q3'},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q3'},
        allow_partial=True
    )
    assert automate.has_cycle() is False


def test_has_cycle_cycle_inaccessible():
    """has_cycle regarde tout l'automate, accessible ou non."""
    assert _automate_cycle_inaccessible().has_cycle() is True


def test_has_cycle_un_seul_etat_sans_transition():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {}},
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )
    assert automate.has_cycle() is False


def test_has_cycle_un_automate_complet_a_toujours_un_cycle():
    """Chaque état a un successeur : on finit par retomber sur un état."""
    assert _automate_mots_finissant_par_ab().has_cycle() is True
    assert _automate_du_pdf().has_cycle() is True


def test_has_cycle_from_cycle_inaccessible():
    automate = _automate_cycle_inaccessible()
    assert automate.has_cycle_from('q0') is False
    assert automate.has_cycle_from('q1') is False
    assert automate.has_cycle_from('q2') is True
    assert automate.has_cycle_from('q3') is True


def test_has_cycle_from_cycle_en_aval():
    """Le cycle q1 <-> q2 est atteint depuis q0 et depuis ses états."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.has_cycle_from('q0') is True
    assert automate.has_cycle_from('q1') is True
    assert automate.has_cycle_from('q2') is True


def test_has_cycle_from_branches():
    """q2 est une impasse : aucun cycle depuis lui, même si l'automate
    en contient un ailleurs."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q1'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )
    assert automate.has_cycle() is True
    assert automate.has_cycle_from('q0') is True
    assert automate.has_cycle_from('q1') is True
    assert automate.has_cycle_from('q2') is False


def test_has_cycle_from_etat_inconnu():
    with pytest.raises(ValueError):
        _automate_chaine().has_cycle_from('inconnu')


def test_has_cycle_nfa_cycle_d_epsilon():
    automate = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'': {'q1'}}, 'q1': {'': {'q0'}}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.has_cycle() is True
    assert automate.has_cycle_from('q0') is True


def test_has_cycle_nfa_epsilon_sans_cycle():
    automate = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1'}},
            'q1': {'a': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )
    assert automate.has_cycle() is False
    assert automate.has_cycle_from('q0') is False


def test_has_cycle_coherent_avec_l_accessibilite():
    """Vérification croisée avec un autre algorithme : il y a un cycle si
    et seulement si un état est atteignable depuis l'un de ses successeurs."""
    automates = [
        _automate_chaine(),
        _automate_cycle_inaccessible(),
        _automate_du_pdf(),
        _automate_mots_finissant_par_ab(),
        _automate_avec_puits_et_inaccessible(),
    ]
    for automate in automates:
        attendu = any(
            etat in automate.reachable_states_from(suivant)
            for etat in automate.states
            for suivant in automate._successors(etat)
        )
        assert automate.has_cycle() == attendu


def test_has_cycle_ne_modifie_pas_l_automate():
    automate = _automate_cycle_inaccessible()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.has_cycle()
    automate.has_cycle_from('q2')
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_is_finite_chaine():
    automate = _automate_chaine()
    assert automate.is_finite() is True
    assert automate.is_infinite() is False


def test_is_infinite_boucle_sur_un_etat_final():
    """Langage a* : infini."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.is_infinite() is True
    assert automate.is_finite() is False


def test_is_finite_cycle_inaccessible():
    """Le cycle q2 <-> q3 n'est pas atteignable depuis q0."""
    assert _automate_cycle_inaccessible().is_finite() is True


def test_is_finite_cycle_dans_un_puits():
    """Le langage est {a} : le puits boucle, mais on n'en revient pas."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'puits'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'puits'},
            'puits': {'a': 'puits'}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.has_cycle() is True
    assert automate.is_finite() is True


def test_is_finite_cycle_coaccessible_mais_inaccessible():
    """Le cycle q2 <-> q3 mène à l'état final, mais rien ne l'atteint."""
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q2', 'b': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )
    assert automate.is_finite() is True


def test_is_finite_langage_vide():
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states=set()
    )
    assert automate.is_empty() is True
    assert automate.is_finite() is True


def test_is_finite_mot_vide_seulement():
    """Le langage est {mot vide}."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {}},
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )
    assert automate.accepte('') is True
    assert automate.is_finite() is True


def test_is_infinite_mots_finissant_par_ab():
    assert _automate_mots_finissant_par_ab().is_infinite() is True


def test_is_infinite_automate_du_pdf():
    """Langage a b a* : la boucle sur q2 est accessible et coaccessible."""
    assert _automate_du_pdf().is_infinite() is True


def test_is_finite_et_is_infinite_sont_opposes():
    automates = [
        _automate_chaine(),
        _automate_cycle_inaccessible(),
        _automate_du_pdf(),
        _automate_mots_finissant_par_ab(),
        _automate_avec_puits_et_inaccessible(),
    ]
    for automate in automates:
        assert automate.is_finite() != automate.is_infinite()


def test_is_finite_coherent_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre, sur des automates complets."""
    automates = [
        _automate_chaine(),
        _automate_cycle_inaccessible(),
        _automate_du_pdf(),
        _automate_mots_finissant_par_ab(),
        _automate_avec_puits_et_inaccessible(),
    ]
    for automate in automates:
        complet = automate.complete()
        assert complet.is_finite() == complet.isfinite()


def test_is_finite_ne_change_pas_avec_trim():
    """Émonder ne change pas le langage, donc pas sa finitude."""
    automates = [
        _automate_chaine(),
        _automate_cycle_inaccessible(),
        _automate_du_pdf(),
        _automate_mots_finissant_par_ab(),
        _automate_avec_puits_et_inaccessible(),
    ]
    for automate in automates:
        assert automate.trim().is_infinite() == automate.is_infinite()


def test_is_finite_ne_modifie_pas_l_automate():
    automate = _automate_du_pdf()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.is_finite()
    automate.is_infinite()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _nfa_epsilon():
    """Cycle d'epsilon q0 -> q1 -> q3 -> q0, avec q2 atteint par epsilon
    et q4 atteint seulement par la lettre 'a'."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a'},
        transitions={
            'q0': {'': {'q1', 'q2'}},
            'q1': {'': {'q3'}, 'a': {'q4'}},
            'q2': {},
            'q3': {'': {'q0'}},
            'q4': {}
        },
        initial_state='q0',
        final_states={'q4'}
    )


def test_epsilon_closure_cycle_d_epsilon():
    automate = _nfa_epsilon()
    assert automate.epsilon_closure('q0') == {'q0', 'q1', 'q2', 'q3'}
    assert automate.epsilon_closure('q1') == {'q0', 'q1', 'q2', 'q3'}
    assert automate.epsilon_closure('q3') == {'q0', 'q1', 'q2', 'q3'}


def test_epsilon_closure_ne_suit_pas_les_lettres():
    """q4 n'est atteint que par la lettre 'a' : il n'y est pas."""
    assert 'q4' not in _nfa_epsilon().epsilon_closure('q1')


def test_epsilon_closure_etat_sans_epsilon():
    automate = _nfa_epsilon()
    assert automate.epsilon_closure('q2') == {'q2'}
    assert automate.epsilon_closure('q4') == {'q4'}


def test_epsilon_closure_set():
    automate = _nfa_epsilon()
    assert automate.epsilon_closure_set({'q2', 'q4'}) == {'q2', 'q4'}
    assert automate.epsilon_closure_set({'q1', 'q4'}) == {
        'q0', 'q1', 'q2', 'q3', 'q4'
    }


def test_epsilon_closure_set_vide():
    assert _nfa_epsilon().epsilon_closure_set(set()) == frozenset()


def test_epsilon_closure_contient_toujours_l_etat():
    automate = _nfa_epsilon()
    for etat in automate.states:
        assert etat in automate.epsilon_closure(etat)


def test_epsilon_closure_est_idempotente():
    """Prendre la fermeture d'une fermeture ne change rien."""
    automate = _nfa_epsilon()
    for etat in automate.states:
        fermeture = automate.epsilon_closure(etat)
        assert automate.epsilon_closure_set(fermeture) == fermeture


def test_epsilon_closure_sans_aucun_epsilon():
    automate = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': {'q1'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.epsilon_closure('q0') == {'q0'}
    assert automate.epsilon_closure('q1') == {'q1'}


def test_epsilon_closure_etat_inconnu():
    automate = _nfa_epsilon()
    with pytest.raises(ValueError):
        automate.epsilon_closure('inconnu')
    with pytest.raises(ValueError):
        automate.epsilon_closure_set({'q0', 'inconnu'})


def test_epsilon_closure_retourne_un_frozenset():
    automate = _nfa_epsilon()
    assert isinstance(automate.epsilon_closure('q0'), frozenset)
    assert isinstance(automate.epsilon_closure_set({'q0'}), frozenset)


def test_epsilon_closure_incluse_dans_les_etats_atteignables():
    """Vérification croisée avec un autre algorithme : suivre seulement
    des epsilon atteint moins d'états que suivre toutes les transitions."""
    automate = _nfa_epsilon()
    for etat in automate.states:
        assert (automate.epsilon_closure(etat)
                <= automate.reachable_states_from(etat))


def test_epsilon_closure_ne_modifie_pas_l_automate():
    automate = _nfa_epsilon()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.epsilon_closure('q0')
    automate.epsilon_closure_set({'q1', 'q4'})
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_is_deterministic_automate_deterministe():
    assert _automate_mots_finissant_par_ab().is_deterministic() is True
    assert _automate_du_pdf().is_deterministic() is True


def test_is_deterministic_nfa_deterministe():
    """Un seul état d'arrivée par lettre, aucun epsilon."""
    automate = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': {'q1'}, 'b': {'q0'}},
            'q1': {'a': {'q1'}, 'b': {'q0'}}
        },
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_deterministic() is True


def test_is_deterministic_nfa_incomplet():
    """Un état sans transition par 'b' reste déterministe."""
    automate = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': {'q1'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_deterministic() is True


def test_is_deterministic_deux_etats_d_arrivee():
    """q0 va vers q0 et q1 par la même lettre 'a'."""
    automate = ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'a': {'q0', 'q1'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )
    assert automate.is_deterministic() is False


def test_is_deterministic_avec_epsilon():
    assert _nfa_epsilon().is_deterministic() is False


def test_is_deterministic_nfa_obtenu_depuis_un_dfa():
    """Vérifie aussi ce que fait from_dfa de la bibliothèque."""
    dfa = _automate_mots_finissant_par_ab()
    assert ExtendedNFA.from_dfa(dfa).is_deterministic() is True


def _nfa_finissant_par_ab():
    """Langage des mots finissant par 'ab'."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': {'q0', 'q1'}, 'b': {'q0'}},
            'q1': {'b': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )


def _nfa_epsilon_apres_une_lettre():
    """q0 -a-> q1 -epsilon-> q2 (final)."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': {'q1'}},
            'q1': {'': {'q2'}},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'}
    )


def _nfa_epsilon_au_depart():
    """q0 -epsilon-> q1 (final) : le mot vide est accepté."""
    return ExtendedNFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={'q0': {'': {'q1'}}, 'q1': {}},
        initial_state='q0',
        final_states={'q1'}
    )


def test_nfa_trace_mots_finissant_par_ab():
    automate = _nfa_finissant_par_ab()
    assert automate.trace('ab') == (
        frozenset({'q0'}), frozenset({'q0', 'q1'}), frozenset({'q0', 'q2'})
    )
    assert automate.trace('aab') == (
        frozenset({'q0'}), frozenset({'q0', 'q1'}),
        frozenset({'q0', 'q1'}), frozenset({'q0', 'q2'})
    )


def test_nfa_trace_mot_vide():
    assert _nfa_finissant_par_ab().trace('') == (frozenset({'q0'}),)


def test_nfa_trace_epsilon_au_depart():
    """Le premier ensemble contient déjà les états atteints par epsilon."""
    assert _nfa_epsilon_au_depart().trace('') == (frozenset({'q0', 'q1'}),)
    assert _nfa_epsilon().trace('')[0] == {'q0', 'q1', 'q2', 'q3'}


def test_nfa_trace_epsilon_apres_une_lettre():
    automate = _nfa_epsilon_apres_une_lettre()
    assert automate.trace('a') == (
        frozenset({'q0'}), frozenset({'q1', 'q2'})
    )


def test_nfa_trace_mot_qui_bloque():
    """Depuis q4, aucune transition : la trace s'arrête."""
    automate = _nfa_epsilon()
    assert automate.trace('a') == (
        frozenset({'q0', 'q1', 'q2', 'q3'}), frozenset({'q4'})
    )
    assert len(automate.trace('aa')) == 2
    assert automate.trace('aa') == automate.trace('a')


def test_nfa_trace_retourne_un_tuple_de_frozensets():
    trace = _nfa_finissant_par_ab().trace('aab')
    assert isinstance(trace, tuple)
    assert all(isinstance(ensemble, frozenset) for ensemble in trace)


def test_nfa_trace_lettre_hors_alphabet():
    """L'erreur est levée même si le mot bloque avant la mauvaise lettre."""
    with pytest.raises(ValueError):
        _nfa_finissant_par_ab().trace('c')
    with pytest.raises(ValueError):
        _nfa_epsilon().trace('aac')
    with pytest.raises(ValueError):
        _nfa_epsilon().accepte('c')


def test_nfa_accepte_mots_acceptes_et_rejetes():
    automate = _nfa_finissant_par_ab()
    assert automate.accepte('ab') is True
    assert automate.accepte('aab') is True
    assert automate.accepte('abab') is True
    assert automate.accepte('abba') is False
    assert automate.accepte('b') is False
    assert automate.accepte('') is False


def test_nfa_accepte_mot_vide_grace_a_un_epsilon():
    assert _nfa_epsilon_au_depart().accepte('') is True
    assert _nfa_finissant_par_ab().accepte('') is False


def test_nfa_accepte_mot_qui_bloque():
    """Un mot qui bloque est rejeté."""
    assert _nfa_epsilon_au_depart().accepte('a') is False
    assert _nfa_epsilon_apres_une_lettre().accepte('a') is True
    assert _nfa_epsilon_apres_une_lettre().accepte('aa') is False
    assert _nfa_epsilon().accepte('a') is True
    assert _nfa_epsilon().accepte('aa') is False
    assert _nfa_epsilon().accepte('') is False


def test_nfa_accepte_coherent_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre, y compris avec des epsilon."""
    for automate, mots in [
        (_nfa_finissant_par_ab(), _mots_de_test()),
        (_nfa_epsilon_apres_une_lettre(), ['', 'a', 'aa', 'aaa']),
        (_nfa_epsilon_au_depart(), ['', 'a', 'aa']),
        (_nfa_epsilon(), ['', 'a', 'aa', 'aaa']),
    ]:
        for mot in mots:
            assert automate.accepte(mot) == automate.accepts_input(mot)


def test_nfa_accepte_depuis_un_dfa_comme_le_dfa():
    for dfa in [_automate_mots_finissant_par_ab(), _automate_du_pdf()]:
        nfa = ExtendedNFA.from_dfa(dfa)
        for mot in _mots_de_test() + ['abaa', 'abab']:
            assert nfa.accepte(mot) == dfa.accepte(mot)


def test_nfa_trace_depuis_un_dfa_donne_des_singletons():
    """Un automate déterministe n'a qu'un état actif à la fois."""
    for dfa in [_automate_mots_finissant_par_ab(), _automate_du_pdf()]:
        nfa = ExtendedNFA.from_dfa(dfa)
        for mot in ['', 'a', 'b', 'ab', 'aab', 'abab', 'abba', 'abaa']:
            attendu = tuple(frozenset({etat}) for etat in dfa.trace(mot))
            assert nfa.trace(mot) == attendu


def test_nfa_run_mot_accepte_et_rejete():
    automate = _nfa_finissant_par_ab()
    assert automate.run('aab') == (
        '{q0} → {q0, q1} → {q0, q1} → {q0, q2} → accepté'
    )
    assert automate.run('abba') == (
        '{q0} → {q0, q1} → {q0, q2} → {q0} → {q0, q1} → rejeté'
    )


def test_nfa_run_mot_bloque():
    assert _nfa_epsilon().run('aa') == '{q0, q1, q2, q3} → {q4} → bloqué'


def test_nfa_trace_accepte_et_run_ne_modifient_pas_l_automate():
    automate = _nfa_epsilon()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.trace('aa')
    automate.accepte('aa')
    automate.run('aa')
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _pair_a():
    """Mots avec un nombre pair de 'a'."""
    return ExtendedDFA(
        states={'p0', 'p1'},
        input_symbols={'a', 'b'},
        transitions={
            'p0': {'a': 'p1', 'b': 'p0'},
            'p1': {'a': 'p0', 'b': 'p1'}
        },
        initial_state='p0',
        final_states={'p0'}
    )


def _fini_par_b():
    """Mots qui finissent par 'b'."""
    return ExtendedDFA(
        states={'r0', 'r1'},
        input_symbols={'a', 'b'},
        transitions={
            'r0': {'a': 'r0', 'b': 'r1'},
            'r1': {'a': 'r0', 'b': 'r1'}
        },
        initial_state='r0',
        final_states={'r1'}
    )


def _intersection(x, y):
    return x and y


def _union(x, y):
    return x or y


def _difference(x, y):
    return x and not y


def test_product_etat_initial_et_taille():
    produit = _pair_a().product(_fini_par_b(), _intersection)
    assert produit.initial_state == ('p0', 'r0')
    assert produit.states == {
        ('p0', 'r0'), ('p1', 'r0'), ('p0', 'r1'), ('p1', 'r1')
    }


def test_product_transitions():
    produit = _pair_a().product(_fini_par_b(), _intersection)
    assert produit.transitions[('p0', 'r0')] == {
        'a': ('p1', 'r0'), 'b': ('p0', 'r1')
    }
    assert produit.transitions[('p1', 'r1')] == {
        'a': ('p0', 'r0'), 'b': ('p1', 'r1')
    }


def test_product_etats_finaux_intersection():
    produit = _pair_a().product(_fini_par_b(), _intersection)
    assert produit.final_states == {('p0', 'r1')}


def test_product_etats_finaux_union():
    produit = _pair_a().product(_fini_par_b(), _union)
    assert produit.final_states == {('p0', 'r0'), ('p0', 'r1'), ('p1', 'r1')}


def test_product_etats_finaux_difference():
    produit = _pair_a().product(_fini_par_b(), _difference)
    assert produit.final_states == {('p0', 'r0')}


def test_product_definition_sur_les_mots():
    """Le produit accepte w si et seulement si la condition est vraie
    sur les verdicts des deux automates."""
    a, b = _pair_a(), _fini_par_b()
    for condition in [_intersection, _union, _difference]:
        produit = a.product(b, condition)
        for mot in _mots_de_test() + ['abab', 'aabb', 'bbbb']:
            assert produit.accepte(mot) == condition(
                a.accepte(mot), b.accepte(mot)
            )


def test_product_ne_garde_que_les_couples_atteignables():
    """Construction paresseuse : t1 est inatteignable, donc un seul couple
    existe, alors que 1 * 2 = 2 couples seraient possibles."""
    a = ExtendedDFA(
        states={'s0'},
        input_symbols={'a', 'b'},
        transitions={'s0': {'a': 's0', 'b': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    b = ExtendedDFA(
        states={'t0', 't1'},
        input_symbols={'a', 'b'},
        transitions={
            't0': {'a': 't0', 'b': 't0'},
            't1': {'a': 't1', 'b': 't1'}
        },
        initial_state='t0',
        final_states={'t1'}
    )
    produit = a.product(b, _intersection)
    assert produit.states == {('s0', 't0')}


def test_product_automates_incomplets():
    """Les deux automates sont complétés avant le produit."""
    a, b = _automate_du_pdf(), _pair_a()
    produit = a.product(b, _intersection)
    for mot in _mots_de_test() + ['abaa', 'abab', 'abaaa']:
        assert produit.accepte(mot) == (a.accepte(mot) and b.accepte(mot))


def test_product_alphabets_differents():
    autre_alphabet = ExtendedDFA(
        states={'s0'},
        input_symbols={'c'},
        transitions={'s0': {'c': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    with pytest.raises(ValueError):
        _pair_a().product(autre_alphabet, _intersection)


def test_product_autre_n_est_pas_un_automate():
    with pytest.raises(TypeError):
        _pair_a().product('pas un automate', _intersection)


def test_product_avec_son_complement_intersection_vide():
    """L'intersection d'un langage et de son complément est vide."""
    a = _fini_par_b()
    assert a.product(a.complement(), _intersection).is_empty() is True


def test_product_avec_son_complement_union_universelle():
    """L'union d'un langage et de son complément est l'ensemble de tous
    les mots : le complément de cette union est vide."""
    a = _fini_par_b()
    union = a.product(a.complement(), _union)
    assert union.complement().is_empty() is True


def test_product_retourne_un_extended_dfa_complet():
    produit = _pair_a().product(_fini_par_b(), _intersection)
    assert isinstance(produit, ExtendedDFA)
    assert produit.is_complete() is True


def test_product_ne_modifie_pas_les_automates():
    a, b = _automate_du_pdf(), _pair_a()
    avant = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.product(b, _union)
    apres = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant == apres
    assert avant_b == apres_b


def _paires_d_automates():
    return [
        (_pair_a(), _fini_par_b()),
        (_automate_du_pdf(), _pair_a()),
        (_automate_mots_finissant_par_ab(), _fini_par_b()),
    ]


def _mots_pour_les_operations():
    return _mots_de_test() + ['abab', 'aabb', 'bbbb', 'abaa', 'abaaa']


def _langage_vide():
    return ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0',
        final_states=set()
    )


def _langage_universel():
    return ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0',
        final_states={'q0'}
    )


def _dfa_de_la_bibliotheque_fini_par_b():
    """Un DFA ordinaire de la bibliothèque, langage : finit par 'b'."""
    return DFA(
        states={'r0', 'r1'},
        input_symbols={'a', 'b'},
        transitions={
            'r0': {'a': 'r0', 'b': 'r1'},
            'r1': {'a': 'r0', 'b': 'r1'}
        },
        initial_state='r0',
        final_states={'r1'}
    )


def test_union_definition_sur_les_mots():
    for a, b in _paires_d_automates():
        resultat = a.union(b)
        for mot in _mots_pour_les_operations():
            attendu = a.accepte(mot) or b.accepte(mot)
            assert resultat.accepte(mot) == attendu


def test_intersection_definition_sur_les_mots():
    for a, b in _paires_d_automates():
        resultat = a.intersection(b)
        for mot in _mots_pour_les_operations():
            attendu = a.accepte(mot) and b.accepte(mot)
            assert resultat.accepte(mot) == attendu


def test_difference_definition_sur_les_mots():
    for a, b in _paires_d_automates():
        resultat = a.difference(b)
        for mot in _mots_pour_les_operations():
            attendu = a.accepte(mot) and not b.accepte(mot)
            assert resultat.accepte(mot) == attendu


def test_union_et_intersection_avec_lui_meme():
    """A ∪ A = A et A ∩ A = A, vérifié sur les mots."""
    for a, _ in _paires_d_automates():
        union = a.union(a)
        intersection = a.intersection(a)
        for mot in _mots_pour_les_operations():
            assert union.accepte(mot) == a.accepte(mot)
            assert intersection.accepte(mot) == a.accepte(mot)


def test_difference_avec_lui_meme_est_vide():
    for a, _ in _paires_d_automates():
        assert a.difference(a).is_empty() is True


def test_union_avec_le_langage_vide_ne_change_rien():
    for a, _ in _paires_d_automates():
        resultat = a.union(_langage_vide())
        for mot in _mots_pour_les_operations():
            assert resultat.accepte(mot) == a.accepte(mot)


def test_intersection_avec_le_langage_vide_est_vide():
    for a, _ in _paires_d_automates():
        assert a.intersection(_langage_vide()).is_empty() is True


def test_union_avec_le_langage_universel_est_universelle():
    """Le complément de l'union est vide : l'union accepte tous les mots."""
    for a, _ in _paires_d_automates():
        union = a.union(_langage_universel())
        assert union.complement().is_empty() is True


def test_operateurs_utilisent_nos_methodes():
    """`|`, `&` et `-` de la bibliothèque appellent union, intersection
    et difference : ils doivent donner nos automates."""
    a, b = _pair_a(), _fini_par_b()
    union, inter, diff = a | b, a & b, a - b
    assert isinstance(union, ExtendedDFA)
    assert isinstance(inter, ExtendedDFA)
    assert isinstance(diff, ExtendedDFA)
    for mot in _mots_pour_les_operations():
        x, y = a.accepte(mot), b.accepte(mot)
        assert union.accepte(mot) == (x or y)
        assert inter.accepte(mot) == (x and y)
        assert diff.accepte(mot) == (x and not y)


def test_operateur_complement():
    """`~a` appelle `complement()` sans paramètre."""
    for a, _ in _paires_d_automates():
        resultat = ~a
        for mot in _mots_pour_les_operations():
            assert resultat.accepte(mot) == (not a.accepte(mot))


def test_product_accepte_un_dfa_de_la_bibliotheque():
    """Un DFA de la bibliothèque est converti avant le produit."""
    a = _pair_a()
    b = _dfa_de_la_bibliotheque_fini_par_b()
    resultat = a.product(b, _intersection)
    assert isinstance(resultat, ExtendedDFA)
    for mot in _mots_pour_les_operations():
        attendu = a.accepte(mot) and mot.endswith('b')
        assert resultat.accepte(mot) == attendu


def test_operations_avec_un_dfa_de_la_bibliotheque():
    a = _pair_a()
    b = _dfa_de_la_bibliotheque_fini_par_b()
    union, inter, diff = a.union(b), a.intersection(b), a.difference(b)
    for mot in _mots_pour_les_operations():
        x = a.accepte(mot)
        y = mot.endswith('b')
        assert union.accepte(mot) == (x or y)
        assert inter.accepte(mot) == (x and y)
        assert diff.accepte(mot) == (x and not y)


def test_operations_alphabets_differents():
    autre_alphabet = ExtendedDFA(
        states={'s0'},
        input_symbols={'c'},
        transitions={'s0': {'c': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    a = _pair_a()
    with pytest.raises(ValueError):
        a.union(autre_alphabet)
    with pytest.raises(ValueError):
        a.intersection(autre_alphabet)
    with pytest.raises(ValueError):
        a.difference(autre_alphabet)


def test_operations_ne_modifient_pas_les_automates():
    a, b = _automate_du_pdf(), _pair_a()
    avant_a = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.union(b)
    a.intersection(b)
    a.difference(b)
    apres_a = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant_a == apres_a
    assert avant_b == apres_b


def _commence_par_b():
    """Mots qui commencent par 'b'."""
    return ExtendedDFA(
        states={'s0', 's1', 's2'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's2', 'b': 's1'},
            's1': {'a': 's1', 'b': 's1'},
            's2': {'a': 's2', 'b': 's2'}
        },
        initial_state='s0',
        final_states={'s1'}
    )


def _fini_par_b_redondant():
    """Même langage que _fini_par_b, avec un état de plus."""
    return ExtendedDFA(
        states={'t0', 't1', 't2'},
        input_symbols={'a', 'b'},
        transitions={
            't0': {'a': 't0', 'b': 't1'},
            't1': {'a': 't0', 'b': 't2'},
            't2': {'a': 't0', 'b': 't2'}
        },
        initial_state='t0',
        final_states={'t1', 't2'}
    )


def _tous_les_automates_de_test():
    return [
        _pair_a(), _fini_par_b(), _automate_du_pdf(),
        _automate_mots_finissant_par_ab(), _commence_par_b(),
        _langage_vide(), _langage_universel(),
    ]


def _en_dfa_bibliotheque(automate):
    """Copie complète en DFA ordinaire : la bibliothèque joue l'arbitre
    sans passer par nos méthodes."""
    complet = automate.complete()
    return DFA(
        states=complet.states,
        input_symbols=complet.input_symbols,
        transitions=complet.transitions,
        initial_state=complet.initial_state,
        final_states=complet.final_states
    )


def test_language_subset_valeurs_connues():
    """Finir par 'ab' implique finir par 'b', mais pas l'inverse."""
    ab = _automate_mots_finissant_par_ab()
    assert ab.language_subset(_fini_par_b()) is True
    assert _fini_par_b().language_subset(ab) is False
    assert _pair_a().language_subset(_fini_par_b()) is False


def test_language_subset_reflexive():
    for automate in _tous_les_automates_de_test():
        assert automate.language_subset(automate) is True


def test_language_subset_vide_et_universel():
    for automate in _tous_les_automates_de_test():
        assert _langage_vide().language_subset(automate) is True
        assert automate.language_subset(_langage_universel()) is True
    assert _langage_universel().language_subset(_pair_a()) is False
    assert _pair_a().language_subset(_langage_vide()) is False


def test_language_subset_coherent_avec_les_mots():
    """Si L1 ⊆ L2, tout mot accepté par L1 est accepté par L2."""
    paires = [
        (_automate_mots_finissant_par_ab(), _fini_par_b()),
        (_langage_vide(), _pair_a()),
        (_pair_a(), _langage_universel()),
        (_automate_du_pdf(), _langage_universel()),
    ]
    for a, b in paires:
        assert a.language_subset(b) is True
        for mot in _mots_pour_les_operations():
            assert (not a.accepte(mot)) or b.accepte(mot)


def test_language_subset_automate_incomplet():
    """L'automate du PDF (a b a*) a un mot 'ab' qui n'a qu'un seul 'a'."""
    assert _automate_du_pdf().language_subset(_pair_a()) is False
    assert _automate_du_pdf().language_subset(_langage_universel()) is True


def test_language_subset_alphabets_differents():
    autre_alphabet = ExtendedDFA(
        states={'s0'},
        input_symbols={'c'},
        transitions={'s0': {'c': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    with pytest.raises(ValueError):
        _pair_a().language_subset(autre_alphabet)
    with pytest.raises(ValueError):
        _pair_a().language_equals(autre_alphabet)
    with pytest.raises(ValueError):
        _pair_a().language_disjoint(autre_alphabet)


def test_language_equals_reflexive_et_symetrique():
    for a, b in _paires_d_automates():
        assert a.language_equals(a) is True
        assert a.language_equals(b) == b.language_equals(a)


def test_language_equals_automates_differents_meme_langage():
    """Deux automates de tailles différentes, un seul langage."""
    a, b = _fini_par_b(), _fini_par_b_redondant()
    assert a.states != b.states
    assert a.language_equals(b) is True


def test_language_equals_langages_differents():
    assert _pair_a().language_equals(_fini_par_b()) is False
    assert _langage_vide().language_equals(_langage_universel()) is False
    assert _fini_par_b().language_equals(
        _automate_mots_finissant_par_ab()) is False
    assert _automate_du_pdf().language_equals(
        _automate_mots_finissant_par_ab()) is False


def test_language_equals_complete_et_trim():
    """Compléter ou émonder ne change pas le langage."""
    automate = _automate_du_pdf()
    assert automate.language_equals(automate.complete()) is True
    assert automate.language_equals(automate.trim()) is True


def test_language_equals_double_complement():
    for automate in [_pair_a(), _fini_par_b(), _automate_du_pdf()]:
        assert automate.language_equals(
            automate.complement().complement()) is True


def test_language_equals_est_la_double_inclusion():
    for a, b in _paires_d_automates():
        assert a.language_equals(b) == (
            a.language_subset(b) and b.language_subset(a))


def test_is_equivalent_est_language_equals():
    for a, b in _paires_d_automates():
        assert a.is_equivalent(b) == a.language_equals(b)
    assert _fini_par_b().is_equivalent(_fini_par_b_redondant()) is True


def test_language_disjoint_valeurs_connues():
    """Commencer par 'b' et 'a b a*' n'ont aucun mot en commun."""
    assert _automate_du_pdf().language_disjoint(_commence_par_b()) is True
    # 'b' a zéro 'a' (pair) et finit par 'b'
    assert _pair_a().language_disjoint(_fini_par_b()) is False
    # 'aab' a deux 'a' et finit par 'ab'
    assert _automate_mots_finissant_par_ab().language_disjoint(
        _pair_a()) is False


def test_language_disjoint_avec_le_complement():
    for automate in [_pair_a(), _fini_par_b(), _automate_du_pdf()]:
        assert automate.language_disjoint(automate.complement()) is True


def test_language_disjoint_vide_et_universel():
    for automate in _tous_les_automates_de_test():
        assert _langage_vide().language_disjoint(automate) is True
    assert _langage_universel().language_disjoint(_pair_a()) is False
    assert _langage_universel().language_disjoint(_langage_vide()) is True


def test_is_universal_valeurs_connues():
    assert _langage_universel().is_universal() is True
    assert _langage_vide().is_universal() is False
    assert _fini_par_b().is_universal() is False
    assert _pair_a().is_universal() is False


def test_is_universal_union_avec_le_complement():
    """A ∪ non-A contient tous les mots."""
    for automate in [_pair_a(), _fini_par_b(), _automate_du_pdf()]:
        assert automate.union(automate.complement()).is_universal() is True


def test_is_universal_automate_incomplet():
    """Un mot qui bloque est rejeté : l'automate du PDF n'est pas universel."""
    assert _automate_du_pdf().is_universal() is False


def test_is_universal_coherent_avec_language_equals():
    for automate in _tous_les_automates_de_test():
        assert automate.is_universal() == automate.language_equals(
            _langage_universel())


def test_relations_coherentes_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre : issubset et isdisjoint, sur des
    DFA ordinaires pour ne pas passer par nos méthodes."""
    paires = [
        (_pair_a(), _fini_par_b()),
        (_automate_mots_finissant_par_ab(), _fini_par_b()),
        (_fini_par_b(), _automate_mots_finissant_par_ab()),
        (_automate_du_pdf(), _pair_a()),
        (_langage_vide(), _pair_a()),
        (_automate_du_pdf(), _commence_par_b()),
    ]
    for a, b in paires:
        lib_a, lib_b = _en_dfa_bibliotheque(a), _en_dfa_bibliotheque(b)
        assert a.language_subset(b) == lib_a.issubset(lib_b)
        assert a.language_disjoint(b) == lib_a.isdisjoint(lib_b)


def test_relations_ne_modifient_pas_les_automates():
    a, b = _automate_du_pdf(), _pair_a()
    avant_a = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.language_subset(b)
    a.language_equals(b)
    a.is_equivalent(b)
    a.language_disjoint(b)
    a.is_universal()
    apres_a = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant_a == apres_a
    assert avant_b == apres_b


def _graphe_parcours():
    """Cycle q0 -> q1 -> q3 -> q0, losange vers q3 (par q2), feuille q4,
    et q5 qui mène à q0 mais que rien n'atteint."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4', 'q5'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q2'},
            'q1': {'a': 'q3'},
            'q2': {'a': 'q3', 'b': 'q4'},
            'q3': {'a': 'q0'},
            'q4': {},
            'q5': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q4'},
        allow_partial=True
    )


def _automates_pour_les_parcours():
    return _tous_les_automates_de_test() + [
        _graphe_parcours(), _automate_chaine(), _nfa_epsilon(),
        _automate_cycle_inaccessible(),
    ]


def test_dfs_valeurs_connues():
    automate = _graphe_parcours()
    assert automate.dfs() == ('q0', 'q1', 'q3', 'q2', 'q4')
    assert automate.dfs('q2') == ('q2', 'q3', 'q0', 'q1', 'q4')
    assert automate.dfs('q4') == ('q4',)
    assert automate.dfs('q5') == ('q5', 'q0', 'q1', 'q3', 'q2', 'q4')


def test_dfs_recursive_valeurs_connues():
    automate = _graphe_parcours()
    assert automate.dfs_recursive() == ('q0', 'q1', 'q3', 'q2', 'q4')
    assert automate.dfs_recursive('q2') == ('q2', 'q3', 'q0', 'q1', 'q4')
    assert automate.dfs_recursive('q4') == ('q4',)
    assert automate.dfs_recursive('q5') == (
        'q5', 'q0', 'q1', 'q3', 'q2', 'q4')


def test_dfs_iteratif_et_recursif_identiques():
    for automate in _automates_pour_les_parcours():
        for etat in automate.states:
            assert automate.dfs(etat) == automate.dfs_recursive(etat)


def test_bfs_valeurs_connues():
    automate = _graphe_parcours()
    assert automate.bfs() == ('q0', 'q1', 'q2', 'q3', 'q4')
    assert automate.bfs('q2') == ('q2', 'q3', 'q4', 'q0', 'q1')
    assert automate.bfs('q4') == ('q4',)
    assert automate.bfs('q5') == ('q5', 'q0', 'q1', 'q2', 'q3', 'q4')


def test_bfs_levels_valeurs_connues():
    automate = _graphe_parcours()
    assert automate.bfs_levels() == (
        frozenset({'q0'}), frozenset({'q1', 'q2'}), frozenset({'q3', 'q4'})
    )
    assert automate.bfs_levels('q2') == (
        frozenset({'q2'}), frozenset({'q3', 'q4'}),
        frozenset({'q0'}), frozenset({'q1'})
    )
    assert automate.bfs_levels('q5') == (
        frozenset({'q5'}), frozenset({'q0'}),
        frozenset({'q1', 'q2'}), frozenset({'q3', 'q4'})
    )
    assert automate.bfs_levels('q4') == (frozenset({'q4'}),)


def test_parcours_sur_une_chaine():
    automate = _automate_chaine()
    attendu = ('q0', 'q1', 'q2')
    assert automate.dfs() == attendu
    assert automate.dfs_recursive() == attendu
    assert automate.bfs() == attendu
    assert automate.bfs_levels() == (
        frozenset({'q0'}), frozenset({'q1'}), frozenset({'q2'})
    )


def test_parcours_nfa_avec_epsilon():
    """Une transition epsilon compte comme n'importe quelle transition."""
    automate = _nfa_epsilon()
    assert automate.dfs() == ('q0', 'q1', 'q3', 'q4', 'q2')
    assert automate.dfs_recursive() == ('q0', 'q1', 'q3', 'q4', 'q2')
    assert automate.bfs() == ('q0', 'q1', 'q2', 'q3', 'q4')
    assert automate.bfs_levels() == (
        frozenset({'q0'}), frozenset({'q1', 'q2'}), frozenset({'q3', 'q4'})
    )


def test_parcours_ne_visitent_que_les_etats_atteignables():
    """Vérification croisée avec reachable_states_from."""
    for automate in _automates_pour_les_parcours():
        for etat in automate.states:
            attendu = automate.reachable_states_from(etat)
            assert set(automate.dfs(etat)) == attendu
            assert set(automate.dfs_recursive(etat)) == attendu
            assert set(automate.bfs(etat)) == attendu
            niveaux = automate.bfs_levels(etat)
            assert frozenset().union(*niveaux) == attendu


def test_parcours_sans_doublon_et_depart_en_premier():
    for automate in _automates_pour_les_parcours():
        for etat in automate.states:
            for ordre in (automate.dfs(etat), automate.bfs(etat)):
                assert ordre[0] == etat
                assert len(ordre) == len(set(ordre))


def test_bfs_levels_propriete_des_niveaux():
    """Le niveau k contient les états à distance k : chacun a un
    prédécesseur au niveau k-1, et ses successeurs sont au niveau k+1
    au plus."""
    for automate in _automates_pour_les_parcours():
        for depart in automate.states:
            niveaux = automate.bfs_levels(depart)
            assert niveaux[0] == {depart}
            niveau_de = {
                etat: k for k, niveau in enumerate(niveaux) for etat in niveau
            }
            assert sum(len(niveau) for niveau in niveaux) == len(niveau_de)
            for k in range(1, len(niveaux)):
                for etat in niveaux[k]:
                    assert any(
                        etat in automate._successors(p)
                        for p in niveaux[k - 1]
                    )
            for etat, k in niveau_de.items():
                for suivant in automate._successors(etat):
                    assert niveau_de[suivant] <= k + 1


def test_bfs_suit_l_ordre_des_niveaux():
    """bfs visite d'abord tout le niveau 0, puis tout le niveau 1..."""
    for automate in _automates_pour_les_parcours():
        for depart in automate.states:
            ordre = automate.bfs(depart)
            position = 0
            for niveau in automate.bfs_levels(depart):
                assert set(ordre[position:position + len(niveau)]) == niveau
                position += len(niveau)
            assert position == len(ordre)


def test_parcours_etat_par_defaut_est_l_etat_initial():
    for automate in _automates_pour_les_parcours():
        initial = automate.initial_state
        assert automate.dfs() == automate.dfs(initial)
        assert automate.dfs_recursive() == automate.dfs_recursive(initial)
        assert automate.bfs() == automate.bfs(initial)
        assert automate.bfs_levels() == automate.bfs_levels(initial)


def test_parcours_etat_inconnu():
    automate = _graphe_parcours()
    with pytest.raises(ValueError):
        automate.dfs('inconnu')
    with pytest.raises(ValueError):
        automate.dfs_recursive('inconnu')
    with pytest.raises(ValueError):
        automate.bfs('inconnu')
    with pytest.raises(ValueError):
        automate.bfs_levels('inconnu')


def test_parcours_retournent_des_tuples():
    automate = _graphe_parcours()
    assert isinstance(automate.dfs(), tuple)
    assert isinstance(automate.dfs_recursive(), tuple)
    assert isinstance(automate.bfs(), tuple)
    niveaux = automate.bfs_levels()
    assert isinstance(niveaux, tuple)
    assert all(isinstance(niveau, frozenset) for niveau in niveaux)


def test_parcours_une_longue_chaine():
    """La version itérative n'est pas limitée par la récursion de Python."""
    n = 3000
    transitions = {f's{i}': {'a': f's{i + 1}'} for i in range(n - 1)}
    transitions[f's{n - 1}'] = {}
    automate = ExtendedDFA(
        states={f's{i}' for i in range(n)},
        input_symbols={'a'},
        transitions=transitions,
        initial_state='s0',
        final_states={f's{n - 1}'},
        allow_partial=True
    )
    attendu = tuple(f's{i}' for i in range(n))
    assert automate.dfs() == attendu
    assert automate.bfs() == attendu
    assert len(automate.bfs_levels()) == n


def test_parcours_ne_modifient_pas_l_automate():
    automate = _graphe_parcours()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.dfs()
    automate.dfs_recursive('q2')
    automate.bfs()
    automate.bfs_levels('q5')
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _composantes(*groupes):
    return frozenset(frozenset(groupe) for groupe in groupes)


def test_scc_valeurs_connues():
    automate = _graphe_parcours()
    assert automate.strongly_connected_components() == _composantes(
        {'q0', 'q1', 'q2', 'q3'}, {'q4'}, {'q5'}
    )


def test_scc_chaine_sans_cycle():
    """Sans cycle, chaque état est une composante à lui seul."""
    assert _automate_chaine().strongly_connected_components() == (
        _composantes({'q0'}, {'q1'}, {'q2'})
    )


def test_scc_cycle_inaccessible():
    """Les composantes ne dépendent pas de l'état initial."""
    automate = _automate_cycle_inaccessible()
    assert automate.strongly_connected_components() == _composantes(
        {'q0'}, {'q1'}, {'q2', 'q3'}
    )


def test_scc_un_cycle_de_trois_etats():
    automate = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q0'}
    )
    assert automate.strongly_connected_components() == _composantes(
        {'q0', 'q1', 'q2'}
    )


def test_scc_nfa_avec_epsilon():
    """q0 -> q1 -> q3 -> q0 par epsilon, q2 et q4 sont des feuilles."""
    assert _nfa_epsilon().strongly_connected_components() == _composantes(
        {'q0', 'q1', 'q3'}, {'q2'}, {'q4'}
    )


def test_scc_une_boucle_ne_cree_pas_de_groupe():
    """q3 boucle sur lui-même mais reste une composante d'un seul état."""
    automate = _automate_avec_puits_et_inaccessible()
    assert automate.strongly_connected_components() == _composantes(
        {'q0'}, {'q1'}, {'q2'}, {'q3'}, {'q4'}
    )


def test_scc_automates_complets_connus():
    assert _pair_a().strongly_connected_components() == _composantes(
        {'p0', 'p1'}
    )
    assert _automate_mots_finissant_par_ab(
    ).strongly_connected_components() == _composantes({'q0', 'q1', 'q2'})
    assert _langage_universel().strongly_connected_components() == (
        _composantes({'q0'})
    )


def test_scc_automate_du_pdf():
    """q0 -> q1 -> q2, avec une boucle sur q2."""
    assert _automate_du_pdf().strongly_connected_components() == (
        _composantes({'q0'}, {'q1'}, {'q2'})
    )


def test_scc_forment_une_partition_des_etats():
    for automate in _automates_pour_les_parcours():
        composantes = automate.strongly_connected_components()
        assert frozenset().union(*composantes) == automate.states
        assert sum(len(c) for c in composantes) == len(automate.states)
        assert all(len(c) > 0 for c in composantes)


def test_scc_deux_etats_ensemble_ssi_atteignables_mutuellement():
    """Vérification croisée avec reachable_states_from."""
    for automate in _automates_pour_les_parcours():
        composantes = automate.strongly_connected_components()
        composante_de = {e: c for c in composantes for e in c}
        for p in automate.states:
            for q in automate.states:
                mutuel = (
                    q in automate.reachable_states_from(p)
                    and p in automate.reachable_states_from(q)
                )
                assert (composante_de[p] == composante_de[q]) == mutuel


def test_scc_coherent_avec_has_cycle():
    """Il y a un cycle si et seulement si une composante a plusieurs états
    ou si un état boucle sur lui-même."""
    for automate in _automates_pour_les_parcours():
        composantes = automate.strongly_connected_components()
        cycle = any(
            len(c) > 1 or any(e in automate._successors(e) for e in c)
            for c in composantes
        )
        assert automate.has_cycle() == cycle


def test_is_strongly_connected_valeurs_connues():
    assert _pair_a().is_strongly_connected() is True
    assert _automate_mots_finissant_par_ab().is_strongly_connected() is True
    assert _langage_universel().is_strongly_connected() is True
    assert _graphe_parcours().is_strongly_connected() is False
    assert _automate_chaine().is_strongly_connected() is False
    assert _automate_du_pdf().is_strongly_connected() is False


def test_is_strongly_connected_coherent_avec_les_composantes():
    for automate in _automates_pour_les_parcours():
        assert automate.is_strongly_connected() == (
            len(automate.strongly_connected_components()) == 1
        )


def test_scc_retourne_des_frozensets():
    composantes = _graphe_parcours().strongly_connected_components()
    assert isinstance(composantes, frozenset)
    assert all(isinstance(c, frozenset) for c in composantes)


def test_scc_une_longue_chaine():
    """La version itérative n'est pas limitée par la récursion de Python."""
    n = 3000
    transitions = {f's{i}': {'a': f's{i + 1}'} for i in range(n - 1)}
    transitions[f's{n - 1}'] = {}
    automate = ExtendedDFA(
        states={f's{i}' for i in range(n)},
        input_symbols={'a'},
        transitions=transitions,
        initial_state='s0',
        final_states={f's{n - 1}'},
        allow_partial=True
    )
    assert len(automate.strongly_connected_components()) == n


def test_scc_ne_modifie_pas_l_automate():
    automate = _graphe_parcours()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.strongly_connected_components()
    automate.is_strongly_connected()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_induced_valeurs_connues_dfa():
    sous = _graphe_parcours().induced_subautomaton({'q0', 'q1', 'q3'})
    assert sous.states == {'q0', 'q1', 'q3'}
    assert sous.transitions == {
        'q0': {'a': 'q1'},
        'q1': {'a': 'q3'},
        'q3': {'a': 'q0'}
    }
    assert sous.initial_state == 'q0'
    assert sous.final_states == set()


def test_induced_supprime_les_transitions_vers_les_etats_retires():
    sous = _graphe_parcours().induced_subautomaton(
        {'q0', 'q1', 'q2', 'q3'})
    assert sous.transitions == {
        'q0': {'a': 'q1', 'b': 'q2'},
        'q1': {'a': 'q3'},
        'q2': {'a': 'q3'},
        'q3': {'a': 'q0'}
    }


def test_induced_etats_finaux_conserves_ou_retires():
    automate = _graphe_parcours()
    avec = automate.induced_subautomaton({'q0', 'q2', 'q4'})
    sans = automate.induced_subautomaton({'q0', 'q2'})
    assert avec.final_states == {'q4'}
    assert sans.final_states == set()


def test_induced_tous_les_etats_redonne_l_automate():
    for automate in [_graphe_parcours(), _automate_du_pdf(), _pair_a()]:
        sous = automate.induced_subautomaton(automate.states)
        assert sous.states == automate.states
        assert sous.transitions == automate.transitions
        assert sous.initial_state == automate.initial_state
        assert sous.final_states == automate.final_states


def test_induced_un_seul_etat():
    sous = _graphe_parcours().induced_subautomaton({'q0'})
    assert sous.states == {'q0'}
    assert sous.transitions == {'q0': {}}
    assert sous.final_states == set()


def test_induced_automate_du_pdf():
    sous = _automate_du_pdf().induced_subautomaton({'q0', 'q1'})
    assert sous.transitions == {'q0': {'a': 'q1'}, 'q1': {}}
    assert sous.final_states == set()


def test_induced_nfa_valeurs_connues():
    """Les lettres sans état d'arrivée disparaissent : q1 perd sa
    transition par 'a' vers q4."""
    sous = _nfa_epsilon().induced_subautomaton({'q0', 'q1', 'q3'})
    assert sous.states == {'q0', 'q1', 'q3'}
    assert sous.transitions == {
        'q0': {'': {'q1'}},
        'q1': {'': {'q3'}},
        'q3': {'': {'q0'}}
    }
    assert sous.final_states == set()


def test_induced_nfa_tous_les_etats():
    automate = _nfa_epsilon()
    sous = automate.induced_subautomaton(automate.states)
    assert sous.states == automate.states
    assert sous.transitions == automate.transitions
    assert sous.final_states == automate.final_states


def test_induced_etat_initial_obligatoire():
    automate = _graphe_parcours()
    with pytest.raises(ValueError):
        automate.induced_subautomaton({'q1', 'q2'})
    with pytest.raises(ValueError):
        automate.induced_subautomaton(set())


def test_induced_etat_inconnu():
    with pytest.raises(ValueError):
        _graphe_parcours().induced_subautomaton({'q0', 'inconnu'})
    with pytest.raises(ValueError):
        _nfa_epsilon().induced_subautomaton({'q0', 'inconnu'})


def test_induced_garde_l_alphabet_et_l_etat_initial():
    for automate in [_graphe_parcours(), _nfa_epsilon()]:
        sous = automate.induced_subautomaton({'q0', 'q1'})
        assert sous.input_symbols == automate.input_symbols
        assert sous.initial_state == automate.initial_state


def test_induced_est_idempotent_et_se_compose():
    automate = _graphe_parcours()
    sous = automate.induced_subautomaton({'q0', 'q1', 'q2', 'q3'})
    encore = sous.induced_subautomaton(sous.states)
    assert encore.states == sous.states
    assert encore.transitions == sous.transitions
    en_deux_temps = sous.induced_subautomaton({'q0', 'q1', 'q3'})
    en_un_temps = automate.induced_subautomaton({'q0', 'q1', 'q3'})
    assert en_deux_temps.states == en_un_temps.states
    assert en_deux_temps.transitions == en_un_temps.transitions
    assert en_deux_temps.final_states == en_un_temps.final_states


def test_induced_langage_inclus_dans_l_original():
    """Tout mot accepté par le sous-automate l'est par l'original."""
    automate = _graphe_parcours()
    mots = _mots_de_test() + ['bb', 'bbb', 'abab']
    for etats in [{'q0', 'q2', 'q4'}, {'q0', 'q1', 'q2', 'q3', 'q4'},
                  {'q0', 'q1', 'q3'}]:
        sous = automate.induced_subautomaton(etats)
        for mot in mots:
            assert (not sous.accepte(mot)) or automate.accepte(mot)
    assert automate.induced_subautomaton({'q0', 'q2', 'q4'}).accepte('bb')


def test_induced_sur_les_etats_utiles_donne_trim():
    """Vérification croisée : trim est un cas particulier."""
    automates = [
        _automate_avec_puits_et_inaccessible(), _automate_du_pdf(),
        _graphe_parcours(), _pair_a(), _automate_chaine(), _nfa_epsilon(),
    ]
    for automate in automates:
        utiles = automate.useful_states()
        assert utiles
        sous = automate.induced_subautomaton(utiles)
        emonde = automate.trim()
        assert sous.states == emonde.states
        assert sous.transitions == emonde.transitions
        assert sous.final_states == emonde.final_states


def test_trim_marche_sur_un_nfa():
    """q2 est accessible mais ne mène à aucun état final."""
    emonde = _nfa_epsilon().trim()
    assert emonde.states == {'q0', 'q1', 'q3', 'q4'}
    assert emonde.transitions == {
        'q0': {'': {'q1'}},
        'q1': {'': {'q3'}, 'a': {'q4'}},
        'q3': {'': {'q0'}},
        'q4': {}
    }
    assert emonde.final_states == {'q4'}
    assert isinstance(emonde, ExtendedNFA)


def test_trim_nfa_conserve_le_langage():
    automate = _nfa_epsilon()
    emonde = automate.trim()
    for mot in ['', 'a', 'aa', 'aaa']:
        assert emonde.accepte(mot) == automate.accepte(mot)
    assert emonde.is_trim() is True


def test_induced_retourne_la_meme_classe():
    assert isinstance(
        _graphe_parcours().induced_subautomaton({'q0'}), ExtendedDFA)
    assert isinstance(
        _nfa_epsilon().induced_subautomaton({'q0'}), ExtendedNFA)


def test_induced_ne_modifie_pas_l_automate():
    automate = _graphe_parcours()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.induced_subautomaton({'q0', 'q1'})
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _tous_les_mots(alphabet, longueur_max):
    mots = ['']
    for longueur in range(1, longueur_max + 1):
        mots += [''.join(m) for m in
                 itertools.product(sorted(alphabet), repeat=longueur)]
    return mots


def _prefixe_clos_a_etoile():
    """Langage a*, complet : le puits s1 n'est pas utile."""
    return ExtendedDFA(
        states={'s0', 's1'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's0', 'b': 's1'},
            's1': {'a': 's1', 'b': 's1'}
        },
        initial_state='s0',
        final_states={'s0'}
    )


def _b_etoile():
    """Langage b*, complet."""
    return ExtendedDFA(
        states={'s0', 's1'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's1', 'b': 's0'},
            's1': {'a': 's1', 'b': 's1'}
        },
        initial_state='s0',
        final_states={'s0'}
    )


def _prefixe_clos_fini():
    """Langage {mot vide, a, ab}, incomplet."""
    return ExtendedDFA(
        states={'s0', 's1', 's2'},
        input_symbols={'a', 'b'},
        transitions={'s0': {'a': 's1'}, 's1': {'b': 's2'}, 's2': {}},
        initial_state='s0',
        final_states={'s0', 's1', 's2'},
        allow_partial=True
    )


def _langage_avec_un_trou():
    """Langage {mot vide} plus les a^n pour n >= 2 : 'aa' est accepté
    mais son préfixe 'a' ne l'est pas."""
    return ExtendedDFA(
        states={'s0', 's1', 's2'},
        input_symbols={'a'},
        transitions={
            's0': {'a': 's1'},
            's1': {'a': 's2'},
            's2': {'a': 's2'}
        },
        initial_state='s0',
        final_states={'s0', 's2'}
    )


def _etat_inaccessible_non_final():
    """Langage a* : s1 n'est pas final et mène à s0, mais rien ne
    l'atteint."""
    return ExtendedDFA(
        states={'s0', 's1'},
        input_symbols={'a'},
        transitions={'s0': {'a': 's0'}, 's1': {'a': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )


def _automates_pour_le_prefixe():
    """Automates de trois états au plus : les mots jusqu'à la longueur 5
    suffisent à détecter une violation (au plus 2 * 3 - 2 lettres)."""
    return [
        _pair_a(), _fini_par_b(), _automate_du_pdf(),
        _automate_mots_finissant_par_ab(), _commence_par_b(),
        _langage_vide(), _langage_universel(), _prefixe_clos_a_etoile(),
        _b_etoile(), _prefixe_clos_fini(), _langage_avec_un_trou(),
        _etat_inaccessible_non_final(),
    ]


def _prefixe_clos_par_les_mots(automate, longueur_max=5):
    """Vérifie la définition directement sur les mots."""
    for mot in _tous_les_mots(automate.input_symbols, longueur_max):
        if automate.accepte(mot):
            if not all(automate.accepte(mot[:k]) for k in range(len(mot))):
                return False
    return True


def test_is_prefix_closed_valeurs_connues():
    assert _prefixe_clos_a_etoile().is_prefix_closed() is True
    assert _b_etoile().is_prefix_closed() is True
    assert _prefixe_clos_fini().is_prefix_closed() is True
    assert _langage_universel().is_prefix_closed() is True
    assert _langage_avec_un_trou().is_prefix_closed() is False
    assert _pair_a().is_prefix_closed() is False
    assert _fini_par_b().is_prefix_closed() is False
    assert _automate_du_pdf().is_prefix_closed() is False
    assert _automate_mots_finissant_par_ab().is_prefix_closed() is False
    assert _commence_par_b().is_prefix_closed() is False


def test_langage_avec_un_trou_est_bien_construit():
    automate = _langage_avec_un_trou()
    assert automate.accepte('') is True
    assert automate.accepte('a') is False
    assert automate.accepte('aa') is True
    assert automate.accepte('aaa') is True


def test_is_prefix_closed_langage_vide():
    """Aucun mot à vérifier : le langage vide est préfixe clos."""
    automate = _langage_vide()
    assert automate.is_empty() is True
    assert automate.is_prefix_closed() is True


def test_is_prefix_closed_le_puits_ne_compte_pas():
    """s1 est accessible mais pas coaccessible : il n'est pas utile."""
    automate = _prefixe_clos_a_etoile()
    assert automate.is_complete() is True
    assert 's1' in automate.accessible_states()
    assert 's1' not in automate.coaccessible_states()
    assert automate.is_prefix_closed() is True


def test_is_prefix_closed_etat_inaccessible_ne_compte_pas():
    """s1 n'est pas final et mène à s0, mais rien ne l'atteint."""
    automate = _etat_inaccessible_non_final()
    assert 's1' not in automate.accessible_states()
    assert 's1' in automate.coaccessible_states()
    assert automate.is_prefix_closed() is True


def test_is_prefix_closed_coherent_avec_la_definition_sur_les_mots():
    for automate in _automates_pour_le_prefixe():
        assert automate.is_prefix_closed() == _prefixe_clos_par_les_mots(
            automate)


def test_is_prefix_closed_invariant_par_trim_et_complete():
    """Émonder ou compléter ne change pas le langage."""
    for automate in _automates_pour_le_prefixe():
        attendu = automate.is_prefix_closed()
        assert automate.trim().is_prefix_closed() == attendu
        assert automate.complete().is_prefix_closed() == attendu


def test_largest_prefix_closed_valeurs_connues():
    sous = _prefixe_clos_a_etoile().largest_prefix_closed_sublanguage()
    assert sous.states == {'s0'}
    assert sous.transitions == {'s0': {'a': 's0'}}
    assert sous.final_states == {'s0'}

    sous = _prefixe_clos_fini().largest_prefix_closed_sublanguage()
    assert sous.states == {'s0', 's1', 's2'}
    assert sous.transitions == {
        's0': {'a': 's1'}, 's1': {'b': 's2'}, 's2': {}
    }
    assert sous.final_states == {'s0', 's1', 's2'}

    # {mot vide} : les a^n pour n >= 2 ont le préfixe 'a' hors du langage
    sous = _langage_avec_un_trou().largest_prefix_closed_sublanguage()
    assert sous.states == {'s0'}
    assert sous.transitions == {'s0': {}}
    assert sous.final_states == {'s0'}

    # nombre pair de 'a' : seuls les mots sans 'a' ont tous leurs préfixes
    # dans le langage, donc b*
    sous = _pair_a().largest_prefix_closed_sublanguage()
    assert sous.states == {'p0'}
    assert sous.transitions == {'p0': {'b': 'p0'}}
    assert sous.final_states == {'p0'}


def test_largest_prefix_closed_etat_initial_non_final():
    """Sans le mot vide, aucun langage non vide n'est préfixe clos."""
    for automate in [_fini_par_b(), _automate_du_pdf(), _commence_par_b(),
                     _langage_vide(), _automate_mots_finissant_par_ab()]:
        resultat = automate.largest_prefix_closed_sublanguage()
        assert resultat.is_empty() is True
        assert resultat.states == {automate.initial_state}
        assert resultat.final_states == set()


def test_largest_prefix_closed_est_prefixe_clos():
    for automate in _automates_pour_le_prefixe():
        resultat = automate.largest_prefix_closed_sublanguage()
        assert resultat.is_prefix_closed() is True


def test_largest_prefix_closed_definition_sur_les_mots():
    """Le résultat accepte w si et seulement si tous les préfixes de w
    (w compris) sont acceptés par l'original."""
    for automate in _automates_pour_le_prefixe():
        resultat = automate.largest_prefix_closed_sublanguage()
        for mot in _tous_les_mots(automate.input_symbols, 5):
            attendu = all(
                automate.accepte(mot[:k]) for k in range(len(mot) + 1)
            )
            assert resultat.accepte(mot) == attendu


def test_largest_prefix_closed_inclus_dans_l_original():
    for automate in _automates_pour_le_prefixe():
        resultat = automate.largest_prefix_closed_sublanguage()
        assert resultat.language_subset(automate) is True


def test_largest_prefix_closed_idempotent():
    for automate in _automates_pour_le_prefixe():
        une = automate.largest_prefix_closed_sublanguage()
        deux = une.largest_prefix_closed_sublanguage()
        assert deux.language_equals(une) is True
        if automate.is_prefix_closed():
            assert une.language_equals(automate) is True


def test_largest_prefix_closed_est_le_plus_grand():
    """Tout sous-langage préfixe clos de L est inclus dans le résultat."""
    prefixes_clos = [
        _prefixe_clos_a_etoile(), _b_etoile(), _prefixe_clos_fini(),
        _langage_vide(), _langage_universel(),
    ]
    sur_ab = [a for a in _automates_pour_le_prefixe()
              if a.input_symbols == {'a', 'b'}]
    for automate in sur_ab:
        plus_grand = automate.largest_prefix_closed_sublanguage()
        for candidat in prefixes_clos:
            if candidat.language_subset(automate):
                assert candidat.language_subset(plus_grand) is True
    assert _b_etoile().language_equals(
        _pair_a().largest_prefix_closed_sublanguage()) is True


def test_largest_prefix_closed_retourne_un_extended_dfa():
    for automate in _automates_pour_le_prefixe():
        assert isinstance(
            automate.largest_prefix_closed_sublanguage(), ExtendedDFA)


def test_prefix_closed_ne_modifient_pas_l_automate():
    automate = _pair_a()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.is_prefix_closed()
    automate.largest_prefix_closed_sublanguage()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _deux_etats_morts():
    """d1 et d2 sont deux puits équivalents : l'automate est complet mais
    pas minimal."""
    return ExtendedDFA(
        states={'s0', 'd1', 'd2'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's0', 'b': 'd1'},
            'd1': {'a': 'd2', 'b': 'd2'},
            'd2': {'a': 'd2', 'b': 'd2'}
        },
        initial_state='s0',
        final_states={'s0'}
    )


def _partiel_avec_etat_mort():
    """m n'a aucune transition et n'est pas final : il est mort."""
    return ExtendedDFA(
        states={'s0', 's1', 'm'},
        input_symbols={'a', 'b'},
        transitions={'s0': {'a': 's1', 'b': 'm'}, 's1': {}, 'm': {}},
        initial_state='s0',
        final_states={'s1'},
        allow_partial=True
    )


def _avec_etat_initial(automate, etat):
    """Même automate, mais le langage est lu depuis `etat`."""
    return ExtendedDFA(
        states=automate.states,
        input_symbols=automate.input_symbols,
        transitions=automate.transitions,
        initial_state=etat,
        final_states=automate.final_states,
        allow_partial=True
    )


def _automates_pour_la_minimisation():
    return [
        _pair_a(), _fini_par_b(), _automate_du_pdf(),
        _automate_mots_finissant_par_ab(), _commence_par_b(),
        _langage_vide(), _langage_universel(), _prefixe_clos_a_etoile(),
        _b_etoile(), _prefixe_clos_fini(), _langage_avec_un_trou(),
        _etat_inaccessible_non_final(), _fini_par_b_redondant(),
        _automate_avec_puits_et_inaccessible(), _deux_etats_morts(),
        _partiel_avec_etat_mort(), _graphe_parcours(),
    ]


def test_distinguishable_pairs_valeurs_connues():
    """t1 et t2 ont le même comportement : seuls les couples avec t0 sont
    distinguables."""
    assert _fini_par_b_redondant().distinguishable_pairs() == frozenset({
        frozenset({'t0', 't1'}), frozenset({'t0', 't2'})
    })


def test_distinguishable_pairs_automate_partiel():
    """Seul le couple (q1, q4) n'est pas distinguable."""
    automate = _automate_avec_puits_et_inaccessible()
    toutes = {
        frozenset(c)
        for c in itertools.combinations(sorted(automate.states), 2)
    }
    assert automate.distinguishable_pairs() == toutes - {
        frozenset({'q1', 'q4'})
    }


def test_distinguishable_pairs_finals_contre_non_finals():
    """Un état final et un état non final sont distinguables par le mot
    vide."""
    for automate in _automates_pour_la_minimisation():
        distinguables = automate.distinguishable_pairs()
        non_finals = automate.states - automate.final_states
        for p in automate.final_states:
            for q in non_finals:
                assert frozenset({p, q}) in distinguables


def test_distinguishable_pairs_definition_par_les_langages():
    """p et q sont distinguables si et seulement si les langages lus
    depuis p et depuis q sont différents."""
    for automate in _automates_pour_la_minimisation():
        distinguables = automate.distinguishable_pairs()
        depuis = {e: _avec_etat_initial(automate, e) for e in automate.states}
        for p, q in itertools.combinations(
                sorted(automate.states, key=str), 2):
            egaux = depuis[p].language_equals(depuis[q])
            assert (frozenset({p, q}) in distinguables) == (not egaux)


def test_distinguishable_pairs_definition_par_les_mots():
    """Même vérification avec la définition : un mot accepté depuis un
    seul des deux états. Un mot de longueur inférieure à |Q| suffit."""
    for automate in _automates_pour_la_minimisation():
        distinguables = automate.distinguishable_pairs()
        mots = _tous_les_mots(automate.input_symbols, len(automate.states))
        depuis = {e: _avec_etat_initial(automate, e) for e in automate.states}
        for p, q in itertools.combinations(
                sorted(automate.states, key=str), 2):
            un_mot_les_separe = any(
                depuis[p].accepte(mot) != depuis[q].accepte(mot)
                for mot in mots
            )
            assert (frozenset({p, q}) in distinguables) == un_mot_les_separe


def test_distinguishable_pairs_sont_des_paires_d_etats():
    for automate in _automates_pour_la_minimisation():
        couples = automate.distinguishable_pairs()
        assert isinstance(couples, frozenset)
        for couple in couples:
            assert isinstance(couple, frozenset)
            assert len(couple) == 2
            assert couple <= automate.states


def test_equivalence_classes_valeurs_connues():
    assert _fini_par_b_redondant().equivalence_classes() == _composantes(
        {'t0'}, {'t1', 't2'}
    )
    assert _automate_avec_puits_et_inaccessible(
    ).equivalence_classes() == _composantes(
        {'q0'}, {'q1', 'q4'}, {'q2'}, {'q3'}
    )
    assert _deux_etats_morts().equivalence_classes() == _composantes(
        {'s0'}, {'d1', 'd2'}
    )
    assert _automate_du_pdf().equivalence_classes() == _composantes(
        {'q0'}, {'q1'}, {'q2'}
    )


def test_equivalence_classes_forment_une_partition():
    for automate in _automates_pour_la_minimisation():
        classes = automate.equivalence_classes()
        assert isinstance(classes, frozenset)
        assert frozenset().union(*classes) == automate.states
        assert sum(len(c) for c in classes) == len(automate.states)


def test_equivalence_classes_coherentes_avec_les_paires():
    for automate in _automates_pour_la_minimisation():
        classes = automate.equivalence_classes()
        distinguables = automate.distinguishable_pairs()
        classe_de = {e: c for c in classes for e in c}
        for p, q in itertools.combinations(
                sorted(automate.states, key=str), 2):
            meme_classe = classe_de[p] == classe_de[q]
            assert meme_classe == (frozenset({p, q}) not in distinguables)


def test_equivalence_classes_ne_melangent_pas_finals_et_non_finals():
    for automate in _automates_pour_la_minimisation():
        for classe in automate.equivalence_classes():
            nb_finals = len(classe & automate.final_states)
            assert nb_finals in (0, len(classe))


def test_equivalence_classes_les_etats_morts_sont_ensemble():
    """Tous les états non coaccessibles reconnaissent le langage vide : ils
    forment à eux seuls une classe."""
    for automate in _automates_pour_la_minimisation():
        morts = automate.states - automate.coaccessible_states()
        if morts:
            assert frozenset(morts) in automate.equivalence_classes()


def test_is_minimal_automates_minimaux():
    for automate in [
        _pair_a(), _fini_par_b(), _automate_mots_finissant_par_ab(),
        _commence_par_b(), _langage_vide(), _langage_universel(),
        _prefixe_clos_a_etoile(), _b_etoile(), _prefixe_clos_fini(),
        _langage_avec_un_trou(), _automate_du_pdf(),
    ]:
        assert automate.is_minimal() is True


def test_is_minimal_automates_non_minimaux():
    """Chacun est non minimal pour une raison différente."""
    # t1 et t2 sont équivalents
    assert _fini_par_b_redondant().is_minimal() is False
    # s1 est inaccessible
    assert _etat_inaccessible_non_final().is_minimal() is False
    # q4 est inaccessible, et q3 est un état mort dans un automate incomplet
    assert _automate_avec_puits_et_inaccessible().is_minimal() is False
    # d1 et d2 sont deux états morts équivalents
    assert _deux_etats_morts().is_minimal() is False
    # m est un état mort dans un automate incomplet
    assert _partiel_avec_etat_mort().is_minimal() is False
    # q5 est inaccessible
    assert _graphe_parcours().is_minimal() is False


def test_is_minimal_coherent_avec_la_bibliotheque():
    """L'automate complet est minimal si et seulement si la minimisation de
    la bibliothèque ne lui retire aucun état."""
    for automate in _automates_pour_la_minimisation():
        complet = automate.complete()
        reduit = _en_dfa_bibliotheque(automate).minify()
        assert complet.is_minimal() == (
            len(reduit.states) == len(complet.states))


def test_minimize_valeurs_connues():
    resultat = _fini_par_b_redondant().minimize()
    assert resultat.states == {'t0', 't1'}
    assert resultat.transitions == {
        't0': {'a': 't0', 'b': 't1'},
        't1': {'a': 't0', 'b': 't1'}
    }
    assert resultat.initial_state == 't0'
    assert resultat.final_states == {'t1'}

    resultat = _etat_inaccessible_non_final().minimize()
    assert resultat.states == {'s0'}
    assert resultat.transitions == {'s0': {'a': 's0'}}
    assert resultat.final_states == {'s0'}

    resultat = _deux_etats_morts().minimize()
    assert resultat.states == {'s0', 'd1'}
    assert resultat.transitions == {
        's0': {'a': 's0', 'b': 'd1'},
        'd1': {'a': 'd1', 'b': 'd1'}
    }
    assert resultat.final_states == {'s0'}


def test_minimize_automates_incomplets():
    """Le puits ajouté pour calculer est retiré du résultat."""
    resultat = _automate_du_pdf().minimize()
    assert resultat.states == {'q0', 'q1', 'q2'}
    assert resultat.transitions == {
        'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}
    }

    resultat = _automate_avec_puits_et_inaccessible().minimize()
    assert resultat.states == {'q0', 'q1', 'q2'}
    assert resultat.transitions == {
        'q0': {'a': 'q1'}, 'q1': {'a': 'q2'}, 'q2': {}
    }
    assert resultat.final_states == {'q2'}

    resultat = _partiel_avec_etat_mort().minimize()
    assert resultat.states == {'s0', 's1'}
    assert resultat.transitions == {'s0': {'a': 's1'}, 's1': {}}
    assert resultat.final_states == {'s1'}


def test_minimize_conserve_le_langage():
    for automate in _automates_pour_la_minimisation():
        resultat = automate.minimize()
        assert resultat.language_equals(automate) is True
        for mot in _tous_les_mots(automate.input_symbols, 4):
            assert resultat.accepte(mot) == automate.accepte(mot)


def test_minimize_donne_un_automate_minimal():
    for automate in _automates_pour_la_minimisation():
        assert automate.minimize().is_minimal() is True


def test_minimize_est_idempotent():
    for automate in _automates_pour_la_minimisation():
        une = automate.minimize()
        deux = une.minimize()
        assert len(deux.states) == len(une.states)
        assert deux.language_equals(une) is True


def test_minimize_ne_grossit_pas():
    for automate in _automates_pour_la_minimisation():
        assert len(automate.minimize().states) <= len(automate.states)


def test_minimize_garde_le_mode_complet_ou_partiel():
    """Un automate dont la partie accessible est complète donne un
    résultat complet. S'il est incomplet et que son langage n'est pas
    vide, le résultat reste incomplet."""
    for automate in _automates_pour_la_minimisation():
        accessibles = automate.induced_subautomaton(
            automate.accessible_states())
        resultat = automate.minimize()
        if accessibles.is_complete():
            assert resultat.is_complete() is True
        elif not automate.is_empty():
            assert resultat.is_complete() is False


def test_minimize_meme_nombre_d_etats_que_la_bibliotheque():
    for automate in _automates_pour_la_minimisation():
        nous = automate.complete().minimize()
        elle = _en_dfa_bibliotheque(automate).minify()
        assert len(nous.states) == len(elle.states)


def test_minimize_un_etat_par_classe_de_myhill_nerode():
    for automate in _automates_pour_la_minimisation():
        accessibles = automate.induced_subautomaton(
            automate.accessible_states())
        attendu = len(accessibles.complete().equivalence_classes())
        assert len(automate.complete().minimize().states) == attendu


def test_minimize_retourne_un_extended_dfa():
    for automate in _automates_pour_la_minimisation():
        assert isinstance(automate.minimize(), ExtendedDFA)


def test_minimize_langage_vide_incomplet():
    """Aucun état final : le résultat n'a qu'un état mort."""
    automate = ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states=set(),
        allow_partial=True
    )
    resultat = automate.minimize()
    assert resultat.states == {'q0'}
    assert resultat.is_empty() is True


def test_minimize_ne_modifie_pas_l_automate():
    automate = _automate_avec_puits_et_inaccessible()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.minimize()
    automate.equivalence_classes()
    automate.is_minimal()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_minimize_deux_automates_equivalents_meme_taille():
    """Deux automates de tailles différentes, un seul automate minimal."""
    a = _fini_par_b().minimize()
    b = _fini_par_b_redondant().minimize()
    assert len(a.states) == len(b.states) == 2
    assert a.language_equals(b) is True


def _nfa_a_b_optionnel_c():
    """Langage {ac, abc} : le 'b' est contourné par un epsilon."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b', 'c'},
        transitions={
            'q0': {'a': {'q1'}},
            'q1': {'b': {'q2'}, '': {'q2'}},
            'q2': {'c': {'q3'}},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q3'}
    )


def _nfa_troisieme_lettre_avant_la_fin_est_a():
    """Langage (a|b)* a (a|b)(a|b) : l'automate déterministe a 2^3 états."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': {'q0', 'q1'}, 'b': {'q0'}},
            'q1': {'a': {'q2'}, 'b': {'q2'}},
            'q2': {'a': {'q3'}, 'b': {'q3'}},
            'q3': {}
        },
        initial_state='q0',
        final_states={'q3'}
    )


def _nfas_pour_la_determinisation():
    return [
        _nfa_finissant_par_ab(), _nfa_epsilon_apres_une_lettre(),
        _nfa_epsilon_au_depart(), _nfa_epsilon(), _nfa_a_b_optionnel_c(),
        _nfa_troisieme_lettre_avant_la_fin_est_a(),
    ]


def test_determinize_valeurs_connues_finissant_par_ab():
    resultat = _nfa_finissant_par_ab().determinize()
    s0 = frozenset({'q0'})
    s1 = frozenset({'q0', 'q1'})
    s2 = frozenset({'q0', 'q2'})
    assert resultat.states == {s0, s1, s2}
    assert resultat.initial_state == s0
    assert resultat.final_states == {s2}
    assert resultat.transitions == {
        s0: {'a': s1, 'b': s0},
        s1: {'a': s1, 'b': s2},
        s2: {'a': s1, 'b': s0}
    }


def test_determinize_valeurs_connues_epsilon_apres_une_lettre():
    """Lire 'a' mène à q1, et l'epsilon ajoute q2. Après un deuxième 'a',
    plus aucun état : on tombe dans l'ensemble vide, le puits."""
    resultat = _nfa_epsilon_apres_une_lettre().determinize()
    s0 = frozenset({'q0'})
    s1 = frozenset({'q1', 'q2'})
    vide = frozenset()
    assert resultat.states == {s0, s1, vide}
    assert resultat.initial_state == s0
    assert resultat.final_states == {s1}
    assert resultat.transitions == {
        s0: {'a': s1}, s1: {'a': vide}, vide: {'a': vide}
    }


def test_determinize_valeurs_connues_epsilon_au_depart():
    resultat = _nfa_epsilon_au_depart().determinize()
    s0 = frozenset({'q0', 'q1'})
    vide = frozenset()
    assert resultat.states == {s0, vide}
    assert resultat.initial_state == s0
    assert resultat.final_states == {s0}
    assert resultat.transitions == {s0: {'a': vide}, vide: {'a': vide}}


def test_determinize_valeurs_connues_nfa_epsilon():
    resultat = _nfa_epsilon().determinize()
    s0 = frozenset({'q0', 'q1', 'q2', 'q3'})
    s1 = frozenset({'q4'})
    vide = frozenset()
    assert resultat.states == {s0, s1, vide}
    assert resultat.initial_state == s0
    assert resultat.final_states == {s1}
    assert resultat.transitions == {
        s0: {'a': s1}, s1: {'a': vide}, vide: {'a': vide}
    }


def test_determinize_etat_initial_est_l_epsilon_fermeture():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.determinize()
        assert resultat.initial_state == automate.epsilon_closure(
            automate.initial_state)


def test_determinize_conserve_le_langage():
    """Même verdict que l'automate d'origine, et que la bibliothèque."""
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.determinize()
        for mot in _tous_les_mots(automate.input_symbols, 5):
            assert resultat.accepte(mot) == automate.accepte(mot)
            assert resultat.accepte(mot) == automate.accepts_input(mot)


def test_determinize_coherent_avec_from_nfa_de_la_bibliotheque():
    """La bibliothèque sert d'arbitre : les deux automates déterministes
    reconnaissent le même langage."""
    for automate in _nfas_pour_la_determinisation():
        nous = automate.determinize()
        elle = DFA.from_nfa(automate)
        assert nous.language_equals(elle) is True


def test_determinize_resultat_est_un_dfa_complet():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.determinize()
        assert isinstance(resultat, ExtendedDFA)
        assert resultat.is_complete() is True
        assert resultat.input_symbols == automate.input_symbols


def test_determinize_etats_sont_des_sous_ensembles_atteignables():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.determinize()
        for etat in resultat.states:
            assert isinstance(etat, frozenset)
            assert etat <= automate.states
        assert resultat.accessible_states() == resultat.states


def test_determinize_ne_cree_que_les_sous_ensembles_atteignables():
    """2^3 = 8 sous-ensembles possibles, mais seuls 3 sont atteints."""
    automate = _nfa_finissant_par_ab()
    assert len(automate.determinize().states) == 3
    assert len(automate.states) == 3


def test_determinize_explosion_exponentielle():
    """Le langage 'la 3e lettre avant la fin est a' exige 2^3 = 8 états."""
    resultat = _nfa_troisieme_lettre_avant_la_fin_est_a().determinize()
    assert len(resultat.states) == 8
    assert resultat.is_minimal() is True
    for mot in _tous_les_mots({'a', 'b'}, 6):
        attendu = len(mot) >= 3 and mot[-3] == 'a'
        assert resultat.accepte(mot) == attendu


def test_determinize_nfa_deja_deterministe_garde_sa_taille():
    """Un automate déterministe complet converti en non déterministe
    redonne autant d'états : les sous-ensembles sont des singletons."""
    for dfa in [_pair_a(), _fini_par_b(), _automate_mots_finissant_par_ab(),
                _commence_par_b()]:
        resultat = ExtendedNFA.from_dfa(dfa).determinize()
        assert len(resultat.states) == len(dfa.states)
        assert resultat.language_equals(dfa) is True


def test_determinize_depuis_un_dfa_partiel_ajoute_le_puits():
    """L'automate du PDF a 3 états : le puits vide est le 4e."""
    dfa = _automate_du_pdf()
    resultat = ExtendedNFA.from_dfa(dfa).determinize()
    assert len(resultat.states) == 4
    assert frozenset() in resultat.states
    assert resultat.final_states == {frozenset({'q2'})}
    assert resultat.language_equals(dfa) is True


def test_determinize_du_reverse_donne_le_miroir():
    """reverse puis determinize : l'automate déterministe obtenu accepte w
    si et seulement si l'original accepte w à l'envers."""
    for dfa in [_automate_mots_finissant_par_ab(), _fini_par_b(),
                _commence_par_b(), _pair_a()]:
        miroir = dfa.reverse().determinize()
        for mot in _tous_les_mots(dfa.input_symbols, 5):
            assert miroir.accepte(mot) == dfa.accepte(mot[::-1])


def test_determinize_epsilon_optionnel():
    resultat = _nfa_a_b_optionnel_c().determinize()
    assert resultat.accepte('ac') is True
    assert resultat.accepte('abc') is True
    assert resultat.accepte('abbc') is False
    assert resultat.accepte('c') is False
    assert resultat.accepte('') is False


def test_determinize_ne_modifie_pas_l_automate():
    automate = _nfa_epsilon()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.determinize()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def test_remove_epsilon_valeurs_connues_apres_une_lettre():
    resultat = _nfa_epsilon_apres_une_lettre().remove_epsilon_transitions()
    assert resultat.states == {'q0', 'q1', 'q2'}
    assert resultat.initial_state == 'q0'
    assert resultat.final_states == {'q1', 'q2'}
    assert resultat.transitions == {
        'q0': {'a': {'q1', 'q2'}}, 'q1': {}, 'q2': {}
    }


def test_remove_epsilon_valeurs_connues_epsilon_au_depart():
    """Le mot vide est accepté : l'état initial devient final."""
    resultat = _nfa_epsilon_au_depart().remove_epsilon_transitions()
    assert resultat.final_states == {'q0', 'q1'}
    assert resultat.transitions == {'q0': {}, 'q1': {}}
    assert resultat.accepte('') is True


def test_remove_epsilon_valeurs_connues_cycle_d_epsilon():
    resultat = _nfa_epsilon().remove_epsilon_transitions()
    assert resultat.states == {'q0', 'q1', 'q2', 'q3', 'q4'}
    assert resultat.initial_state == 'q0'
    assert resultat.final_states == {'q4'}
    assert resultat.transitions == {
        'q0': {'a': {'q4'}},
        'q1': {'a': {'q4'}},
        'q2': {},
        'q3': {'a': {'q4'}},
        'q4': {}
    }


def test_remove_epsilon_valeurs_connues_epsilon_optionnel():
    resultat = _nfa_a_b_optionnel_c().remove_epsilon_transitions()
    assert resultat.final_states == {'q3'}
    assert resultat.transitions == {
        'q0': {'a': {'q1', 'q2'}},
        'q1': {'b': {'q2'}, 'c': {'q3'}},
        'q2': {'c': {'q3'}},
        'q3': {}
    }
    assert resultat.accepte('ac') is True
    assert resultat.accepte('abc') is True
    assert resultat.accepte('abbc') is False


def test_remove_epsilon_supprime_tous_les_epsilon():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        assert resultat.has_epsilon_transitions() is False
        for sortantes in resultat.transitions.values():
            assert not sortantes.get('')


def test_remove_epsilon_garde_etats_alphabet_et_etat_initial():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        assert resultat.states == automate.states
        assert resultat.input_symbols == automate.input_symbols
        assert resultat.initial_state == automate.initial_state


def test_remove_epsilon_les_etats_finaux_ne_diminuent_pas():
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        assert automate.final_states <= resultat.final_states


def test_remove_epsilon_definition_des_transitions():
    """δ'(p, a) est l'union, pour q dans l'ε-fermeture de p, des
    ε-fermetures de δ(q, a). Vérification avec la fermeture de la classe."""
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        for p in automate.states:
            for lettre in automate.input_symbols:
                attendu = frozenset().union(*[
                    automate.epsilon_closure_set(
                        automate.transitions.get(q, {}).get(
                            lettre, frozenset()))
                    for q in automate.epsilon_closure(p)
                ])
                obtenu = frozenset(resultat.transitions[p].get(lettre, ()))
                assert obtenu == attendu


def test_remove_epsilon_conserve_le_langage():
    """Même verdict que l'original, et que la bibliothèque."""
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        for mot in _tous_les_mots(automate.input_symbols, 5):
            assert resultat.accepte(mot) == automate.accepte(mot)
            assert resultat.accepte(mot) == automate.accepts_input(mot)


def test_remove_epsilon_meme_langage_apres_determinisation():
    """Comparaison complète des langages, sans limite de longueur."""
    for automate in _nfas_pour_la_determinisation():
        resultat = automate.remove_epsilon_transitions()
        assert resultat.determinize().language_equals(
            automate.determinize()) is True


def test_remove_epsilon_sans_epsilon_ne_change_rien():
    for automate in [_nfa_finissant_par_ab(),
                     _nfa_troisieme_lettre_avant_la_fin_est_a()]:
        resultat = automate.remove_epsilon_transitions()
        assert resultat.transitions == automate.transitions
        assert resultat.final_states == automate.final_states
    for dfa in [_pair_a(), _automate_du_pdf(), _fini_par_b()]:
        nfa = ExtendedNFA.from_dfa(dfa)
        resultat = nfa.remove_epsilon_transitions()
        assert resultat.has_epsilon_transitions() is False
        assert resultat.determinize().language_equals(dfa) is True


def test_remove_epsilon_est_idempotent():
    for automate in _nfas_pour_la_determinisation():
        une = automate.remove_epsilon_transitions()
        deux = une.remove_epsilon_transitions()
        assert deux.transitions == une.transitions
        assert deux.final_states == une.final_states


def test_remove_epsilon_peut_rester_non_deterministe():
    """q0 mène à deux états par la lettre 'a' : plus d'epsilon, mais pas
    déterministe. Sans transition du tout, il l'est."""
    assert _nfa_epsilon_apres_une_lettre(
    ).remove_epsilon_transitions().is_deterministic() is False
    assert _nfa_epsilon_au_depart(
    ).remove_epsilon_transitions().is_deterministic() is True


def test_remove_epsilon_retourne_un_extended_nfa():
    for automate in _nfas_pour_la_determinisation():
        assert isinstance(
            automate.remove_epsilon_transitions(), ExtendedNFA)


def test_has_epsilon_transitions_valeurs_connues():
    assert _nfa_epsilon().has_epsilon_transitions() is True
    assert _nfa_epsilon_au_depart().has_epsilon_transitions() is True
    assert _nfa_a_b_optionnel_c().has_epsilon_transitions() is True
    assert _nfa_finissant_par_ab().has_epsilon_transitions() is False
    assert ExtendedNFA.from_dfa(
        _pair_a()).has_epsilon_transitions() is False


def test_remove_epsilon_ne_modifie_pas_l_automate():
    automate = _nfa_epsilon()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.remove_epsilon_transitions()
    automate.has_epsilon_transitions()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres


def _en_dfa(automate):
    """Version déterministe de l'automate, quel que soit son type."""
    if isinstance(automate, ExtendedNFA):
        return automate.determinize()
    return automate


def _automates_pour_brzozowski():
    return _automates_pour_la_minimisation() + _nfas_pour_la_determinisation()


def _miroir_deterministe(automate):
    if isinstance(automate, ExtendedNFA):
        return automate._reverse_determinize()
    return ExtendedNFA.from_dfa(automate)._reverse_determinize()


def test_reverse_determinize_valeurs_connues():
    resultat = _nfa_finissant_par_ab()._reverse_determinize()
    fs = frozenset
    qa, qb, qc, vide = fs({'q2'}), fs({'q1'}), fs({'q0'}), fs()
    assert resultat.states == {qa, qb, qc, vide}
    assert resultat.initial_state == qa
    assert resultat.final_states == {qc}
    assert resultat.transitions == {
        qa: {'a': vide, 'b': qb},
        qb: {'a': qc, 'b': vide},
        qc: {'a': qc, 'b': qc},
        vide: {'a': vide, 'b': vide},
    }


def test_reverse_determinize_reconnait_le_miroir():
    for automate in _automates_pour_brzozowski():
        miroir = _miroir_deterministe(automate)
        for mot in _tous_les_mots(automate.input_symbols, 5):
            assert miroir.accepte(mot) == automate.accepte(mot[::-1])


def test_reverse_determinize_est_complet_et_accessible():
    for automate in _automates_pour_brzozowski():
        miroir = _miroir_deterministe(automate)
        assert isinstance(miroir, ExtendedDFA)
        assert miroir.is_complete() is True
        assert miroir.accessible_states() == miroir.states


def test_reverse_determinize_langage_vide():
    """Aucun état final : un seul sous-ensemble, le vide, non final."""
    miroir = _miroir_deterministe(_langage_vide())
    assert miroir.states == {frozenset()}
    assert miroir.final_states == set()


def test_brzozowski_valeurs_connues():
    resultat = _nfa_finissant_par_ab().brzozowski_automaton()
    fs = frozenset
    qa, qb, qc = fs({'q2'}), fs({'q1'}), fs({'q0'})
    s_c, s_bc, s_ac = fs({qc}), fs({qb, qc}), fs({qa, qc})
    assert resultat.states == {s_c, s_bc, s_ac}
    assert resultat.initial_state == s_c
    assert resultat.final_states == {s_ac}
    assert resultat.transitions == {
        s_c: {'a': s_bc, 'b': s_c},
        s_bc: {'a': s_bc, 'b': s_ac},
        s_ac: {'a': s_bc, 'b': s_c},
    }


def test_brzozowski_conserve_le_langage():
    for automate in _automates_pour_brzozowski():
        resultat = automate.brzozowski_automaton()
        assert resultat.language_equals(_en_dfa(automate)) is True
        for mot in _tous_les_mots(automate.input_symbols, 4):
            assert resultat.accepte(mot) == automate.accepte(mot)


def test_brzozowski_meme_nombre_d_etats_que_minimize():
    """Deux algorithmes différents doivent trouver la même taille."""
    for automate in _automates_pour_brzozowski():
        attendu = len(_en_dfa(automate).complete().minimize().states)
        assert len(automate.brzozowski_automaton().states) == attendu


def test_brzozowski_donne_un_automate_minimal_et_complet():
    for automate in _automates_pour_brzozowski():
        resultat = automate.brzozowski_automaton()
        assert resultat.is_complete() is True
        assert resultat.is_minimal() is True
        assert resultat.accessible_states() == resultat.states


def test_brzozowski_coherent_avec_la_bibliotheque():
    """minify de la bibliothèque sert d'arbitre sur les automates
    déterministes."""
    for automate in _automates_pour_la_minimisation():
        elle = _en_dfa_bibliotheque(automate).minify()
        assert len(automate.brzozowski_automaton().states) == len(elle.states)


def test_brzozowski_explosion_exponentielle():
    """Le langage 'la 3e lettre avant la fin est a' exige 2^3 = 8 états
    même pour l'automate minimal."""
    resultat = _nfa_troisieme_lettre_avant_la_fin_est_a(
    ).brzozowski_automaton()
    assert len(resultat.states) == 8


def test_brzozowski_langage_vide_et_universel():
    assert len(_langage_vide().brzozowski_automaton().states) == 1
    assert len(_langage_universel().brzozowski_automaton().states) == 1
    assert _langage_vide().brzozowski_automaton().is_empty() is True
    assert _langage_universel().brzozowski_automaton().is_universal() is True


def test_brzozowski_automate_incomplet_garde_son_puits():
    """a b a* : trois états utiles plus le puits, soit 4 états complets."""
    resultat = _automate_du_pdf().brzozowski_automaton()
    assert len(resultat.states) == 4
    assert resultat.is_complete() is True


def test_brzozowski_depuis_un_nfa_avec_epsilon():
    """Le langage de _nfa_epsilon est {a} : état initial, état final,
    puits."""
    resultat = _nfa_epsilon().brzozowski_automaton()
    assert len(resultat.states) == 3
    assert resultat.accepte('a') is True
    assert resultat.accepte('') is False
    assert resultat.accepte('aa') is False


def test_brzozowski_est_idempotent():
    for automate in _automates_pour_brzozowski():
        une = automate.brzozowski_automaton()
        deux = une.brzozowski_automaton()
        assert len(deux.states) == len(une.states)
        assert deux.language_equals(une) is True


def test_brzozowski_dfa_et_nfa_donnent_le_meme_resultat():
    for dfa in _automates_pour_la_minimisation():
        direct = dfa.brzozowski_automaton()
        via_nfa = ExtendedNFA.from_dfa(dfa).brzozowski_automaton()
        assert direct.states == via_nfa.states
        assert direct.transitions == via_nfa.transitions
        assert direct.final_states == via_nfa.final_states


def test_brzozowski_retourne_un_extended_dfa():
    for automate in _automates_pour_brzozowski():
        assert isinstance(automate.brzozowski_automaton(), ExtendedDFA)


def test_brzozowski_ne_modifie_pas_l_automate():
    for automate in [_automate_du_pdf(), _nfa_epsilon()]:
        avant = (automate.states, automate.transitions,
                 automate.initial_state, automate.final_states)
        automate.brzozowski_automaton()
        apres = (automate.states, automate.transitions,
                 automate.initial_state, automate.final_states)
        assert avant == apres


def _pair_a_renomme():
    """Même automate que _pair_a, avec d'autres noms d'états."""
    return ExtendedDFA(
        states={'x', 'y'},
        input_symbols={'a', 'b'},
        transitions={
            'x': {'a': 'y', 'b': 'x'},
            'y': {'a': 'x', 'b': 'y'}
        },
        initial_state='x',
        final_states={'x'}
    )


def _automate_du_pdf_renomme(variante=False):
    """Même automate que _automate_du_pdf, avec d'autres noms. Avec
    variante=True, x0 a une transition de plus (par 'b')."""
    transitions = {'x0': {'a': 'x1'}, 'x1': {'b': 'x2'}, 'x2': {'a': 'x2'}}
    if variante:
        transitions['x0'] = {'a': 'x1', 'b': 'x0'}
    return ExtendedDFA(
        states={'x0', 'x1', 'x2'},
        input_symbols={'a', 'b'},
        transitions=transitions,
        initial_state='x0',
        final_states={'x2'},
        allow_partial=True
    )


def _deux_etats_a_cible_unique():
    """s0 mène à s1 par 'a' comme par 'b'."""
    return ExtendedDFA(
        states={'s0', 's1'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's1', 'b': 's1'},
            's1': {'a': 's1', 'b': 's1'}
        },
        initial_state='s0',
        final_states={'s1'}
    )


def _deux_etats_avec_boucle():
    """t0 mène à t1 par 'a' mais boucle sur lui-même par 'b'."""
    return ExtendedDFA(
        states={'t0', 't1'},
        input_symbols={'a', 'b'},
        transitions={
            't0': {'a': 't1', 'b': 't0'},
            't1': {'a': 't1', 'b': 't1'}
        },
        initial_state='t0',
        final_states={'t1'}
    )


def _trois_etats_en_etoile():
    """s0 envoie 'a' vers s1 et 'b' vers s2 : deux états distincts."""
    return ExtendedDFA(
        states={'s0', 's1', 's2'},
        input_symbols={'a', 'b'},
        transitions={
            's0': {'a': 's1', 'b': 's2'},
            's1': {'a': 's0', 'b': 's0'},
            's2': {'a': 's0', 'b': 's0'}
        },
        initial_state='s0',
        final_states={'s0'}
    )


def _trois_etats_en_cycle():
    """t0 -> t1 -> t2 -> t0, quelle que soit la lettre."""
    return ExtendedDFA(
        states={'t0', 't1', 't2'},
        input_symbols={'a', 'b'},
        transitions={
            't0': {'a': 't1', 'b': 't1'},
            't1': {'a': 't2', 'b': 't2'},
            't2': {'a': 't0', 'b': 't0'}
        },
        initial_state='t0',
        final_states={'t0'}
    )


def _paires_isomorphes():
    """Quatre paires dont tous les états sont accessibles."""
    return [
        (_pair_a(), _pair_a_renomme()),
        (_automate_du_pdf(), _automate_du_pdf_renomme()),
        (_fini_par_b(), _fini_par_b_redondant().minimize()),
        (_fini_par_b(), _dfa_de_la_bibliotheque_fini_par_b()),
    ]


def _sur_ab(automates):
    return [a for a in automates if a.input_symbols == {'a', 'b'}]


def test_find_isomorphism_valeurs_connues():
    assert _pair_a().find_isomorphism(_pair_a_renomme()) == {
        'p0': 'x', 'p1': 'y'
    }
    assert _fini_par_b().find_isomorphism(
        _fini_par_b_redondant().minimize()
    ) == {'r0': 't0', 'r1': 't1'}


def test_find_isomorphism_automates_partiels():
    assert _automate_du_pdf().find_isomorphism(
        _automate_du_pdf_renomme()
    ) == {'q0': 'x0', 'q1': 'x1', 'q2': 'x2'}
    # x0 a une transition de plus : les lettres ne correspondent plus
    assert _automate_du_pdf().find_isomorphism(
        _automate_du_pdf_renomme(variante=True)
    ) is None


def test_is_isomorphic_valeurs_connues():
    assert _pair_a().is_isomorphic(_pair_a_renomme()) is True
    assert _pair_a().is_isomorphic(_fini_par_b()) is False
    assert _pair_a().is_isomorphic(_commence_par_b()) is False


def test_is_isomorphic_meme_langage_ne_suffit_pas():
    """Deux automates de tailles différentes, un seul langage."""
    a, b = _fini_par_b(), _fini_par_b_redondant()
    assert a.language_equals(b) is True
    assert a.is_isomorphic(b) is False
    assert a.is_isomorphic(a) is True
    assert b.is_isomorphic(b) is True


def test_is_isomorphic_etat_final_different():
    """Même structure, mais l'état final n'est pas le même."""
    autre = ExtendedDFA(
        states={'x', 'y'},
        input_symbols={'a', 'b'},
        transitions={
            'x': {'a': 'y', 'b': 'x'},
            'y': {'a': 'x', 'b': 'y'}
        },
        initial_state='x',
        final_states={'y'}
    )
    assert _pair_a().is_isomorphic(autre) is False


def test_find_isomorphism_conflit_de_correspondance():
    """s1 devrait correspondre à t1 (par 'a') et à t0 (par 'b')."""
    a, b = _deux_etats_a_cible_unique(), _deux_etats_avec_boucle()
    assert a.find_isomorphism(b) is None
    assert b.find_isomorphism(a) is None


def test_find_isomorphism_pas_injective():
    """s1 et s2 seraient envoyés sur le même état t1."""
    a, b = _trois_etats_en_etoile(), _trois_etats_en_cycle()
    assert a.find_isomorphism(b) is None
    assert b.find_isomorphism(a) is None


def test_is_isomorphic_ignore_les_etats_inaccessibles():
    """s1 est inaccessible : la partie accessible est un seul état."""
    seul = ExtendedDFA(
        states={'z'},
        input_symbols={'a'},
        transitions={'z': {'a': 'z'}},
        initial_state='z',
        final_states={'z'}
    )
    automate = _etat_inaccessible_non_final()
    assert len(automate.states) == 2
    assert automate.find_isomorphism(seul) == {'s0': 'z'}
    assert automate.is_isomorphic(seul) is True


def test_find_isomorphism_est_une_bijection_qui_preserve_la_structure():
    """Vérification de la correspondance, sans passer par l'algorithme."""
    for a, b in _paires_isomorphes():
        assert a.accessible_states() == a.states
        f = a.find_isomorphism(b)
        assert f is not None
        assert set(f) == a.states
        assert set(f.values()) == b.states
        assert len(set(f.values())) == len(f)
        assert f[a.initial_state] == b.initial_state
        for p in a.states:
            assert (p in a.final_states) == (f[p] in b.final_states)
        total_a = sum(len(s) for s in a.transitions.values())
        total_b = sum(len(s) for s in b.transitions.values())
        assert total_a == total_b
        for p, sortantes in a.transitions.items():
            for lettre, suivant in sortantes.items():
                assert b.transitions[f[p]][lettre] == f[suivant]


def test_is_isomorphic_reflexive_et_identite():
    for automate in _automates_pour_la_minimisation():
        correspondance = automate.find_isomorphism(automate)
        assert correspondance == {
            e: e for e in automate.accessible_states()
        }
        assert automate.is_isomorphic(automate) is True


def test_is_isomorphic_symetrique():
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        assert a.is_isomorphic(b) == b.is_isomorphic(a)


def test_is_isomorphic_implique_meme_langage():
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        if a.is_isomorphic(b):
            assert a.language_equals(b) is True


def test_deux_automates_minimaux_du_meme_langage_sont_isomorphes():
    """Les deux minimisations (remplissage de table et Brzozowski) donnent
    le même automate, au nom des états près."""
    for automate in _automates_pour_brzozowski():
        brzozowski = automate.brzozowski_automaton()
        table = _en_dfa(automate).complete().minimize()
        assert brzozowski.is_isomorphic(table) is True
    a = _fini_par_b().brzozowski_automaton()
    b = _fini_par_b_redondant().brzozowski_automaton()
    assert a.is_isomorphic(b) is True


def test_is_isomorphic_avec_un_dfa_de_la_bibliotheque():
    ordinaire = _dfa_de_la_bibliotheque_fini_par_b()
    assert _fini_par_b().is_isomorphic(ordinaire) is True
    assert _fini_par_b().find_isomorphism(ordinaire) == {
        'r0': 'r0', 'r1': 'r1'
    }
    assert _pair_a().is_isomorphic(ordinaire) is False


def test_is_isomorphic_alphabets_differents():
    autre_alphabet = ExtendedDFA(
        states={'s0'},
        input_symbols={'c'},
        transitions={'s0': {'c': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    with pytest.raises(ValueError):
        _pair_a().is_isomorphic(autre_alphabet)
    with pytest.raises(ValueError):
        _pair_a().find_isomorphism(autre_alphabet)


def test_is_isomorphic_autre_n_est_pas_un_automate_deterministe():
    with pytest.raises(TypeError):
        _pair_a().is_isomorphic('pas un automate')
    with pytest.raises(TypeError):
        _pair_a().is_isomorphic(_nfa_finissant_par_ab())


def test_isomorphism_ne_modifie_pas_les_automates():
    a, b = _automate_du_pdf(), _automate_du_pdf_renomme()
    avant_a = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.find_isomorphism(b)
    a.is_isomorphic(b)
    apres_a = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant_a == apres_a
    assert avant_b == apres_b


def _fini_par_aa():
    """Mots qui finissent par 'aa'."""
    return ExtendedDFA(
        states={'u0', 'u1', 'u2'},
        input_symbols={'a', 'b'},
        transitions={
            'u0': {'a': 'u1', 'b': 'u0'},
            'u1': {'a': 'u2', 'b': 'u0'},
            'u2': {'a': 'u2', 'b': 'u0'}
        },
        initial_state='u0',
        final_states={'u2'}
    )


def _premier_mot_qui_separe(a, b, longueur_max):
    """Cherche par force brute, dans l'ordre : longueur d'abord, puis
    ordre alphabétique."""
    for mot in _tous_les_mots(a.input_symbols, longueur_max):
        if a.accepte(mot) != b.accepte(mot):
            return mot
    return None


def test_distinguishing_word_valeurs_connues():
    # le mot vide est accepté par un seul des deux
    assert _pair_a().distinguishing_word(_fini_par_b()) == ''
    assert _langage_vide().distinguishing_word(_langage_universel()) == ''
    assert _automate_du_pdf().distinguishing_word(_pair_a()) == ''
    # 'a' est rejeté par les deux, 'b' non
    assert _fini_par_b().distinguishing_word(
        _automate_mots_finissant_par_ab()) == 'b'
    assert _automate_du_pdf().distinguishing_word(_commence_par_b()) == 'b'
    # 'a' est accepté par a* mais pas par b*
    assert _b_etoile().distinguishing_word(_prefixe_clos_a_etoile()) == 'a'


def test_distinguishing_word_plus_court_puis_ordre_alphabetique():
    """À la longueur 2, 'aa' vient avant 'ab' : les deux séparent les
    langages, on garde le premier."""
    a, b = _fini_par_aa(), _automate_mots_finissant_par_ab()
    assert a.distinguishing_word(b) == 'aa'
    assert b.distinguishing_word(a) == 'aa'


def test_distinguishing_word_automate_partiel():
    """Langages a b a* et b* a b a* : le premier mot qui les sépare est
    'bab' (accepté par le second, bloqué dans le premier)."""
    variante = _automate_du_pdf_renomme(variante=True)
    assert _automate_du_pdf().distinguishing_word(variante) == 'bab'
    assert _automate_du_pdf().accepte('bab') is False
    assert variante.accepte('bab') is True


def test_distinguishing_word_aucun_si_equivalents():
    assert _fini_par_b().distinguishing_word(_fini_par_b_redondant()) is None
    assert _pair_a().distinguishing_word(_pair_a_renomme()) is None
    assert _automate_du_pdf().distinguishing_word(_automate_du_pdf()) is None
    assert _automate_du_pdf().distinguishing_word(
        _automate_du_pdf().complete()) is None
    assert _langage_vide().distinguishing_word(_langage_vide()) is None


def test_distinguishing_word_separe_vraiment_les_deux_automates():
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        mot = a.distinguishing_word(b)
        if mot is not None:
            assert a.accepte(mot) != b.accepte(mot)
            assert set(mot) <= {'a', 'b'}


def test_distinguishing_word_coherent_avec_language_equals():
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        assert (a.distinguishing_word(b) is None) == a.language_equals(b)


def test_distinguishing_word_est_le_plus_court_et_le_plus_petit():
    """Vérification par force brute, sans passer par l'algorithme."""
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        mot = a.distinguishing_word(b)
        if mot is None:
            assert _premier_mot_qui_separe(a, b, 6) is None
        else:
            assert mot == _premier_mot_qui_separe(a, b, len(mot))


def test_distinguishing_word_symetrique():
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        assert a.distinguishing_word(b) == b.distinguishing_word(a)


def test_distinguishing_word_appartient_a_une_difference():
    """Le mot est dans L1 \\ L2 ou dans L2 \\ L1 : vérification croisée
    avec difference, un autre de tes algorithmes."""
    automates = _sur_ab(_automates_pour_la_minimisation())
    for a, b in itertools.product(automates, repeat=2):
        mot = a.distinguishing_word(b)
        if mot is not None:
            assert (a.difference(b).accepte(mot)
                    or b.difference(a).accepte(mot))


def test_distinguishing_word_avec_le_complement():
    """Un automate et son complément se séparent toujours par le mot
    vide : l'un l'accepte, l'autre non."""
    for automate in _automates_pour_la_minimisation():
        assert automate.distinguishing_word(automate.complement()) == ''


def test_distinguishing_word_avec_un_dfa_de_la_bibliotheque():
    ordinaire = _dfa_de_la_bibliotheque_fini_par_b()
    assert _fini_par_b().distinguishing_word(ordinaire) is None
    assert _pair_a().distinguishing_word(ordinaire) == ''


def test_distinguishing_word_alphabets_differents():
    autre_alphabet = ExtendedDFA(
        states={'s0'},
        input_symbols={'c'},
        transitions={'s0': {'c': 's0'}},
        initial_state='s0',
        final_states={'s0'}
    )
    with pytest.raises(ValueError):
        _pair_a().distinguishing_word(autre_alphabet)


def test_distinguishing_word_autre_n_est_pas_un_automate_deterministe():
    with pytest.raises(TypeError):
        _pair_a().distinguishing_word('pas un automate')
    with pytest.raises(TypeError):
        _pair_a().distinguishing_word(_nfa_finissant_par_ab())


def test_distinguishing_word_ne_modifie_pas_les_automates():
    a, b = _automate_du_pdf(), _pair_a()
    avant_a = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.distinguishing_word(b)
    apres_a = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant_a == apres_a
    assert avant_b == apres_b


def _nfa_un_mot(mot, alphabet=('a', 'b')):
    """Langage {mot} : une chaîne d'états z0 -> z1 -> ... -> zn."""
    etats = [f'z{i}' for i in range(len(mot) + 1)]
    transitions = {e: {} for e in etats}
    for i, lettre in enumerate(mot):
        transitions[etats[i]] = {lettre: {etats[i + 1]}}
    return ExtendedNFA(
        states=set(etats),
        input_symbols=set(alphabet),
        transitions=transitions,
        initial_state=etats[0],
        final_states={etats[-1]}
    )


def _nfa_epsilon_sur_ab():
    """Langage {a}, avec un epsilon au départ."""
    return ExtendedNFA(
        states={'e0', 'e1', 'e2'},
        input_symbols={'a', 'b'},
        transitions={
            'e0': {'': {'e1'}},
            'e1': {'a': {'e2'}},
            'e2': {}
        },
        initial_state='e0',
        final_states={'e2'}
    )


def _en_nfa(automate):
    """Version non déterministe de l'automate, quel que soit son type."""
    if isinstance(automate, ExtendedNFA):
        return automate
    return ExtendedNFA.from_dfa(automate)


def _automates_rationnels():
    """Dix automates sur {a, b}, déterministes ou non."""
    return [
        _nfa_finissant_par_ab(), _nfa_troisieme_lettre_avant_la_fin_est_a(),
        _nfa_un_mot('ab'), _nfa_un_mot(''), _nfa_un_mot('a'),
        _nfa_epsilon_sur_ab(), _pair_a(), _fini_par_b(), _automate_du_pdf(),
        _langage_vide(),
    ]


def _accepte_par_decoupage(a, b, mot):
    """mot est dans L1.L2 s'il se découpe en u (dans L1) et v (dans L2)."""
    return any(
        a.accepte(mot[:k]) and b.accepte(mot[k:])
        for k in range(len(mot) + 1)
    )


def _dans_l_etoile(automate, mot):
    """mot est dans L* s'il est vide ou s'il commence par un mot non vide
    de L suivi d'un mot de L*."""
    if mot == '':
        return True
    return any(
        automate.accepte(mot[:k]) and _dans_l_etoile(automate, mot[k:])
        for k in range(1, len(mot) + 1)
    )


def test_concatenate_valeurs_connues():
    resultat = _nfa_un_mot('a').concatenate(_nfa_un_mot('b'))
    assert resultat.states == {
        (0, 'z0'), (0, 'z1'), (1, 'z0'), (1, 'z1')
    }
    assert resultat.initial_state == (0, 'z0')
    assert resultat.final_states == {(1, 'z1')}
    assert resultat.transitions == {
        (0, 'z0'): {'a': {(0, 'z1')}},
        (0, 'z1'): {'': {(1, 'z0')}},
        (1, 'z0'): {'b': {(1, 'z1')}},
        (1, 'z1'): {}
    }
    assert resultat.accepte('ab') is True
    assert resultat.accepte('a') is False
    assert resultat.accepte('ba') is False


def test_concatenate_renomme_les_etats_meme_avec_lui_meme():
    automate = _nfa_finissant_par_ab()
    resultat = automate.concatenate(automate)
    assert len(resultat.states) == 2 * len(automate.states)
    assert resultat.initial_state == (0, 'q0')
    assert resultat.final_states == {(1, 'q2')}
    assert resultat.transitions[(0, 'q2')][''] == {(1, 'q0')}
    assert resultat.accepte('abab') is True
    assert resultat.accepte('ab') is False


def test_concatenate_definition_par_decoupage():
    for a, b in itertools.product(_automates_rationnels(), repeat=2):
        resultat = _en_nfa(a).concatenate(b)
        for mot in _tous_les_mots({'a', 'b'}, 4):
            assert resultat.accepte(mot) == _accepte_par_decoupage(
                a, b, mot)


def test_concatenate_avec_le_mot_vide_ne_change_rien():
    mot_vide = _nfa_un_mot('')
    for automate in _automates_rationnels():
        a = _en_nfa(automate)
        reference = a.determinize()
        assert mot_vide.concatenate(a).determinize().language_equals(
            reference) is True
        assert a.concatenate(mot_vide).determinize().language_equals(
            reference) is True


def test_concatenate_avec_le_langage_vide_est_vide():
    vide = _langage_vide()
    for automate in _automates_rationnels():
        a = _en_nfa(automate)
        assert a.concatenate(vide).is_empty() is True
        assert _en_nfa(vide).concatenate(a).is_empty() is True


def test_concatenate_est_associative():
    a = _nfa_finissant_par_ab()
    b = _nfa_un_mot('a')
    c = _nfa_epsilon_sur_ab()
    gauche = a.concatenate(b).concatenate(c).determinize()
    droite = a.concatenate(b.concatenate(c)).determinize()
    assert gauche.language_equals(droite) is True


def test_concatenate_alphabets_differents():
    """L'alphabet du résultat est l'union des deux."""
    a = _nfa_un_mot('a', ('a',))
    b = _nfa_un_mot('b', ('b',))
    resultat = a.concatenate(b)
    assert resultat.input_symbols == {'a', 'b'}
    assert resultat.accepte('ab') is True
    assert resultat.accepte('ba') is False
    assert resultat.accepte('a') is False
    assert b.concatenate(a).accepte('ba') is True


def test_concatenate_accepte_un_dfa_et_un_nfa_de_la_bibliotheque():
    a = _nfa_un_mot('a')
    ordinaire = _dfa_de_la_bibliotheque_fini_par_b()
    nfa_bibliotheque = NFA(
        states={'n0', 'n1'},
        input_symbols={'a', 'b'},
        transitions={'n0': {'b': {'n1'}}, 'n1': {}},
        initial_state='n0',
        final_states={'n1'}
    )
    avec_dfa = a.concatenate(ordinaire)
    assert avec_dfa.accepte('ab') is True
    assert avec_dfa.accepte('aab') is True
    assert avec_dfa.accepte('a') is False
    assert avec_dfa.accepte('b') is False
    avec_nfa = a.concatenate(nfa_bibliotheque)
    assert avec_nfa.accepte('ab') is True
    assert avec_nfa.accepte('abb') is False
    assert avec_nfa.accepte('b') is False


def test_concatenate_autre_n_est_pas_un_automate():
    with pytest.raises(TypeError):
        _nfa_un_mot('a').concatenate('pas un automate')


def test_concatenate_conserve_le_langage_apres_suppression_des_epsilon():
    for a, b in itertools.product(_automates_rationnels()[:4], repeat=2):
        resultat = _en_nfa(a).concatenate(b)
        sans = resultat.remove_epsilon_transitions()
        for mot in _tous_les_mots({'a', 'b'}, 4):
            assert sans.accepte(mot) == resultat.accepte(mot)


def test_concatenate_retourne_un_extended_nfa_avec_des_epsilon():
    resultat = _nfa_un_mot('a').concatenate(_nfa_un_mot('b'))
    assert isinstance(resultat, ExtendedNFA)
    assert resultat.has_epsilon_transitions() is True
    # sans état final à gauche, aucun epsilon n'est ajouté
    sans_final = _en_nfa(_langage_vide()).concatenate(_nfa_un_mot('b'))
    assert sans_final.has_epsilon_transitions() is False


def test_concatenate_coherent_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre, si elle a cette méthode."""
    if not hasattr(NFA, 'concatenate'):
        pytest.skip("NFA.concatenate n'existe pas dans cette version")
    for a, b in itertools.product(_automates_rationnels()[:4], repeat=2):
        nous = a.concatenate(b).determinize()
        elle = DFA.from_nfa(NFA.concatenate(a, b))
        assert nous.language_equals(elle) is True


def test_concatenate_ne_modifie_pas_les_automates():
    a, b = _nfa_epsilon(), _nfa_finissant_par_ab()
    avant_a = (a.states, a.transitions, a.initial_state, a.final_states)
    avant_b = (b.states, b.transitions, b.initial_state, b.final_states)
    a.concatenate(b)
    apres_a = (a.states, a.transitions, a.initial_state, a.final_states)
    apres_b = (b.states, b.transitions, b.initial_state, b.final_states)
    assert avant_a == apres_a
    assert avant_b == apres_b


def test_star_valeurs_connues():
    resultat = _nfa_un_mot('a').star()
    assert resultat.states == {'z0', 'z1', 'etoile'}
    assert resultat.initial_state == 'etoile'
    assert resultat.final_states == {'etoile'}
    assert resultat.transitions == {
        'z0': {'a': {'z1'}},
        'z1': {'': {'etoile'}},
        'etoile': {'': {'z0'}}
    }
    for mot in ['', 'a', 'aa', 'aaa']:
        assert resultat.accepte(mot) is True
    assert resultat.accepte('b') is False
    assert resultat.accepte('ab') is False


def test_star_definition():
    for automate in _automates_rationnels():
        resultat = _en_nfa(automate).star()
        for mot in _tous_les_mots({'a', 'b'}, 5):
            assert resultat.accepte(mot) == _dans_l_etoile(automate, mot)


def test_star_accepte_toujours_le_mot_vide():
    for automate in _automates_rationnels():
        assert _en_nfa(automate).star().accepte('') is True
    # l'étoile du langage vide est {mot vide}
    resultat = _en_nfa(_langage_vide()).star()
    assert resultat.accepte('a') is False
    assert resultat.accepte('ab') is False


def test_star_du_mot_vide_reste_le_mot_vide():
    """Les epsilon forment un cycle : le parcours doit s'arrêter."""
    resultat = _nfa_un_mot('').star()
    assert resultat.accepte('') is True
    assert resultat.accepte('a') is False
    assert resultat.accepte('ab') is False
    assert resultat.determinize().language_equals(
        _nfa_un_mot('').determinize()) is True


def test_star_est_idempotente():
    for automate in _automates_rationnels():
        a = _en_nfa(automate)
        assert a.star().star().determinize().language_equals(
            a.star().determinize()) is True


def test_star_contient_le_langage():
    for automate in _automates_rationnels():
        a = _en_nfa(automate)
        assert a.determinize().language_subset(
            a.star().determinize()) is True


def test_star_lien_avec_la_concatenation():
    """L* = {mot vide} union L.L*, et L.L* est inclus dans L*."""
    mot_vide = _nfa_un_mot('').determinize()
    for automate in _automates_rationnels():
        a = _en_nfa(automate)
        etoile = a.star().determinize()
        a_etoile = a.concatenate(a.star()).determinize()
        assert a_etoile.language_subset(etoile) is True
        assert mot_vide.union(a_etoile).language_equals(etoile) is True


def test_star_coherent_avec_la_bibliotheque():
    """La bibliothèque sert d'arbitre, si elle a cette méthode."""
    if not hasattr(NFA, 'kleene_star'):
        pytest.skip("NFA.kleene_star n'existe pas dans cette version")
    for automate in _automates_rationnels()[:6]:
        a = _en_nfa(automate)
        nous = a.star().determinize()
        elle = DFA.from_nfa(NFA.kleene_star(a))
        assert nous.language_equals(elle) is True


def test_star_nom_du_nouvel_etat_deja_pris():
    automate = ExtendedNFA(
        states={'etoile', 'f'},
        input_symbols={'a'},
        transitions={'etoile': {'a': {'f'}}, 'f': {}},
        initial_state='etoile',
        final_states={'f'}
    )
    resultat = automate.star()
    assert resultat.states == {'etoile', 'f', 'etoile_'}
    assert resultat.initial_state == 'etoile_'
    assert resultat.final_states == {'etoile_'}
    assert resultat.transitions == {
        'etoile': {'a': {'f'}},
        'f': {'': {'etoile_'}},
        'etoile_': {'': {'etoile'}}
    }
    assert resultat.accepte('aa') is True


def test_star_retourne_un_extended_nfa_avec_un_seul_etat_final():
    for automate in _automates_rationnels():
        resultat = _en_nfa(automate).star()
        assert isinstance(resultat, ExtendedNFA)
        assert len(resultat.final_states) == 1
        assert resultat.initial_state in resultat.final_states
        assert resultat.has_epsilon_transitions() is True


def test_star_ne_modifie_pas_l_automate():
    automate = _nfa_finissant_par_ab()
    avant = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    automate.star()
    apres = (automate.states, automate.transitions,
             automate.initial_state, automate.final_states)
    assert avant == apres
