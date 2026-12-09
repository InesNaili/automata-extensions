"""Tests des morphismes d'automates, des congruences et du quotient (n°61)."""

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


def _fin_par_a_redondant():
    """Même langage : q1 et q3 sont équivalents."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q3'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q3', 'b': 'q0'},
                     'q3': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1', 'q3'})


def _fin_par_a_avec_inaccessible():
    return ExtendedDFA(
        states={'q0', 'q1', 'z'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'},
                     'z': {'a': 'z', 'b': 'z'}},
        initial_state='q0', final_states={'q1'})


def _nombre_pair_de_a():
    return ExtendedDFA(
        states={'p', 'i'}, input_symbols=AB,
        transitions={'p': {'a': 'i', 'b': 'p'}, 'i': {'a': 'p', 'b': 'i'}},
        initial_state='p', final_states={'p'})


def _un_seul_mot_ab():
    """Le langage {ab}, automate incomplet."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {}},
        initial_state='q0', final_states={'q2'}, allow_partial=True)


def _langage_vide():
    return ExtendedDFA(
        states={'q0'}, input_symbols=AB,
        transitions={'q0': {'a': 'q0', 'b': 'q0'}},
        initial_state='q0', final_states=set())


def _universel_a_un_etat():
    return ExtendedDFA(
        states={'s'}, input_symbols=AB,
        transitions={'s': {'a': 's', 'b': 's'}},
        initial_state='s', final_states={'s'})


def _chaine_sur_a():
    """x -a-> y -a-> z -a-> z, final z, alphabet {a}."""
    return ExtendedDFA(
        states={'x', 'y', 'z'}, input_symbols={'a'},
        transitions={'x': {'a': 'y'}, 'y': {'a': 'z'}, 'z': {'a': 'z'}},
        initial_state='x', final_states={'z'})


AUTOMATES = [_fin_par_a, _fin_par_a_redondant, _fin_par_a_avec_inaccessible,
             _nombre_pair_de_a, _un_seul_mot_ab, _langage_vide]


def _plat(automate):
    return {e: dict(t) for e, t in automate.transitions.items()}


def _bloc(*etats):
    return frozenset(etats)


# ---------------------------------------------------------------------------
# is_congruence
# ---------------------------------------------------------------------------

def test_congruence_a_la_main():
    automate = _fin_par_a_redondant()
    assert automate.is_congruence([{'q0'}, {'q1', 'q3'}])
    assert automate.is_congruence([{'q0'}, {'q1'}, {'q3'}])       # triviale


def test_pas_une_congruence_finaux_melanges():
    automate = _fin_par_a_redondant()
    assert not automate.is_congruence([{'q0', 'q1'}, {'q3'}])
    assert not automate.is_congruence([{'q0', 'q1', 'q3'}])


def test_pas_une_congruence_transitions_incompatibles():
    """x et y sont non finaux, mais x -a-> y et y -a-> z vont dans deux
    blocs différents."""
    assert not _chaine_sur_a().is_congruence([{'x', 'y'}, {'z'}])
    assert _chaine_sur_a().is_congruence([{'x'}, {'y'}, {'z'}])


def test_pas_une_congruence_transition_absente_d_un_cote():
    """Dans {ab}, q0 -a-> q1 mais q1 n'a pas de transition par a."""
    assert not _un_seul_mot_ab().is_congruence([{'q0', 'q1'}, {'q2'}])


@pytest.mark.parametrize('partition, raison', [
    ([{'q0'}, {'q1'}], 'aucun bloc'),                  # q3 oublié
    ([{'q0'}, {'q1', 'q3'}, {'q3'}], 'deux blocs'),    # q3 deux fois
    ([{'q0'}, {'q1', 'q3'}, set()], 'bloc vide'),
    ([{'q0'}, {'q1', 'q3', 'zzz'}], "pas un état"),
])
def test_pas_une_partition(partition, raison):
    automate = _fin_par_a_redondant()
    assert not automate.is_congruence(partition)
    with pytest.raises(ValueError, match=raison):
        automate.quotient_automaton(partition)


# ---------------------------------------------------------------------------
# quotient_automaton et projection
# ---------------------------------------------------------------------------

