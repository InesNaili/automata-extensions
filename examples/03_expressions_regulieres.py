"""Exemple 3 : expressions régulières, automates et dérivées.

Lancer depuis la racine du projet :
    python examples\\03_expressions_regulieres.py
"""

from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex.derivees import (
    derivative, derivative_word, matches,
)
from automata_extensions.regex.equations import arden
from automata_extensions.regex.expressions import regex_to_string
from automata_extensions.regex.syntaxe import parse_regex

TEXTE = '(a|b)*abb'
print(f'== Expression : {TEXTE} ==')

print('\n-- Construction de Thompson '
      '(expression -> automate non déterministe) --')
nfa = ExtendedNFA.from_regex_thompson(TEXTE, input_symbols={'a', 'b'})
print('  états      :', len(nfa.states))
print('  avec ε ?   ', nfa.has_epsilon_transitions())
for mot in ['abb', 'aabb', 'abab']:
    print(f'  {mot!r:7} accepté :', nfa.accepts_input(mot))

print('\n-- Suppression des ε, puis déterminisation et minimisation --')
sans_epsilon = nfa.remove_epsilon_transitions()
print('  ε restants :', sans_epsilon.has_epsilon_transitions())
dfa = nfa.determinize()
minimal = dfa.minimize()
print('  états du déterministe :', len(dfa.states))
print('  états du minimal      :', len(minimal.states))
print('  par Brzozowski        :', len(dfa.brzozowski_automaton().states))

print('\n-- Retour à l\'expression --')
print('  par élimination d\'états :', minimal.to_regex())
print('  par le lemme d\'Arden    :', minimal.to_regex_arden())

print('\n-- Dérivées de Brzozowski --')
r = parse_regex(TEXTE)
print('  dérivée par a :', regex_to_string(derivative(r, 'a')))
print('  dérivée par ab :', regex_to_string(derivative_word(r, 'ab')))
print('  « aabb » reconnu ?', matches(r, 'aabb'))
print('  « abab » reconnu ?', matches(r, 'abab'))

print('\n-- Lemme d\'Arden --')
print('  X = aX | b  a pour plus petite solution :',
      regex_to_string(arden(parse_regex('a'), parse_regex('b'))))

print('\n-- Opérations sur les automates non déterministes --')
a = ExtendedNFA.from_regex_thompson('a', input_symbols={'a', 'b'})
b = ExtendedNFA.from_regex_thompson('b', input_symbols={'a', 'b'})
print('  a·b  accepte « ab » ?', a.concatenate(b).accepts_input('ab'))
print('  a*   accepte « aaa » ?', a.star().accepts_input('aaa'))
print('  a ∪ b accepte « b » ?', a.union(b).accepts_input('b'))
