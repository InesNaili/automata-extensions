"""Exemple 4 : grammaires régulières et arbres de dérivation.

Lancer depuis la racine du projet :  python examples\\04_grammaires.py
"""

from automata_extensions.fa import ExtendedDFA
from automata_extensions.grammar import RegularGrammar

print('== Une grammaire linéaire à droite : le langage a*b ==')
g = RegularGrammar(
    non_terminals={'S', 'A'},
    terminals={'a', 'b'},
    productions={('S', 'a', 'S'), ('S', 'b', 'A'), ('A', '', None)},
    start_symbol='S',
)
print(g.to_text())
for mot in ['b', 'aab', 'ba', '']:
    print(f'  {mot!r:6} engendré : {g.generates(mot)}')

print('\n== Dérivation et arbre ==')
print('  dérivation de « aab » :', ' => '.join(g.derive('aab')))
print()
print(g.parse('aab'))
arbre = g.parse('aab')
print(f'  mot lu aux feuilles : {arbre.word!r}')
print(f'  taille : {arbre.size} nœuds, hauteur : {arbre.height}')

print('\n== Grammaire ambiguë ==')
ambigue = RegularGrammar(
    non_terminals={'S', 'A'}, terminals={'a'},
    productions={('S', 'a', 'S'), ('S', 'a', 'A'),
                 ('A', 'a', 'A'), ('A', '', None)},
    start_symbol='S',
)
for n in range(1, 6):
    print(f'  a^{n} : {ambigue.count_derivations("a" * n)} arbre(s)')

print('\n== De la grammaire à l\'automate, et retour ==')
nfa = g.to_nfa()
print('  automate : états', sorted(map(str, nfa.states)),
      '| finals', sorted(map(str, nfa.final_states)))
print('  « aab » accepté par l\'automate :', nfa.accepts_input('aab'))

dfa = ExtendedDFA(
    states={'q0', 'q1'}, input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q1', 'b': 'q0'}, 'q1': {'a': 'q1', 'b': 'q0'}},
    initial_state='q0', final_states={'q1'},
)
print('\n  grammaire de l\'automate « se termine par a » :')
print('  ' + dfa.to_grammar().to_text().replace('\n', '\n  '))
