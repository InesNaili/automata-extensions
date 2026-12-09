"""Exemple 2 : opérations et comparaisons de langages.

Lancer depuis la racine du projet :
    python examples\\02_operations_sur_les_langages.py
"""

from automata_extensions.fa import ExtendedDFA

# Nombre pair de « a »
pair_de_a = ExtendedDFA(
    states={'p0', 'p1'}, input_symbols={'a', 'b'},
    transitions={'p0': {'a': 'p1', 'b': 'p0'}, 'p1': {'a': 'p0', 'b': 'p1'}},
    initial_state='p0', final_states={'p0'},
)
# Mots qui se terminent par « b »
fini_par_b = ExtendedDFA(
    states={'q0', 'q1'}, input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q0', 'b': 'q1'}, 'q1': {'a': 'q0', 'b': 'q1'}},
    initial_state='q0', final_states={'q1'},
)

mots = ['', 'a', 'b', 'aa', 'ab', 'aab', 'abab']

print('== Opérations ==')
operations = {
    'union': pair_de_a.union(fini_par_b),
    'intersection': pair_de_a.intersection(fini_par_b),
    'différence': pair_de_a.difference(fini_par_b),
}
for nom, resultat in operations.items():
    acceptes = [m for m in mots if resultat.accepte(m)]
    print(f'  {nom:13}: {acceptes}')

print('\n== Produit cartésien avec une condition libre ==')
# Exactement un des deux langages (différence symétrique)
exclusif = pair_de_a.product(fini_par_b, lambda x, y: x != y)
print('  différence symétrique :', [m for m in mots if exclusif.accepte(m)])

print('\n== Comparaisons ==')
print('  pair_de_a ⊆ fini_par_b ?  ', pair_de_a.language_subset(fini_par_b))
print('  égaux ?                   ', pair_de_a.language_equals(fini_par_b))
print('  disjoints ?               ', pair_de_a.language_disjoint(fini_par_b))
print('  isomorphes ?              ', pair_de_a.is_isomorphic(fini_par_b))
mot = pair_de_a.distinguishing_word(fini_par_b)
print(f'  un mot qui les sépare : {mot!r}')

print('\n== Loi de De Morgan, vérifiée par les automates ==')
gauche = pair_de_a.union(fini_par_b).complement()
droite = pair_de_a.complement().intersection(fini_par_b.complement())
print('  comp(A ∪ B) = comp(A) ∩ comp(B) ?', gauche.language_equals(droite))

print('\n== Quotients ==')
print('  quotient à gauche par « a » accepte « a » ?',
      pair_de_a.quotient_gauche('a').accepte('a'))
print('  quotient à droite par « b » accepte « a » ?',
      fini_par_b.quotient_droit('b').accepte('a'))