def test_quotient_a_la_main():
    automate = _fin_par_a_redondant()
    quotient = automate.quotient_automaton([{'q0'}, {'q1', 'q3'}])
    assert isinstance(quotient, ExtendedDFA)
    assert quotient.states == {_bloc('q0'), _bloc('q1', 'q3')}
    assert quotient.initial_state == _bloc('q0')
    assert quotient.final_states == {_bloc('q1', 'q3')}
    assert _plat(quotient) == {
        _bloc('q0'): {'a': _bloc('q1', 'q3'), 'b': _bloc('q0')},
        _bloc('q1', 'q3'): {'a': _bloc('q1', 'q3'), 'b': _bloc('q0')},
    }


def test_projection_a_la_main():
    automate = _fin_par_a_redondant()
    assert automate.projection([{'q0'}, {'q1', 'q3'}]) == {
        'q0': _bloc('q0'), 'q1': _bloc('q1', 'q3'), 'q3': _bloc('q1', 'q3')}


def test_quotient_message_d_erreur_precis():
    with pytest.raises(ValueError, match='mélange'):
        _fin_par_a_redondant().quotient_automaton([{'q0', 'q1', 'q3'}])
    with pytest.raises(ValueError, match="compatible avec la lettre 'a'"):
        _chaine_sur_a().quotient_automaton([{'x', 'y'}, {'z'}])


def test_quotient_de_l_automate_partiel():
    automate = _un_seul_mot_ab()
    quotient = automate.quotient_automaton([{'q0'}, {'q1'}, {'q2'}])
    assert _plat(quotient) == {
        _bloc('q0'): {'a': _bloc('q1')},
        _bloc('q1'): {'b': _bloc('q2')},
        _bloc('q2'): {},
    }


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_quotient_par_les_classes_d_equivalence_est_le_minimal(fabrique):
    """Fusionner les états équivalents donne l'automate minimal.
    (Automates complets : sur un automate partiel, un état mort explicite
    n'est pas fusionnable avec une transition absente.)"""
    automate = fabrique().complete()
    quotient = automate.quotient_automaton(automate.equivalence_classes())
    assert quotient.is_isomorphic(automate.minimize())
    for mot in MOTS:
        assert quotient.accepts_input(mot) == automate.accepts_input(mot), mot


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_quotient_trivial_est_isomorphe(fabrique):
    automate = fabrique()
    singletons = [{etat} for etat in automate.states]
    assert automate.quotient_automaton(singletons).is_isomorphic(automate)


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_la_projection_est_un_morphisme_strict(fabrique):
    automate = fabrique().complete()
    partition = automate.equivalence_classes()
    quotient = automate.quotient_automaton(partition)
    projection = automate.projection(partition)
    assert automate.is_morphism(quotient, projection)
    assert set(projection.values()) == set(quotient.states)    # surjective


def test_quotient_ne_modifie_pas_l_automate():
    automate = _fin_par_a_redondant()
    avant = (automate.states, automate.final_states, _plat(automate))
    automate.quotient_automaton([{'q0'}, {'q1', 'q3'}])
    automate.projection([{'q0'}, {'q1', 'q3'}])
    assert (automate.states, automate.final_states, _plat(automate)) == avant


# ---------------------------------------------------------------------------
# is_morphism
# ---------------------------------------------------------------------------

def test_morphisme_a_la_main():
    source, but = _fin_par_a_redondant(), _fin_par_a()
    assert source.is_morphism(but, {'q0': 'q0', 'q1': 'q1', 'q3': 'q1'})


def test_morphisme_refuse_les_mauvaises_fonctions():
    source, but = _fin_par_a_redondant(), _fin_par_a()
    # mauvais état initial
    assert not source.is_morphism(but, {'q0': 'q1', 'q1': 'q1', 'q3': 'q1'})
    # une transition n'est pas préservée : q1 -b-> q0 deviendrait q1 -b-> q1
    assert not source.is_morphism(but, {'q0': 'q0', 'q1': 'q1', 'q3': 'q0'})
    # un état final envoyé sur un état non final
    assert not source.is_morphism(but, {'q0': 'q0', 'q1': 'q0', 'q3': 'q1'})
    # fonction non définie sur q3
    assert not source.is_morphism(but, {'q0': 'q0', 'q1': 'q1'})


