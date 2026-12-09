"""Tests des classes de Myhill-Nerode et de l'automate résiduel (n°59, 60)."""

import itertools

import pytest

from automata_extensions.fa import ExtendedDFA

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]


def _fin_par_a():
    """Les mots qui se terminent par a."""
    return ExtendedDFA(
        states={'q0', 'q1'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1'})


def _nombre_pair_de_a():
    return ExtendedDFA(
        states={'p', 'i'}, input_symbols=AB,
        transitions={'p': {'a': 'i', 'b': 'p'}, 'i': {'a': 'p', 'b': 'i'}},
        initial_state='p', final_states={'p'})


def _un_seul_mot_ab():
    """Le langage {ab}, automate incomplet : pas de puits."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {}},
        initial_state='q0', final_states={'q2'}, allow_partial=True)


def _multiple_de_trois_b():
    return ExtendedDFA(
        states={'r0', 'r1', 'r2'}, input_symbols=AB,
        transitions={'r0': {'a': 'r0', 'b': 'r1'},
                     'r1': {'a': 'r1', 'b': 'r2'},
                     'r2': {'a': 'r2', 'b': 'r0'}},
        initial_state='r0', final_states={'r0'})


def _langage_vide():
    return ExtendedDFA(
        states={'q0'}, input_symbols=AB,
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0', final_states=set())


def _langage_universel():
    return ExtendedDFA(
        states={'q0'}, input_symbols=AB,
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0', final_states={'q0'})


def _redondant_avec_inaccessible():
    """Les mots qui se terminent par a, avec des états équivalents en trop
    (q1 et q3) et un état inaccessible (z)."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q3', 'z'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q3', 'b': 'q0'},
                     'q3': {'a': 'q1', 'b': 'q0'},
                     'z': {'a': 'z', 'b': 'z'}},
        initial_state='q0', final_states={'q1', 'q3', 'z'})


AUTOMATES = [_fin_par_a, _nombre_pair_de_a, _un_seul_mot_ab,
             _multiple_de_trois_b, _langage_vide, _langage_universel,
             _redondant_avec_inaccessible]


# ---------------------------------------------------------------------------
# myhill_nerode_classes (n°59)
# ---------------------------------------------------------------------------

def test_classes_fin_par_a_a_la_main():
    classes = _fin_par_a().myhill_nerode_classes()
    assert list(classes) == ['', 'a']
    # quotient par ε : les mots qui finissent par a
    assert classes[''].accepts_input('a') and classes[''].accepts_input('ba')
    assert not classes[''].accepts_input('')
    assert not classes[''].accepts_input('ab')
    # quotient par a : ε est accepté en plus
    assert classes['a'].accepts_input('') and classes['a'].accepts_input('ba')
    assert not classes['a'].accepts_input('b')


def test_classes_nombre_pair_de_a_a_la_main():
    assert list(_nombre_pair_de_a().myhill_nerode_classes()) == ['', 'a']


def test_classes_un_seul_mot_a_la_main():
    """Quotients : {ab}, {b}, {ε}, ∅ ; représentants dans l'ordre
    longueur puis alphabétique."""
    classes = _un_seul_mot_ab().myhill_nerode_classes()
    assert list(classes) == ['', 'a', 'b', 'ab']
    langages = {mot: [m for m in MOTS if q.accepts_input(m)]
                for mot, q in classes.items()}
    assert langages == {'': ['ab'], 'a': ['b'], 'b': [], 'ab': ['']}


def test_classes_langage_vide_et_universel():
    assert list(_langage_vide().myhill_nerode_classes()) == ['']
    assert list(_langage_universel().myhill_nerode_classes()) == ['']


def test_classes_multiple_de_trois():
    assert list(_multiple_de_trois_b().myhill_nerode_classes()) == [
        '', 'b', 'bb']


