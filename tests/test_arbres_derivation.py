"""Tests des arbres de dérivation, de `derive`, `parse` et `count_derivations`
(n°56)."""

import dataclasses
import itertools
import shutil

import pytest

from automata_extensions.fa import ExtendedNFA
from automata_extensions.grammar import Leaf, Node, ParseTree, RegularGrammar

AB = {'a', 'b'}
MOTS = [''.join(m) for n in range(7)
        for m in itertools.product('ab', repeat=n)]
DOT_DISPONIBLE = shutil.which('dot') is not None


def _a_etoile_b():
    """S -> aS | bA, A -> ε  (langage a*b)."""
    return RegularGrammar(
        non_terminals={'S', 'A'}, terminals=AB,
        productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
        start_symbol='S')


def _a_plus():
    """S -> aS | a  (langage a+)."""
    return RegularGrammar(
        non_terminals={'S'}, terminals={'a'},
        productions={('S', 'a', 'S'), ('S', 'a', None)}, start_symbol='S')


def _ambigue():
    """S -> aS | aA, A -> aA | ε : a^n (n >= 1) a n dérivations."""
    return RegularGrammar(
        non_terminals={'S', 'A'}, terminals={'a'},
        productions={('S', 'a', 'S'), ('S', 'a', 'A'),
                     ('A', 'a', 'A'), ('A', '', None)},
        start_symbol='S')


def _deux_choix():
    """S, T -> aS | aT ; T -> ε : a^n (n >= 1) a 2^(n-1) dérivations."""
    return RegularGrammar(
        non_terminals={'S', 'T'}, terminals={'a'},
        productions={('S', 'a', 'S'), ('S', 'a', 'T'),
                     ('T', 'a', 'S'), ('T', 'a', 'T'), ('T', '', None)},
        start_symbol='S')


def _noms_longs():
    """S0 -> aS1 ; S1 -> bS0 | ε  (langage (ab)*a... écrit en non-terminaux
    de deux caractères)."""
    return RegularGrammar(
        non_terminals={'S0', 'S1'}, terminals=AB,
        productions={('S0', 'a', 'S1'), ('S1', 'b', 'S0'), ('S1', '', None)},
        start_symbol='S0')


def _arbre_ab():
    return _a_etoile_b().parse('ab')


TEXTE_AB = "S\n├── a\n└── S\n    ├── b\n    └── A\n        └── ε\n"


# ---------------------------------------------------------------------------
# Leaf, Node, ParseTree : structure et immutabilité
# ---------------------------------------------------------------------------

def test_les_enfants_sont_normalises_en_tuple():
    noeud = Node('S', [Leaf('a'), Leaf('b')])
    assert noeud.children == (Leaf('a'), Leaf('b'))
    assert isinstance(noeud.children, tuple)


def test_enfant_invalide_refuse():
    with pytest.raises(ValueError):
        Node('S', ('a',))


def test_racine_invalide_refusee():
    with pytest.raises(ValueError):
        ParseTree(Leaf('a'))


def test_les_classes_sont_immuables():
    for objet in (Leaf('a'), Node('S', (Leaf('a'),)), _arbre_ab()):
        with pytest.raises(dataclasses.FrozenInstanceError):
            objet.root = None if isinstance(objet, ParseTree) else None
    with pytest.raises(dataclasses.FrozenInstanceError):
        Leaf('a').symbol = 'b'


def test_egalite_et_hachage_par_valeur():
    assert _arbre_ab() == _arbre_ab()
    assert hash(_arbre_ab()) == hash(_arbre_ab())
    assert len({_arbre_ab(), _arbre_ab()}) == 1
    assert _arbre_ab() != _a_etoile_b().parse('b')


# ---------------------------------------------------------------------------
# Propriétés de l'arbre, calculées à la main
# ---------------------------------------------------------------------------

def test_arbre_de_ab_a_la_main():
    arbre = _arbre_ab()
    assert arbre.root == Node('S', (
        Leaf('a'),
        Node('S', (Leaf('b'), Node('A', (Leaf('ε'),)))),
    ))
    assert arbre.word == 'ab'
    assert arbre.size == 6
    assert arbre.height == 3


