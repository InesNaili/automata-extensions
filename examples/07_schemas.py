"""Génère les schémas d'automates utilisés dans le README et le rapport.

Les images sont écrites dans `docs\\images` (SVG, lisible dans un navigateur
et affiché par le README). Graphviz (le programme `dot`) est nécessaire.

Lancer depuis la racine du projet :  python examples\\07_schemas.py
"""

import shutil
from pathlib import Path

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import RegularGrammar

if shutil.which('dot') is None:
    raise SystemExit(
        'Graphviz est absent : le programme `dot` est introuvable.')

IMAGES = Path(__file__).resolve().parent.parent / 'docs' / 'images'
IMAGES.mkdir(parents=True, exist_ok=True)

# 1. Un automate déterministe : « se termine par a »
fini_par_a = ExtendedDFA(
    states={'q0', 'q1'}, input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q1', 'b': 'q0'}, 'q1': {'a': 'q1', 'b': 'q0'}},
    initial_state='q0', final_states={'q1'},
)
fini_par_a.export_svg(IMAGES / 'dfa_fini_par_a.svg')

# 2. Un automate non déterministe avec ε : construction de Thompson
thompson = ExtendedNFA.from_regex_thompson(
    '(a|b)*abb', input_symbols={'a', 'b'})
thompson.export_svg(IMAGES / 'nfa_thompson_abb.svg')

# 3. Le même langage, déterminisé puis minimisé
minimal = thompson.determinize().minimize()
minimal.export_svg(IMAGES / 'dfa_minimal_abb.svg')

# 4. Un automate non minimal et son automate résiduel
pair_de_a = ExtendedDFA(
    states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'},
    transitions={
        'q0': {'a': 'q1', 'b': 'q2'}, 'q1': {'a': 'q0', 'b': 'q3'},
        'q2': {'a': 'q3', 'b': 'q0'}, 'q3': {'a': 'q2', 'b': 'q1'},
    },
    initial_state='q0', final_states={'q0', 'q2'},
)
pair_de_a.export_svg(IMAGES / 'dfa_pair_de_a_non_minimal.svg')
residuel = pair_de_a.residual_automaton()
residuel.export_svg(IMAGES / 'dfa_pair_de_a_residuel.svg')

# 5. Un arbre de dérivation
grammaire = RegularGrammar(
    non_terminals={'S', 'A'}, terminals={'a', 'b'},
    productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
    start_symbol='S',
)
grammaire.parse('aab').export_svg(IMAGES / 'arbre_derivation_aab.svg')

for fichier in sorted(IMAGES.glob('*.svg')):
    print(f'  {fichier.name:38} {fichier.stat().st_size:6} octets')
print('Dossier :', IMAGES)
