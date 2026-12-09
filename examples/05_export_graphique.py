"""Exemple 5 : export DOT, SVG, PDF et TikZ.

Les fichiers sont écrits dans le dossier `examples\\sorties`.
Graphviz (le programme `dot`) est nécessaire pour le SVG et le PDF.

Lancer depuis la racine du projet :  python examples\\05_export_graphique.py
"""

import shutil
from pathlib import Path

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import RegularGrammar

SORTIES = Path(__file__).parent / 'sorties'
SORTIES.mkdir(exist_ok=True)

automate = ExtendedDFA(
    states={'q0', 'q1'}, input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q1', 'b': 'q0'}, 'q1': {'a': 'q1', 'b': 'q0'}},
    initial_state='q0', final_states={'q1'},
)
nfa = ExtendedNFA.from_regex_thompson('(a|b)*abb', input_symbols={'a', 'b'})
grammaire = RegularGrammar(
    non_terminals={'S', 'A'}, terminals={'a', 'b'},
    productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
    start_symbol='S',
)

print('== Texte DOT ==')
print(automate.to_dot())

print('== Code TikZ (à coller dans un document LaTeX) ==')
print(automate.to_tikz())

automate.export_dot(SORTIES / 'fini_par_a.dot')
(SORTIES / 'fini_par_a.tex').write_text(automate.to_tikz(), encoding='utf-8')
grammaire.parse('aab').export_dot(SORTIES / 'arbre_aab.dot')
print('Fichiers texte écrits (.dot et .tex).')

if shutil.which('dot'):
    automate.export_svg(SORTIES / 'fini_par_a.svg')
    automate.export_pdf(SORTIES / 'fini_par_a.pdf')
    nfa.export_svg(SORTIES / 'thompson_abb.svg')
    grammaire.parse('aab').export_svg(SORTIES / 'arbre_aab.svg')
    grammaire.parse('aab').export_pdf(SORTIES / 'arbre_aab.pdf')
    print('Images écrites (.svg et .pdf).')
else:
    print('Graphviz est absent : les SVG et PDF ne sont pas écrits.')

print('Dossier :', SORTIES.resolve())