def test_arbre_du_mot_vide():
    g = RegularGrammar(non_terminals={'S'}, terminals={'a'},
                       productions={('S', '', None)}, start_symbol='S')
    arbre = g.parse('')
    assert arbre.root == Node('S', (Leaf('ε'),))
    assert arbre.word == ''
    assert (arbre.size, arbre.height) == (2, 1)


def test_arbre_avec_regle_terminale():
    arbre = _a_plus().parse('a')
    assert arbre.root == Node('S', (Leaf('a'),))
    assert arbre.word == 'a'
    assert (arbre.size, arbre.height) == (2, 1)


def test_to_text_exact():
    assert _arbre_ab().to_text() == TEXTE_AB
    assert str(_arbre_ab()) == TEXTE_AB


def test_to_text_arbre_minimal():
    assert _a_plus().parse('a').to_text() == "S\n└── a\n"


def test_to_text_avec_noms_longs():
    texte = _noms_longs().parse('a').to_text()
    assert texte == "S0\n├── a\n└── S1\n    └── ε\n"


def test_to_text_noeud_a_enfants_multiples():
    """Un nœud peut avoir plus de deux enfants : le dessin reste juste."""
    arbre = ParseTree(Node('R', (
        Node('X', (Leaf('a'),)), Leaf('b'), Node('Y', (Leaf('c'),)))))
    assert arbre.to_text() == (
        "R\n├── X\n│   └── a\n├── b\n└── Y\n    └── c\n")
    assert arbre.word == 'abc'
    assert arbre.size == 6
    assert arbre.height == 2


def test_to_dot_exact():
    assert _arbre_ab().to_dot() == (
        'digraph arbre {\n'
        '    ordering=out;\n'
        '    node [shape=circle];\n'
        '    n0 [label="S"];\n'
        '    n1 [label="a", shape=plaintext];\n'
        '    n2 [label="S"];\n'
        '    n3 [label="b", shape=plaintext];\n'
        '    n4 [label="A"];\n'
        '    n5 [label="ε", shape=plaintext];\n'
        '    n0 -> n1;\n'
        '    n0 -> n2;\n'
        '    n2 -> n3;\n'
        '    n2 -> n4;\n'
        '    n4 -> n5;\n'
        '}\n')


def test_to_dot_echappe_les_guillemets():
    arbre = ParseTree(Node('S', (Leaf('"'),)))
    assert 'label="\\""' in arbre.to_dot()


def test_to_dot_est_deterministe():
    assert _arbre_ab().to_dot() == _arbre_ab().to_dot()


# ---------------------------------------------------------------------------
# Exports
# ---------------------------------------------------------------------------

def test_export_dot_ecrit_le_fichier(tmp_path):
    chemin = tmp_path / 'arbre.dot'
    _arbre_ab().export_dot(chemin)
    assert chemin.read_text(encoding='utf-8') == _arbre_ab().to_dot()


@pytest.mark.skipif(not DOT_DISPONIBLE, reason='Graphviz absent')
def test_export_svg_et_pdf(tmp_path):
    svg, pdf = tmp_path / 'arbre.svg', tmp_path / 'arbre.pdf'
    _arbre_ab().export_svg(svg)
    _arbre_ab().export_pdf(pdf)
    assert '<svg' in svg.read_text(encoding='utf-8')
    assert pdf.read_bytes().startswith(b'%PDF')


def test_export_sans_graphviz_leve_runtime_error(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, 'which', lambda _: None)
    with pytest.raises(RuntimeError, match='Graphviz'):
        _arbre_ab().export_svg(tmp_path / 'a.svg')
    with pytest.raises(RuntimeError, match='Graphviz'):
        _arbre_ab().export_pdf(tmp_path / 'a.pdf')
    assert not (tmp_path / 'a.svg').exists()


