import inspect
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA

d = DFA(
    states={'q0', 'q1'},
    input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q1', 'b': 'q0'}, 'q1': {'a': 'q1', 'b': 'q0'}},
    initial_state='q0',
    final_states={'q1'},
)
g = GNFA.from_dfa(d)

print("signature :", inspect.signature(GNFA.__init__))
print("états :", g.states)
print("initial :", repr(g.initial_state), "| final :", repr(g.final_state))
for origine, par_cible in g.transitions.items():
    print(repr(origine), dict(par_cible))
print("expression :", g.to_regex())
