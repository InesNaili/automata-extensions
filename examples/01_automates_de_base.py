"""Exemple 1 : les automates déterministes et leurs algorithmes de base.

Lancer depuis la racine du projet :  python examples\\01_automates_de_base.py
"""

from automata_extensions.fa import ExtendedDFA

# Mots sur {a, b} qui se terminent par « a », avec un état inutile q2
# (inaccessible) pour montrer l'émondage.
automate = ExtendedDFA(
    states={'q0', 'q1', 'q2'},
    input_symbols={'a', 'b'},
    transitions={
        'q0': {'a': 'q1', 'b': 'q0'},
        'q1': {'a': 'q1', 'b': 'q0'},
        'q2': {'a': 'q1', 'b': 'q2'},
    },
    initial_state='q0',
    final_states={'q1'},
)

print('== Reconnaissance d\'un mot ==')
for mot in ['', 'a', 'ba', 'ab', 'abba']:
    print(f'  {mot!r:8} accepté : {automate.accepte(mot)}')
print('  trace de « bba » :', automate.trace('bba'))
print('  run   de « bba » :', automate.run('bba'))

print('\n== Parcours ==')
print('  profondeur :', automate.dfs())
print('  largeur    :', automate.bfs())
print('  par niveaux:', automate.bfs_levels())

print('\n== Accessibilité ==')
print('  accessibles   :', sorted(automate.accessible_states()))
print('  coaccessibles :', sorted(automate.coaccessible_states()))
print('  utiles        :', sorted(automate.useful_states()))
print('  émondé ?      :', automate.is_trim())

emonde = automate.trim()
print('  après trim    :', sorted(emonde.states),
      '| émondé ?', emonde.is_trim())

print('\n== Complétion, complément, miroir ==')
print('  complet ?', automate.is_complete())
complement = automate.complement()
print('  « ba » dans le complément :', complement.accepte('ba'))
print('  « ab » dans le complément :', complement.accepte('ab'))
miroir = automate.reverse()
print('  le miroir est un', type(miroir).__name__)

print('\n== Propriétés du langage ==')
print('  vide ?   ', automate.is_empty())
print('  fini ?   ', automate.is_finite())
print('  infini ? ', automate.is_infinite())
print('  universel ?', automate.is_universal())
print('  cycle ?  ', automate.has_cycle())

print('\n== Minimisation ==')
print('  minimal ?', automate.is_minimal())
minimal = automate.minimize()
print('  états du minimal :', len(minimal.states))
print('  même langage ?   ', automate.language_equals(minimal))