# ---------------------------------------------------------------------------
# derive / derivation : valeurs calculées à la main
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('grammaire, mot, attendu', [
    (_a_etoile_b, 'b', ['S', 'bA', 'b']),
    (_a_etoile_b, 'ab', ['S', 'aS', 'abA', 'ab']),
    (_a_etoile_b, 'aab', ['S', 'aS', 'aaS', 'aabA', 'aab']),
    (_a_plus, 'a', ['S', 'a']),
    (_a_plus, 'aa', ['S', 'aS', 'aa']),
    (_ambigue, 'aa', ['S', 'aA', 'aaA', 'aa']),
    (_noms_longs, 'a', ['S0', 'a S1', 'a']),
    (_noms_longs, 'aba', ['S0', 'a S1', 'ab S0', 'aba S1', 'aba']),
])
def test_derive_a_la_main(grammaire, mot, attendu):
    assert grammaire().derive(mot) == attendu


def test_derive_mot_vide():
    g = RegularGrammar(non_terminals={'S'}, terminals={'a'},
                       productions={('S', '', None)}, start_symbol='S')
    assert g.derive('') == ['S', 'ε']
    assert g.derivation('') == [('S', '', None)]


def test_derivation_donne_les_regles():
    assert _a_etoile_b().derivation('ab') == [
        ('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)]
    assert _a_plus().derivation('aa') == [('S', 'a', 'S'), ('S', 'a', None)]


@pytest.mark.parametrize('mot', ['', 'a', 'aa', 'ba', 'abb', 'c', 'ab c'])
def test_mot_non_engendre_donne_none(mot):
    g = _a_etoile_b()
    assert not g.generates(mot)
    assert g.derive(mot) is None
    assert g.derivation(mot) is None
    assert g.parse(mot) is None
    assert g.count_derivations(mot) == 0


def test_alias_gauche_et_droite():
    g = _a_etoile_b()
    for mot in ['b', 'aab', 'ba']:
        assert g.leftmost_derivation(mot) == g.derive(mot)
        assert g.rightmost_derivation(mot) == g.derive(mot)


def test_choix_canonique_dans_une_grammaire_ambigue():
    """À terminal égal, la règle terminale passe avant, puis l'ordre
    naturel."""
    g = _a_plus()
    assert g.derivation('a') == [('S', 'a', None)]
    assert _ambigue().derivation('aaa') == [
        ('S', 'a', 'A'), ('A', 'a', 'A'), ('A', 'a', 'A'), ('A', '', None)]


def test_resultats_deterministes():
    for g in (_ambigue(), _deux_choix(), _a_etoile_b()):
        for mot in ['a' * 5, 'aab']:
            assert g.derive(mot) == g.derive(mot)
            assert g.parse(mot) == g.parse(mot)


# ---------------------------------------------------------------------------
# Cohérence : arbre, dérivation, generates, count_derivations
# ---------------------------------------------------------------------------

def _regles_de_l_arbre(arbre):
    """Relit les règles utilisées en descendant l'arbre."""
    regles, noeud = [], arbre.root
    while True:
        gauche = noeud.label
        premier = noeud.children[0]
        if len(noeud.children) == 2:
            suite = noeud.children[1]
            regles.append((gauche, premier.symbol, suite.label))
            noeud = suite
        else:
            terminal = '' if premier.symbol == 'ε' else premier.symbol
            regles.append((gauche, terminal, None))
            return regles


def _toutes_les_derivations(g, mot):
    """Compte indépendant : énumère tous les chemins de règles (sans DP)."""
    def explorer(nt, i):
        total = 0
        for terminal, droite in g.rules_of(nt):
            if terminal == '':
                total += 1 if i == len(mot) else 0
            elif i < len(mot) and mot[i] == terminal:
                if droite is None:
                    total += 1 if i == len(mot) - 1 else 0
                else:
                    total += explorer(droite, i + 1)
        return total
    return explorer(g.start_symbol, 0)


GRAMMAIRES = [_a_etoile_b, _a_plus, _ambigue, _deux_choix, _noms_longs]


@pytest.mark.parametrize('fabrique', GRAMMAIRES)
def test_coherence_sur_tous_les_mots(fabrique):
    g = fabrique()
    alphabet = sorted(g.terminals)
    mots = [''.join(m) for n in range(7)
            for m in itertools.product(alphabet, repeat=n)]
    mots += ['c', 'ac']
    for mot in mots:
        engendre = g.generates(mot)
        arbre = g.parse(mot)
        assert (arbre is not None) == engendre
        assert (g.derive(mot) is not None) == engendre
        assert (g.count_derivations(mot) > 0) == engendre
        assert g.count_derivations(mot) == _toutes_les_derivations(g, mot)
        if engendre:
            assert arbre.word == mot
            regles = _regles_de_l_arbre(arbre)
            assert regles == g.derivation(mot)
            assert set(regles) <= g.productions
            assert arbre.root.label == g.start_symbol
            # le mot de la dérivation s'écrit bien : dernière forme = mot
            assert g.derive(mot)[-1] == (mot or 'ε')
            assert len(g.derive(mot)) == len(regles) + 1


def test_hauteur_et_taille_selon_la_longueur():
    g = _a_etoile_b()
    for n in range(8):
        arbre = g.parse('a' * n + 'b')
        assert arbre.size == 2 * n + 4
        assert arbre.height == n + 2


@pytest.mark.parametrize(
    'texte', ['(a|b)*abb', 'a*b*', '(ab)*', 'a(b|ε)a', 'b+a?'])
def test_grammaires_issues_de_thompson(texte):
    automate = ExtendedNFA.from_regex_thompson(texte, input_symbols=AB)
    g = automate.to_grammar()
    for mot in MOTS:
        arbre = g.parse(mot)
        assert (arbre is not None) == automate.accepts_input(mot)
        if arbre is not None:
            assert arbre.word == mot
            assert set(_regles_de_l_arbre(arbre)) <= g.productions
        assert g.count_derivations(mot) == _toutes_les_derivations(g, mot)


# ---------------------------------------------------------------------------
# count_derivations
# ---------------------------------------------------------------------------

def test_count_derivations_a_la_main():
    g = _ambigue()
    assert g.count_derivations('') == 0
    nombres = [g.count_derivations('a' * n) for n in range(1, 6)]
    assert nombres == [1, 2, 3, 4, 5]
    assert _a_etoile_b().count_derivations('aab') == 1
    assert _a_plus().count_derivations('aaa') == 1


def test_count_derivations_puissances_de_deux():
    g = _deux_choix()
    nombres = [g.count_derivations('a' * n) for n in range(1, 8)]
    assert nombres == [1, 2, 4, 8, 16, 32, 64]
    assert g.count_derivations('a' * 60) == 2 ** 59


def test_count_derivations_detecte_l_ambiguite():
    assert max(_a_etoile_b().count_derivations(m) for m in MOTS) == 1
    mots = ['a' * n for n in range(1, 5)]
    assert max(_ambigue().count_derivations(m) for m in mots) > 1


# ---------------------------------------------------------------------------
# Mots longs : parcours itératifs, pas de dépassement de pile
# ---------------------------------------------------------------------------

def test_mot_long_sans_depassement_de_pile():
    n = 3000
    mot = 'a' * n + 'b'
    g = _a_etoile_b()
    arbre = g.parse(mot)
    assert arbre.word == mot
    assert arbre.size == 2 * n + 4
    assert arbre.height == n + 2
    assert len(arbre.to_text().splitlines()) == 2 * n + 4
    assert arbre.to_dot().count('->') == 2 * n + 3
    assert len(g.derive(mot)) == n + 3
    assert g.count_derivations(mot) == 1


# ---------------------------------------------------------------------------
# Non-modification
# ---------------------------------------------------------------------------

def test_la_grammaire_n_est_pas_modifiee():
    g = _ambigue()
    avant = (g.non_terminals, g.terminals, g.productions, g.start_symbol)
    g.parse('aaa')
    g.derive('aaa')
    g.count_derivations('aaa')
    apres = (g.non_terminals, g.terminals, g.productions, g.start_symbol)
    assert apres == avant
