"""Tests de l'export des automates : DOT, TikZ, SVG et PDF."""

import shutil

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA

DOT_DISPONIBLE = shutil.which('dot') is not None


def _dfa_exemple():
    """q0 -a,b-> q1 ; q1 -a-> q1 ; q1 -b-> q0. Final : q1."""
    return ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q1'},
            'q1': {'a': 'q1', 'b': 'q0'},
        },
        initial_state='q0',
        final_states={'q1'},
    )


def _nfa_exemple():
    """q0 -a,ε-> q1 ; q0 -a-> q2 ; q1 -b-> q2. Final : q2."""
    return ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': {'q1', 'q2'}, '': {'q1'}},
            'q1': {'b': {'q2'}},
            'q2': {},
        },
        initial_state='q0',
        final_states={'q2'},
    )


def _nfa(transitions, initial, finals, alphabet):
    etats = set(transitions)
    for par_lettre in transitions.values():
        for cibles in par_lettre.values():
            etats |= set(cibles)
    return ExtendedNFA(
        states=etats,
        input_symbols=alphabet,
        transitions={e: transitions.get(e, {}) for e in etats},
        initial_state=initial,
        final_states=finals,
    )


# ---------------------------------------------------------------------------
# to_dot
# ---------------------------------------------------------------------------

def test_to_dot_deterministe_a_la_main():
    assert _dfa_exemple().to_dot() == (
        'digraph automate {\n'
        '    rankdir=LR;\n'
        '    debut [shape=point];\n'
        '    n0 [label="q0", shape=circle];\n'
        '    n1 [label="q1", shape=doublecircle];\n'
        '    debut -> n0;\n'
        '    n0 -> n1 [label="a,b"];\n'
        '    n1 -> n0 [label="b"];\n'
        '    n1 -> n1 [label="a"];\n'
        '}\n'
    )


def test_to_dot_non_deterministe_avec_epsilon_a_la_main():
    assert _nfa_exemple().to_dot() == (
        'digraph automate {\n'
        '    rankdir=LR;\n'
        '    debut [shape=point];\n'
        '    n0 [label="q0", shape=circle];\n'
        '    n1 [label="q1", shape=circle];\n'
        '    n2 [label="q2", shape=doublecircle];\n'
        '    debut -> n0;\n'
        '    n0 -> n1 [label="a,ε"];\n'
        '    n0 -> n2 [label="a"];\n'
        '    n1 -> n2 [label="b"];\n'
        '}\n'
    )


def test_to_dot_etat_initial_et_final_et_sans_transition():
    automate = _nfa({'q0': {}}, 'q0', {'q0'}, {'a'})
    assert automate.to_dot() == (
        'digraph automate {\n'
        '    rankdir=LR;\n'
        '    debut [shape=point];\n'
        '    n0 [label="q0", shape=doublecircle];\n'
        '    debut -> n0;\n'
        '}\n'
    )


def test_to_dot_ordre_naturel_des_etats():
    automate = _nfa({'q2': {'a': {'q10'}}}, 'q2', {'q10'}, {'a'})
    dot = automate.to_dot()
    assert 'n0 [label="q2"' in dot and 'n1 [label="q10"' in dot
    assert 'n0 -> n1 [label="a"];' in dot


def test_to_dot_echappe_guillemets_et_antislash():
    automate = _nfa({'a"b': {'x': {'c\\d'}}}, 'a"b', {'c\\d'}, {'x'})
    dot = automate.to_dot()
    assert 'n0 [label="a\\"b", shape=circle];' in dot
    assert 'n1 [label="c\\\\d", shape=doublecircle];' in dot


def test_to_dot_etats_ensembles_ecrits_dans_l_ordre():
    """Après une déterminisation, les états sont des frozenset."""
    plein, vide = frozenset({'q1', 'q0'}), frozenset()
    automate = ExtendedDFA(
        states={plein, vide},
        input_symbols={'a'},
        transitions={plein: {'a': plein}, vide: {'a': vide}},
        initial_state=plein,
        final_states={plein},
    )
    dot = automate.to_dot()
    assert 'n0 [label="{q0, q1}", shape=doublecircle];' in dot
    assert 'n1 [label="{}", shape=circle];' in dot


def test_to_dot_ne_depend_pas_de_l_ordre_de_construction():
    direct = _nfa({'q0': {'a': {'q1', 'q2'}}, 'q1': {'b': {'q0'}}},
                  'q0', {'q2'}, {'a', 'b'})
    inverse = _nfa({'q1': {'b': {'q0'}}, 'q0': {'a': {'q2', 'q1'}}},
                   'q0', {'q2'}, {'b', 'a'})
    assert direct.to_dot() == inverse.to_dot()


def test_to_dot_ne_modifie_pas_l_automate():
    automate = _nfa_exemple()
    avant = (automate.states, automate.final_states, automate.initial_state)
    premier = automate.to_dot()
    assert automate.to_dot() == premier
    assert avant == (automate.states, automate.final_states,
                     automate.initial_state)
    assert isinstance(premier, str)


