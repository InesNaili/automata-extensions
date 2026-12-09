"""Tests du monoïde de transition et du monoïde syntaxique (n°62)."""

import itertools

import pytest

from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa.monoide import TransitionMonoid

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]


# ---------------------------------------------------------------------------
# Automates d'essai (calculs à la main dans les tests)
# ---------------------------------------------------------------------------

def _fin_par_a():
    """Les mots qui se terminent par a."""
    return ExtendedDFA(
        states={'q0', 'q1'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1'})


def _redondant_avec_inaccessible():
    """Même langage, avec q1 et q3 équivalents et un état inaccessible z."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q3', 'z'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q3', 'b': 'q0'},
                     'q3': {'a': 'q1', 'b': 'q0'},
                     'z': {'a': 'z', 'b': 'z'}},
        initial_state='q0', final_states={'q1', 'q3', 'z'})


def _nombre_pair_de_a():
    return ExtendedDFA(
        states={'p', 'i'}, input_symbols=AB,
        transitions={'p': {'a': 'i', 'b': 'p'}, 'i': {'a': 'p', 'b': 'i'}},
        initial_state='p', final_states={'p'})


def _multiple_de_trois_b():
    return ExtendedDFA(
        states={'r0', 'r1', 'r2'}, input_symbols=AB,
        transitions={'r0': {'a': 'r0', 'b': 'r1'},
                     'r1': {'a': 'r1', 'b': 'r2'},
                     'r2': {'a': 'r2', 'b': 'r0'}},
        initial_state='r0', final_states={'r0'})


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


AUTOMATES = [_fin_par_a, _redondant_avec_inaccessible, _nombre_pair_de_a,
             _multiple_de_trois_b, _un_seul_mot_ab, _langage_vide]

# fonctions de transition complètes, pour tester la classe seule
FIN_PAR_A = {'n': {'a': 'f', 'b': 'n'}, 'f': {'a': 'f', 'b': 'n'}}
MOT_AB = {'s0': {'a': 's1', 'b': 'z'}, 's1': {'a': 'z', 'b': 's2'},
          's2': {'a': 'z', 'b': 'z'}, 'z': {'a': 'z', 'b': 'z'}}


def _fin_par_a_seul():
    return TransitionMonoid(['f', 'n'], AB, FIN_PAR_A)


def _mot_ab_seul():
    return TransitionMonoid(['s0', 's1', 's2', 'z'], AB, MOT_AB)


def _z2():
    return TransitionMonoid(
        ['p', 'i'], AB, {'p': {'a': 'i', 'b': 'p'}, 'i': {'a': 'p', 'b': 'i'}})


def _z3():
    return TransitionMonoid(
        ['0', '1', '2'], AB,
        {'0': {'a': '0', 'b': '1'}, '1': {'a': '1', 'b': '2'},
         '2': {'a': '2', 'b': '0'}})


MONOIDES = [_fin_par_a_seul, _mot_ab_seul, _z2, _z3]


# ---------------------------------------------------------------------------
# La classe TransitionMonoid
# ---------------------------------------------------------------------------

def test_monoide_fin_par_a_a_la_main():
    monoide = _fin_par_a_seul()
    assert dict(monoide.elements) == {
        '': ('f', 'n'), 'a': ('f', 'f'), 'b': ('n', 'n')}
    assert list(monoide) == ['', 'a', 'b']
    assert len(monoide) == 3
    assert monoide.identity == ''
    assert monoide.states == ('f', 'n')
    assert monoide.input_symbols == ('a', 'b')


def test_monoide_fin_par_a_table_a_la_main():
    """Dans ce monoïde, uv = v pour toute lettre v (le dernier gagne)."""
    table = _fin_par_a_seul().multiplication_table()
    attendu = {(u, v): v for u in ['', 'a', 'b'] for v in ['a', 'b']}
    attendu.update({(u, ''): u for u in ['', 'a', 'b']})
    assert table == attendu


def test_monoide_fin_par_a_proprietes():
    monoide = _fin_par_a_seul()
    assert monoide.product('a', 'b') == 'b'
    assert monoide.product('b', 'a') == 'a'
    assert not monoide.is_commutative()
    assert monoide.idempotents() == ('', 'a', 'b')


def test_monoide_groupe_a_deux_elements():
    monoide = _z2()
    assert list(monoide) == ['', 'a']
    assert monoide.representative('b') == ''         # b agit comme le neutre
    assert monoide.product('a', 'a') == ''
    assert monoide.product('b', 'a') == 'a'
    assert monoide.is_commutative()
    assert monoide.idempotents() == ('',)


def test_monoide_groupe_a_trois_elements():
    monoide = _z3()
    assert list(monoide) == ['', 'b', 'bb']
    assert monoide.product('b', 'bb') == ''
    assert monoide.product('bb', 'bb') == 'b'
    assert monoide.representative('bbbb') == 'b'
    assert monoide.is_commutative()
    assert monoide.idempotents() == ('',)


def test_monoide_du_langage_ab_a_la_main():
    """Cinq éléments : 1, a, b, ab et un zéro absorbant (représenté par aa)."""
    monoide = _mot_ab_seul()
    assert list(monoide) == ['', 'a', 'b', 'aa', 'ab']
    assert monoide.product('a', 'b') == 'ab'
    assert monoide.product('b', 'a') == 'aa'
    assert all(monoide.product('aa', w) == 'aa' == monoide.product(w, 'aa')
               for w in monoide)
    assert not monoide.is_commutative()
    assert monoide.idempotents() == ('', 'aa')


@pytest.mark.parametrize('fabrique', MONOIDES)
def test_monoide_est_un_monoide(fabrique):
    monoide = fabrique()
    table = monoide.multiplication_table()
    elements = list(monoide)
    assert all(table[('', x)] == x == table[(x, '')] for x in elements)
    assert all(v in elements for v in table.values())
    for x, y, z in itertools.product(elements, repeat=3):
        assert table[(table[(x, y)], z)] == table[(x, table[(y, z)])]


@pytest.mark.parametrize('fabrique', MONOIDES)
def test_image_d_un_produit_est_la_composition(fabrique):
    monoide = fabrique()
    etats = monoide.states
    for u, v in itertools.product(MOTS[:31], repeat=2):      # mots <= 4
        f, g = monoide.image(u), monoide.image(v)
        compose = tuple(g[etats.index(f[i])] for i in range(len(etats)))
        assert monoide.image(u + v) == compose


@pytest.mark.parametrize('fabrique', MONOIDES)
def test_representants_sont_les_plus_petits_mots(fabrique):
    monoide = fabrique()
    for mot in MOTS:
        memes = (m for m in MOTS if monoide.image(m) == monoide.image(mot))
        reference = min(memes, key=lambda m: (len(m), m))
        assert monoide.representative(mot) == reference, mot


def test_monoide_erreurs():
    with pytest.raises(ValueError, match='Transition manquante'):
        TransitionMonoid(['p'], AB, {'p': {'a': 'p'}})
    with pytest.raises(ValueError, match="pas un état"):
        TransitionMonoid(['p'], AB, {'p': {'a': 'p', 'b': 'zzz'}})
    with pytest.raises(ValueError, match='alphabet'):
        _z2().image('abc')


def test_monoide_est_immuable():
    monoide = _z2()
    with pytest.raises(AttributeError):
        monoide.states = ()
    with pytest.raises(TypeError):
        monoide.elements['x'] = ('p', 'i')


def test_monoide_cas_limites():
    petit = TransitionMonoid(['p'], AB, {'p': {'a': 'p', 'b': 'p'}})
    assert list(petit) == ['']
    assert list(TransitionMonoid(['p', 'q'], [], {'p': {}, 'q': {}})) == ['']


# ---------------------------------------------------------------------------
# transition_monoid et syntactic_monoid de l'automate (n°62)
# ---------------------------------------------------------------------------

def test_transition_monoid_fin_par_a():
    monoide = _fin_par_a().transition_monoid()
    assert isinstance(monoide, TransitionMonoid)
    assert dict(monoide.elements) == {
        '': ('q0', 'q1'), 'a': ('q1', 'q1'), 'b': ('q0', 'q0')}


def test_transition_monoid_d_un_automate_non_minimal():
    """3 états q0, q1, q3 : le monoïde de transition a 6 éléments
    (calculés à la main), alors que le monoïde syntaxique n'en a que 3."""
    sans_inaccessible = ExtendedDFA(
        states={'q0', 'q1', 'q3'}, input_symbols=AB,
        transitions={'q0': {'a': 'q1', 'b': 'q0'},
                     'q1': {'a': 'q3', 'b': 'q0'},
                     'q3': {'a': 'q1', 'b': 'q0'}},
        initial_state='q0', final_states={'q1', 'q3'})
    assert list(sans_inaccessible.transition_monoid()) == [
        '', 'a', 'b', 'aa', 'ba', 'baa']
    assert list(sans_inaccessible.syntactic_monoid()) == ['', 'a', 'b']


def test_transition_monoid_complete_l_automate():
    monoide = _un_seul_mot_ab().transition_monoid()
    assert len(monoide.states) == 4                   # q0, q1, q2 et le puits
    assert list(monoide) == ['', 'a', 'b', 'aa', 'ab']


def test_syntactic_monoid_a_la_main():
    assert list(_fin_par_a().syntactic_monoid()) == ['', 'a', 'b']
    assert list(_nombre_pair_de_a().syntactic_monoid()) == ['', 'a']
    assert list(_multiple_de_trois_b().syntactic_monoid()) == ['', 'b', 'bb']
    assert list(_un_seul_mot_ab().syntactic_monoid()) == [
        '', 'a', 'b', 'aa', 'ab']
    assert list(_langage_vide().syntactic_monoid()) == ['']


def test_syntactic_monoid_ne_depend_que_du_langage():
    """Deux automates du même langage ont la même table de multiplication."""
    simple = _fin_par_a().syntactic_monoid()
    redondant = _redondant_avec_inaccessible().syntactic_monoid()
    assert list(simple) == list(redondant)
    assert simple.multiplication_table() == redondant.multiplication_table()


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_syntactic_monoid_definition_de_la_congruence_syntaxique(fabrique):
    """u et v ont la même image si et seulement si aucun contexte (x, y) ne
    les distingue. Un contexte distinguant est plus court que le nombre
    d'états de l'automate minimal : on essaie tous ceux de cette taille."""
    automate = fabrique()
    monoide = automate.syntactic_monoid()
    taille = len(automate.complete().minimize().states)
    contextes = [m for m in MOTS if len(m) <= taille]
    lus = [m for m in MOTS if len(m) <= 3]
    for u, v in itertools.combinations(lus, 2):
        indistinguables = all(
            automate.accepts_input(x + u + y)
            == automate.accepts_input(x + v + y)
            for x in contextes for y in contextes)
        memes = monoide.representative(u) == monoide.representative(v)
        assert memes == indistinguables, (u, v)


@pytest.mark.parametrize('fabrique', AUTOMATES)
def test_les_monoides_de_l_automate_sont_des_monoides(fabrique):
    for monoide in (fabrique().transition_monoid(),
                    fabrique().syntactic_monoid()):
        table = monoide.multiplication_table()
        assert all(table[('', x)] == x == table[(x, '')] for x in monoide)


def test_monoides_ne_modifient_pas_l_automate():
    automate = _un_seul_mot_ab()
    avant = (automate.states, automate.final_states,
             {e: dict(t) for e, t in automate.transitions.items()})
    automate.transition_monoid()
    automate.syntactic_monoid()
    assert (automate.states, automate.final_states,
            {e: dict(t) for e, t in automate.transitions.items()}) == avant
