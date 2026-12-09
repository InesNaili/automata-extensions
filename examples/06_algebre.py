"""Exemple 6 : classes de Myhill-Nerode, monoïde syntaxique, morphismes.

Lancer depuis la racine du projet :  python examples\\06_algebre.py
"""

from automata_extensions.fa import ExtendedDFA

# Mots sur {a, b} avec un nombre pair de « a » (automate volontairement
# non minimal : q0 et q2 jouent le même rôle, q1 et q3 aussi).
automate = ExtendedDFA(
    states={'q0', 'q1', 'q2', 'q3'},
    input_symbols={'a', 'b'},
    transitions={
        'q0': {'a': 'q1', 'b': 'q2'},
        'q1': {'a': 'q0', 'b': 'q3'},
        'q2': {'a': 'q3', 'b': 'q0'},
        'q3': {'a': 'q2', 'b': 'q1'},
    },
    initial_state='q0',
    final_states={'q0', 'q2'},
)

print('== Classes d\'équivalence des états ==')
classes = automate.equivalence_classes()
print('  ', sorted(sorted(c) for c in classes))
print('  minimal ?', automate.is_minimal())

print('\n== Classes de Myhill-Nerode du langage ==')
for mot, quotient in automate.myhill_nerode_classes().items():
    accepte = quotient.accepte('a')
    print(f'  classe de {mot!r:5} -> le quotient accepte « a » : {accepte}')

print('\n== Automate résiduel ==')
residuel = automate.residual_automaton()
print('  états :', sorted(map(str, residuel.states)))
print('  même langage ?', automate.language_equals(residuel))
print('  isomorphe au minimal ?', residuel.is_isomorphic(automate.minimize()))

print('\n== Congruence et quotient ==')
print('  les classes forment une congruence ?',
      automate.is_congruence(classes))
quotient = automate.quotient_automaton(classes)
print('  états du quotient :', len(quotient.states))
print('  projection :', automate.projection(classes))
print('  un morphisme de l\'automate vers lui-même existe ?',
      automate.find_morphism(automate) is not None)

print('\n== Monoïde syntaxique ==')
monoide = automate.syntactic_monoid()
print(' ', monoide)
print('  neutre            :', repr(monoide.identity))
print('  commutatif ?      :', monoide.is_commutative())
print('  idempotents       :', monoide.idempotents())
print('  « a » · « a » est  :', repr(monoide.product('a', 'a')))