# ---------------------------------------------------------------------------
# to_tikz
# ---------------------------------------------------------------------------

def test_to_tikz_deterministe_a_la_main():
    assert _dfa_exemple().to_tikz() == (
        "\\begin{tikzpicture}[->, >=stealth', auto, initial text=]\n"
        '  \\node[state, initial] (n0) at (0, 0) {q0};\n'
        '  \\node[state, accepting] (n1) at (3, 0) {q1};\n'
        '  \\path\n'
        '    (n0) edge[bend left] node {a,b} (n1)\n'
        '    (n1) edge[bend left] node {b} (n0)\n'
        '    (n1) edge[loop above] node {a} (n1);\n'
        '\\end{tikzpicture}\n'
    )


def test_to_tikz_non_deterministe_avec_epsilon_a_la_main():
    assert _nfa_exemple().to_tikz() == (
        "\\begin{tikzpicture}[->, >=stealth', auto, initial text=]\n"
        '  \\node[state, initial] (n0) at (0, 0) {q0};\n'
        '  \\node[state] (n1) at (3, 0) {q1};\n'
        '  \\node[state, accepting] (n2) at (0, -2.5) {q2};\n'
        '  \\path\n'
        '    (n0) edge node {a,$\\varepsilon$} (n1)\n'
        '    (n0) edge node {a} (n2)\n'
        '    (n1) edge node {b} (n2);\n'
        '\\end{tikzpicture}\n'
    )


def test_to_tikz_grille_de_cinq_etats():
    automate = _nfa({f'q{i}': {'a': {f'q{i + 1}'}} for i in range(4)},
                    'q0', {'q4'}, {'a'})
    tikz = automate.to_tikz()
    assert '(n0) at (0, 0)' in tikz and '(n2) at (6, 0)' in tikz
    assert '(n3) at (0, -2.5)' in tikz and '(n4) at (3, -2.5)' in tikz


def test_to_tikz_sans_transition_pas_de_path():
    tikz = _nfa({'q0': {}}, 'q0', {'q0'}, {'a'}).to_tikz()
    assert '\\path' not in tikz
    assert '\\node[state, initial, accepting] (n0) at (0, 0) {q0};' in tikz


def test_to_tikz_echappe_les_caracteres_speciaux():
    automate = _nfa({'a&b': {'x': {'q_0'}}}, 'a&b', {'q_0'}, {'x'})
    tikz = automate.to_tikz()
    assert '{a\\&b};' in tikz and '{q\\_0};' in tikz


def test_to_tikz_complet_est_un_document_compilable():
    automate = _dfa_exemple()
    complet = automate.to_tikz(complet=True)
    entete = '\\documentclass[tikz, border=5pt]{standalone}\n'
    assert complet.startswith(entete)
    assert '\\usetikzlibrary{automata}' in complet
    assert automate.to_tikz() in complet
    assert complet.endswith('\\end{document}\n')


# ---------------------------------------------------------------------------
# Fichiers
# ---------------------------------------------------------------------------

def test_export_dot_ecrit_le_fichier(tmp_path):
    automate = _nfa_exemple()
    fichier = tmp_path / 'automate.dot'
    automate.export_dot(fichier)
    assert fichier.read_text(encoding='utf-8') == automate.to_dot()


def test_export_tikz_ecrit_le_fichier(tmp_path):
    automate = _nfa_exemple()
    simple, complet = tmp_path / 'a.tex', tmp_path / 'b.tex'
    automate.export_tikz(str(simple))                # chemin en str
    automate.export_tikz(complet, complet=True)      # chemin en Path
    assert simple.read_text(encoding='utf-8') == automate.to_tikz()
    assert complet.read_text(encoding='utf-8') == automate.to_tikz(True)


@pytest.mark.skipif(not DOT_DISPONIBLE, reason='Graphviz (dot) absent')
def test_export_svg(tmp_path):
    fichier = tmp_path / 'automate.svg'
    _nfa_exemple().export_svg(fichier)
    contenu = fichier.read_text(encoding='utf-8')
    assert '<svg' in contenu and 'q2' in contenu


@pytest.mark.skipif(not DOT_DISPONIBLE, reason='Graphviz (dot) absent')
def test_export_pdf(tmp_path):
    fichier = tmp_path / 'automate.pdf'
    _dfa_exemple().export_pdf(fichier)
    assert fichier.read_bytes().startswith(b'%PDF')


def test_export_svg_et_pdf_sans_graphviz(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, 'which', lambda nom: None)
    with pytest.raises(RuntimeError, match='Graphviz'):
        _dfa_exemple().export_svg(tmp_path / 'a.svg')
    with pytest.raises(RuntimeError, match='Graphviz'):
        _dfa_exemple().export_pdf(tmp_path / 'a.pdf')
    assert not (tmp_path / 'a.svg').exists()