def test_morphisme_ignore_les_etats_inaccessibles():
    source, but = _fin_par_a_avec_inaccessible(), _fin_par_a()
    assert source.is_morphism(but, {'q0': 'q0', 'q1': 'q1'})   # z non défini


def test_morphisme_strict_ou_non():
    """« finit par a » vers l'automate universel à un état."""
    source, universel = _fin_par_a(), _universel_a_un_etat()
    constante = {'q0': 's', 'q1': 's'}
    assert not source.is_morphism(universel, constante)             # strict
    assert source.is_morphism(universel, constante, strict=False)   # L ⊆ L'


def test_morphisme_erreurs():
    source, but = _fin_par_a(), _fin_par_a()
    with pytest.raises(ValueError,
                       match="pas un état de l'automate de départ"):
        source.is_morphism(but, {'q0': 'q0', 'q1': 'q1', 'nope': 'q0'})
    with pytest.raises(ValueError,
                       match="pas un état de l'automate d'arrivée"):
        source.is_morphism(but, {'q0': 'q0', 'q1': 'nope'})
    with pytest.raises(ValueError, match='même alphabet'):
        source.is_morphism(_chaine_sur_a(), {'q0': 'x', 'q1': 'y'})


# ---------------------------------------------------------------------------
# find_morphism
# ---------------------------------------------------------------------------

def test_find_morphism_a_la_main():
    assert _fin_par_a_redondant().find_morphism(_fin_par_a()) == {
        'q0': 'q0', 'q1': 'q1', 'q3': 'q1'}


def test_find_morphism_n_existe_pas_dans_l_autre_sens():
    """Le petit automate n'a pas de morphisme vers le grand : q1 -a-> q1 dans
    le petit, mais q1 -a-> q3 dans le grand."""
    assert _fin_par_a().find_morphism(_fin_par_a_redondant()) is None


def test_find_morphism_langages_differents():
    assert _fin_par_a().find_morphism(_nombre_pair_de_a()) is None


def test_find_morphism_identite():
    for fabrique in AUTOMATES:
        automate = fabrique()
        identite = automate.find_morphism(automate)
        assert identite == {e: e for e in automate.accessible_states()}


def test_find_morphism_ignore_les_etats_inaccessibles():
    assert _fin_par_a_avec_inaccessible().find_morphism(_fin_par_a()) == {
        'q0': 'q0', 'q1': 'q1'}


def test_find_morphism_non_strict():
    source, universel = _fin_par_a(), _universel_a_un_etat()
    assert source.find_morphism(universel) is None
    phi = source.find_morphism(universel, strict=False)
    assert phi == {'q0': 's', 'q1': 's'}


def test_find_morphism_alphabets_differents():
    with pytest.raises(ValueError, match='même alphabet'):
        _fin_par_a().find_morphism(_chaine_sur_a())


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_tout_automate_a_un_morphisme_vers_son_minimal(fabrique):
    """Théorème : A se projette sur l'automate minimal complet."""
    automate = fabrique()
    minimal = automate.complete().minimize()
    morphisme = automate.find_morphism(minimal)
    assert morphisme is not None
    assert automate.is_morphism(minimal, morphisme)


@pytest.mark.parametrize('premier, second', list(
    itertools.product(AUTOMATES, repeat=2)))
def test_un_morphisme_strict_conserve_le_langage(premier, second):
    source, but = premier(), second()
    if source.find_morphism(but) is not None:
        for mot in MOTS:
            assert source.accepts_input(mot) == but.accepts_input(mot), mot


@pytest.mark.parametrize('premier, second', list(
    itertools.product(AUTOMATES, repeat=2)))
def test_un_morphisme_non_strict_conserve_l_inclusion(premier, second):
    source, but = premier(), second()
    if source.find_morphism(but, strict=False) is not None:
        for mot in MOTS:
            if source.accepts_input(mot):
                assert but.accepts_input(mot), mot


def test_composition_de_morphismes():
    a, b = _fin_par_a_redondant(), _fin_par_a()
    c = _fin_par_a().residual_automaton()
    phi, psi = a.find_morphism(b), b.find_morphism(c)
    composition = {etat: psi[phi[etat]] for etat in phi}
    assert a.is_morphism(c, composition)
    assert composition == a.find_morphism(c)