def test_classes_ignorent_les_etats_inaccessibles_et_redondants():
    assert list(_redondant_avec_inaccessible().myhill_nerode_classes()) == [
        '', 'a']


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_nombre_de_classes_est_celui_de_l_automate_minimal(fabrique):
    automate = fabrique()
    assert len(automate.myhill_nerode_classes()) == len(
        automate.complete().minimize().states)


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_chaque_quotient_est_le_quotient_a_gauche(fabrique):
    automate = fabrique()
    for mot, quotient in automate.myhill_nerode_classes().items():
        for suite in MOTS[:63]:
            assert quotient.accepts_input(suite) == (
                automate.accepts_input(mot + suite)), (mot, suite)


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_classes_definition_de_myhill_nerode(fabrique):
    """u ~ v si et seulement si aucun mot w ne les distingue. Un mot
    distinguant est plus court que le nombre de classes : on essaie tous
    les w jusqu'à cette longueur."""
    automate = fabrique()
    classes = automate.myhill_nerode_classes()
    taille = len(classes)
    suites = [m for m in MOTS if len(m) <= taille]
    lus = [m for m in MOTS if len(m) <= 3]

    def classe_de(mot):
        for representant, quotient in classes.items():
            if all(quotient.accepts_input(w) == automate.accepts_input(mot + w)
                   for w in suites):
                return representant
        return None

    for mot in lus:
        assert classe_de(mot) is not None, mot
    for u, v in itertools.combinations(lus, 2):
        indistinguables = all(
            automate.accepts_input(u + w) == automate.accepts_input(v + w)
            for w in suites)
        assert (classe_de(u) == classe_de(v)) == indistinguables, (u, v)


def test_classes_ne_modifient_pas_l_automate():
    automate = _un_seul_mot_ab()
    avant = (automate.states, automate.final_states, automate.initial_state,
             {e: dict(t) for e, t in automate.transitions.items()})
    automate.myhill_nerode_classes()
    apres = (automate.states, automate.final_states, automate.initial_state,
             {e: dict(t) for e, t in automate.transitions.items()})
    assert avant == apres


# ---------------------------------------------------------------------------
# residual_automaton (n°60)
# ---------------------------------------------------------------------------

def _plat(automate):
    return {e: dict(t) for e, t in automate.transitions.items()}


def test_residuel_fin_par_a_a_la_main():
    residuel = _fin_par_a().residual_automaton()
    assert isinstance(residuel, ExtendedDFA)
    assert residuel.states == {'ε', 'a'}
    assert residuel.initial_state == 'ε'
    assert residuel.final_states == {'a'}
    assert _plat(residuel) == {'ε': {'a': 'a', 'b': 'ε'},
                               'a': {'a': 'a', 'b': 'ε'}}


def test_residuel_un_seul_mot_a_la_main():
    residuel = _un_seul_mot_ab().residual_automaton()
    assert residuel.states == {'ε', 'a', 'b', 'ab'}
    assert residuel.final_states == {'ab'}
    assert _plat(residuel) == {
        'ε': {'a': 'a', 'b': 'b'},
        'a': {'a': 'b', 'b': 'ab'},
        'b': {'a': 'b', 'b': 'b'},
        'ab': {'a': 'b', 'b': 'b'},
    }


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_residuel_meme_langage(fabrique):
    automate = fabrique()
    residuel = automate.residual_automaton()
    for mot in MOTS:
        assert residuel.accepts_input(mot) == automate.accepts_input(mot), mot


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_residuel_est_complet_et_minimal(fabrique):
    residuel = fabrique().residual_automaton()
    assert residuel.is_complete()
    assert residuel.is_minimal()


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_residuel_est_isomorphe_a_l_automate_minimal(fabrique):
    automate = fabrique()
    assert automate.residual_automaton().is_isomorphic(
        automate.complete().minimize())


def test_residuel_noms_des_etats_sont_les_representants():
    residuel = _multiple_de_trois_b().residual_automaton()
    assert residuel.states == {'ε', 'b', 'bb'}
    assert residuel.transitions['ε']['b'] == 'b'
    assert residuel.transitions['bb']['b'] == 'ε'
    assert residuel.final_states == {'ε'}


def test_residuel_ne_modifie_pas_l_automate():
    automate = _redondant_avec_inaccessible()
    avant = (automate.states, automate.final_states, _plat(automate))
    automate.residual_automaton()
    assert (automate.states, automate.final_states, _plat(automate)) == avant
