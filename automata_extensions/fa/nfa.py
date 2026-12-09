"""Automate fini non déterministe étendu."""
from typing import Dict, FrozenSet, Hashable, Iterable, Optional, Tuple

from automata.fa.nfa import NFA

from .base import ExtendedFA

from automata.fa.dfa import DFA

from ..regex.syntaxe import parse_regex, regex_symbols, thompson


class ExtendedNFA(ExtendedFA, NFA):
    """Automate fini non déterministe avec les méthodes d'extension."""

    def _successors(self, state: Hashable) -> FrozenSet[Hashable]:
        """Renvoie les états atteignables en une transition depuis `state`.

        Dans un automate non déterministe, chaque valeur de
        `transitions[state]` est un ensemble d'états. La clé '' correspond
        à une transition epsilon : elle compte comme n'importe quelle
        autre transition.
        """
        # .get : un état sans transition sortante peut ne pas figurer
        # dans le dictionnaire
        transitions_sortantes = self.transitions.get(state, {})
        cibles = set()
        for ensemble in transitions_sortantes.values():
            cibles |= ensemble
        return frozenset(cibles)

    def _aretes_etiquetees(
        self
    ) -> Dict[Tuple[Hashable, Hashable], FrozenSet[str]]:
        """Renvoie les arêtes du dessin : {(origine, cible): lettres}.

        Une seule entrée par couple d'états reliés, avec toutes les lettres
        de leurs transitions (la lettre vide '' désigne epsilon). Utilisée
        par `ExportMixin`.

        Complexité : O(|E|).
        """
        aretes = {}
        for origine, par_lettre in self.transitions.items():
            for lettre, cibles in par_lettre.items():
                for cible in cibles:
                    aretes.setdefault((origine, cible), set()).add(lettre)
        return {couple: frozenset(l) for couple, l in aretes.items()}

    def epsilon_closure_set(
        self, states: Iterable[Hashable]
    ) -> FrozenSet[Hashable]:
        """Calcule l'ε-fermeture d'un ensemble d'états.

        L'ε-fermeture est l'ensemble des états atteignables depuis les
        états donnés en suivant uniquement des transitions epsilon (clé
        ''). Les états de départ en font partie (chemin de longueur nulle).

        Paramètres
        ----------
        states : iterable
            Les états de départ. Chacun doit appartenir à l'automate,
            sinon on lève une ValueError.

        Retourne
        --------
        frozenset
            L'ε-fermeture des états donnés.

        Complexité
        ----------
        O(|Q| + |E|) : parcours des transitions epsilon.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        departs = list(states)
        for etat in departs:
            if etat not in self.states:
                raise ValueError(
                    f"L'état {etat!r} n'existe pas dans l'automate.")
        fermeture = set()
        pile = departs
        while pile:
            etat = pile.pop()
            if etat not in fermeture:
                fermeture.add(etat)
                cibles = self.transitions.get(etat, {}).get('', frozenset())
                pile.extend(cibles)
        return frozenset(fermeture)

    def epsilon_closure(self, state: Hashable) -> FrozenSet[Hashable]:
        """Calcule l'ε-fermeture d'un état.

        Paramètres
        ----------
        state : Hashable
            L'état de départ. Il doit appartenir à l'automate, sinon on
            lève une ValueError.

        Retourne
        --------
        frozenset
            Les états atteignables depuis `state` par des transitions
            epsilon seulement, `state` compris.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.epsilon_closure_set([state])

    def is_deterministic(self) -> bool:
        """Teste si l'automate est déterministe.

        Un automate est déterministe s'il n'a aucune transition epsilon et
        si, pour chaque état et chaque lettre, il y a au plus un état
        d'arrivée. Un automate incomplet peut être déterministe.

        Retourne
        --------
        bool
            True si l'automate est déterministe.

        Complexité
        ----------
        O(|E|) : on parcourt chaque transition une fois.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        for transitions_sortantes in self.transitions.values():
            for lettre, cibles in transitions_sortantes.items():
                if lettre == '' and cibles:
                    return False
                if len(cibles) > 1:
                    return False
        return True

    def _read_letter(
        self, actifs: FrozenSet[Hashable], lettre: str
    ) -> FrozenSet[Hashable]:
        """Renvoie les états actifs après lecture de `lettre`.

        On suit la transition par `lettre` depuis chaque état actif, puis
        on prend l'ε-fermeture du résultat.
        """
        cibles = set()
        for etat in actifs:
            cibles |= self.transitions.get(etat, {}).get(lettre, frozenset())
        return self.epsilon_closure_set(cibles)

    def trace(self, mot: str) -> Tuple[FrozenSet[Hashable], ...]:
        """Renvoie les ensembles d'états actifs en lisant `mot`.

        Le premier ensemble est l'ε-fermeture de l'état initial, puis on
        ajoute l'ensemble des états actifs après chaque lettre. Si plus
        aucun état n'est actif, la trace s'arrête : sa longueur est alors
        inférieure à len(mot) + 1.

        Paramètres
        ----------
        mot : str
            Le mot à lire. Chaque lettre doit être dans l'alphabet, sinon
            on lève une ValueError (même si le mot bloque avant).

        Retourne
        --------
        tuple
            Les ensembles d'états actifs (des frozenset), de l'état
            initial jusqu'à la fin de la lecture ou au blocage.

        Complexité
        ----------
        O(|mot| * (|Q| + |E|)) : à chaque lettre, on parcourt au plus
        tous les états et toutes les transitions.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        for lettre in mot:
            if lettre not in self.input_symbols:
                raise ValueError(
                    f"La lettre {lettre!r} n'est pas dans l'alphabet."
                )
        actifs = self.epsilon_closure(self.initial_state)
        parcours = [actifs]
        for lettre in mot:
            actifs = self._read_letter(actifs, lettre)
            if not actifs:
                break
            parcours.append(actifs)
        return tuple(parcours)

    def accepte(self, mot: str) -> bool:
        """Teste si l'automate accepte `mot`.

        Le mot est accepté s'il est lu en entier (au moins un état reste
        actif) et si l'un des derniers états actifs est final.

        Paramètres
        ----------
        mot : str
            Le mot à tester. Une lettre hors de l'alphabet lève une
            ValueError.

        Retourne
        --------
        bool
            True si le mot est accepté.

        Complexité
        ----------
        O(|mot| * (|Q| + |E|)).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        parcours = self.trace(mot)
        lu_en_entier = len(parcours) == len(mot) + 1
        return lu_en_entier and bool(parcours[-1] & self.final_states)

    def run(self, mot: str) -> str:
        """Décrit l'exécution de l'automate sur `mot`.

        Renvoie par exemple « {q0} → {q0, q1} → {q0, q2} → accepté ».
        Le verdict est « accepté », « rejeté » (mot lu en entier, aucun
        état final actif) ou « bloqué » (plus aucun état actif).

        Paramètres
        ----------
        mot : str
            Le mot à lire. Une lettre hors de l'alphabet lève une
            ValueError.

        Retourne
        --------
        str
            Les ensembles d'états séparés par « → », suivis du verdict.

        Complexité
        ----------
        O(|mot| * (|Q| + |E|)).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        def decrire(ensemble):
            return "{" + ", ".join(sorted(str(e) for e in ensemble)) + "}"

        parcours = self.trace(mot)
        texte = " → ".join(decrire(ensemble) for ensemble in parcours)
        if len(parcours) < len(mot) + 1:
            return texte + " → bloqué"
        accepte = bool(parcours[-1] & self.final_states)
        return f"{texte} → {'accepté' if accepte else 'rejeté'}"

    def _restrict_to(self, kept_states: FrozenSet[Hashable]) -> "ExtendedNFA":
        """Construit un nouvel automate limité à `kept_states`.

        On garde les transitions dont le départ et l'arrivée sont conservés,
        et les états finaux conservés. Une lettre qui n'a plus aucun état
        d'arrivée disparaît. L'automate d'origine n'est pas modifié.
        """
        nouvelles_transitions = {}
        for etat in kept_states:
            nouvelles_transitions[etat] = {}
            for lettre, cibles in self.transitions.get(etat, {}).items():
                restantes = cibles & kept_states
                if restantes:
                    nouvelles_transitions[etat][lettre] = set(restantes)
        return type(self)(
            states=set(kept_states),
            input_symbols=self.input_symbols,
            transitions=nouvelles_transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & kept_states,
        )

    def determinize(self):
        """Renvoie un automate déterministe équivalent (sous-ensembles).

        Les états du résultat sont des sous-ensembles d'états de `self`
        (des frozenset). On part de l'ε-fermeture de l'état initial et on
        ne crée que les sous-ensembles atteignables. Le sous-ensemble vide,
        s'il est atteint, joue le rôle d'état puits : le résultat est donc
        complet. Un sous-ensemble est final s'il contient un état final.
        L'automate d'origine n'est pas modifié.

        Retourne
        --------
        ExtendedDFA
            Automate déterministe complet reconnaissant le même langage.

        Complexité
        ----------
        O(2^|Q| * |Σ| * (|Q| + |E|)) dans le pire cas : l'automate déterministe
        peut avoir exponentiellement plus d'états. En pratique, seuls les
        sous-ensembles atteignables sont construits.

        Références
        ----------
        Hopcroft, Motwani & Ullman (construction des sous-ensembles).
        """
        # Import local : dfa.py importe déjà nfa.py (pour reverse), un import
        # en haut de ce fichier créerait un import circulaire.
        from .dfa import ExtendedDFA

        depart = self.epsilon_closure(self.initial_state)
        etats = {depart}
        pile = [depart]
        transitions = {}
        while pile:
            courant = pile.pop()
            transitions[courant] = {}
            for lettre in self.input_symbols:
                suivant = self._read_letter(courant, lettre)
                transitions[courant][lettre] = suivant
                if suivant not in etats:
                    etats.add(suivant)
                    pile.append(suivant)
        finals = {e for e in etats if e & self.final_states}
        return ExtendedDFA(
            states=etats,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=depart,
            final_states=finals,
        )

    def has_epsilon_transitions(self) -> bool:
        """Teste si l'automate contient au moins une transition epsilon.

        Retourne
        --------
        bool
            True si une transition epsilon (clé '') mène à au moins un
            état.

        Complexité
        ----------
        O(|Q|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return any(
            bool(sortantes.get(''))
            for sortantes in self.transitions.values()
        )

    def remove_epsilon_transitions(self) -> "ExtendedNFA":
        """Renvoie un automate équivalent sans transition epsilon.

        Pour chaque état p et chaque lettre a, la nouvelle transition mène
        à l'ε-fermeture des états atteints par a depuis l'ε-fermeture de p.
        Un état devient final si son ε-fermeture contient un état final.
        Les états, l'alphabet et l'état initial ne changent pas. Le
        résultat n'est pas forcément déterministe, ni émondé.
        L'automate d'origine n'est pas modifié.

        Retourne
        --------
        ExtendedNFA
            Automate sans transition epsilon reconnaissant le même langage.

        Complexité
        ----------
        O(|Q| * |Σ| * (|Q| + |E|)) : pour chaque état, une ε-fermeture,
        puis une lecture par lettre.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        fermetures = {e: self.epsilon_closure(e) for e in self.states}
        nouvelles_transitions = {}
        for etat in self.states:
            nouvelles_transitions[etat] = {}
            for lettre in self.input_symbols:
                cibles = self._read_letter(fermetures[etat], lettre)
                if cibles:
                    nouvelles_transitions[etat][lettre] = set(cibles)
        finals = {
            e for e in self.states if fermetures[e] & self.final_states
        }
        return type(self)(
            states=set(self.states),
            input_symbols=self.input_symbols,
            transitions=nouvelles_transitions,
            initial_state=self.initial_state,
            final_states=finals,
        )

    def _reverse_determinize(self):
        """Détermine directement le miroir de l'automate.

        On supprime d'abord les epsilon. Le miroir a pour états de départ
        les états finaux de `self` et pour unique état final l'état
        initial. On construit ensuite les sous-ensembles atteignables, en
        remontant les transitions. Le résultat est un automate déterministe
        complet et accessible qui reconnaît le miroir du langage.
        """
        # Import local : dfa.py importe déjà nfa.py, un import en haut de
        # ce fichier créerait un import circulaire.
        from .dfa import ExtendedDFA

        sans = self.remove_epsilon_transitions()
        precedents = {}
        for etat, sortantes in sans.transitions.items():
            for lettre, cibles in sortantes.items():
                for cible in cibles:
                    precedents.setdefault((cible, lettre), set()).add(etat)

        depart = frozenset(sans.final_states)
        etats = {depart}
        pile = [depart]
        transitions = {}
        while pile:
            courant = pile.pop()
            transitions[courant] = {}
            for lettre in sans.input_symbols:
                suivant = frozenset().union(*[
                    precedents.get((q, lettre), frozenset()) for q in courant
                ])
                transitions[courant][lettre] = suivant
                if suivant not in etats:
                    etats.add(suivant)
                    pile.append(suivant)
        finals = {e for e in etats if sans.initial_state in e}
        return ExtendedDFA(
            states=etats,
            input_symbols=sans.input_symbols,
            transitions=transitions,
            initial_state=depart,
            final_states=finals,
        )

    def brzozowski_automaton(self):
        """Renvoie l'automate minimal par l'algorithme de Brzozowski.

        On détermine le miroir de l'automate, puis le miroir du résultat :
        deux fois « renverser puis déterminiser ». Le premier résultat est
        déterministe et accessible, ce qui garantit que le second est
        minimal. Le résultat est complet : le sous-ensemble vide, s'il est
        atteint, joue le rôle de puits. L'automate d'origine n'est pas
        modifié.

        Retourne
        --------
        ExtendedDFA
            Automate déterministe, complet et minimal, de même langage que
            `self`. Ses états sont des sous-ensembles de sous-ensembles.

        Complexité
        ----------
        Exponentielle dans le pire cas, comme la déterminisation, qu'on
        applique deux fois. Sur un automate déterministe, le premier
        résultat peut déjà avoir exponentiellement plus d'états.

        Références
        ----------
        Brzozowski (1962) ; Hopcroft, Motwani & Ullman.
        """
        premier = self._reverse_determinize()
        return ExtendedNFA.from_dfa(premier)._reverse_determinize()

    def _as_extended_nfa(self, autre) -> "ExtendedNFA":
        """Convertit `autre` en ExtendedNFA si besoin.

        Un ExtendedNFA est renvoyé tel quel. Un DFA ou un NFA de la
        bibliothèque est converti. Tout autre objet lève une TypeError.
        """
        if isinstance(autre, ExtendedNFA):
            return autre
        if isinstance(autre, DFA):
            return type(self).from_dfa(autre)
        if isinstance(autre, NFA):
            return type(self)(
                states=autre.states,
                input_symbols=autre.input_symbols,
                transitions=autre.transitions,
                initial_state=autre.initial_state,
                final_states=autre.final_states,
            )
        raise TypeError("`autre` doit être un automate fini (DFA ou NFA).")

    def concatenate(self, autre) -> "ExtendedNFA":
        """Renvoie un automate qui reconnaît la concaténation des langages.

        Le résultat accepte un mot w s'il se découpe en w = uv avec u dans
        L1 et v dans L2. Les états sont renommés (0, état) pour `self` et
        (1, état) pour `autre`, pour éviter toute collision. Chaque état
        final de `self` reçoit une transition epsilon vers l'état initial
        de `autre`. Les états finaux du résultat sont ceux de `autre`.
        L'alphabet du résultat est l'union des deux alphabets.
        Cette méthode remplace celle de la bibliothèque.

        Paramètres
        ----------
        autre : ExtendedNFA, NFA ou DFA
            Le second automate.

        Retourne
        --------
        ExtendedNFA
            Automate avec transitions epsilon reconnaissant L1.L2.

        Complexité
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|) : chaque état et chaque transition
        est copié une fois.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended_nfa(autre)
        gauche = {e: (0, e) for e in self.states}
        droite = {e: (1, e) for e in autre.states}
        transitions = {}
        for automate, noms in ((self, gauche), (autre, droite)):
            for etat in automate.states:
                transitions[noms[etat]] = {
                    lettre: {noms[c] for c in cibles}
                    for lettre, cibles in automate.transitions.get(
                        etat, {}).items()
                }
        for final in self.final_states:
            sortantes = transitions[gauche[final]]
            sortantes[''] = sortantes.get('', set()) | {
                droite[autre.initial_state]
            }
        return type(self)(
            states=set(gauche.values()) | set(droite.values()),
            input_symbols=self.input_symbols | autre.input_symbols,
            transitions=transitions,
            initial_state=gauche[self.initial_state],
            final_states={droite[f] for f in autre.final_states},
        )

    def star(self) -> "ExtendedNFA":
        """Renvoie un automate qui reconnaît l'étoile de Kleene du langage.

        Le résultat accepte les concaténations de zéro, un ou plusieurs
        mots de L, donc toujours le mot vide. On ajoute un nouvel état,
        à la fois initial et final : il va vers l'ancien état initial par
        epsilon, et chaque ancien état final revient vers lui par epsilon.
        Son nom est « etoile », avec des « _ » ajoutés s'il existe déjà.

        Retourne
        --------
        ExtendedNFA
            Automate avec transitions epsilon reconnaissant L*.
            L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        nouveau = 'etoile'
        while nouveau in self.states:
            nouveau += '_'
        transitions = {
            etat: {
                lettre: set(cibles)
                for lettre, cibles in self.transitions.get(etat, {}).items()
            }
            for etat in self.states
        }
        transitions[nouveau] = {'': {self.initial_state}}
        for final in self.final_states:
            transitions[final][''] = transitions[final].get('', set()) | {
                nouveau
            }
        return type(self)(
            states=set(self.states) | {nouveau},
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=nouveau,
            final_states={nouveau},
        )

    def union(self, autre) -> "ExtendedNFA":
        """Renvoie un automate qui reconnaît l'union des deux langages.

        On ajoute un nouvel état initial, nommé « union », avec deux
        transitions epsilon vers les états initiaux des deux automates
        (c'est la construction de Thompson). Les états sont renommés
        (0, état) pour `self` et (1, état) pour `autre` : le nom « union »
        ne peut donc jamais entrer en collision. Les états finaux du
        résultat sont ceux des deux automates. L'alphabet du résultat est
        l'union des deux alphabets.
        Cette méthode remplace celle de la bibliothèque.

        Paramètres
        ----------
        autre : ExtendedNFA, NFA ou DFA
            Le second automate.

        Retourne
        --------
        ExtendedNFA
            Automate avec transitions epsilon reconnaissant L1 ∪ L2.
            Les automates d'origine ne sont pas modifiés.

        Complexité
        ----------
        O(|Q1| + |Q2| + |E1| + |E2|) : chaque état et chaque transition
        est copié une fois.

        Références
        ----------
        Hopcroft, Motwani & Ullman ; construction de Thompson.
        """
        autre = self._as_extended_nfa(autre)
        gauche = {e: (0, e) for e in self.states}
        droite = {e: (1, e) for e in autre.states}
        transitions = {}
        for automate, noms in ((self, gauche), (autre, droite)):
            for etat in automate.states:
                transitions[noms[etat]] = {
                    lettre: {noms[c] for c in cibles}
                    for lettre, cibles in automate.transitions.get(
                        etat, {}).items()
                }
        transitions['union'] = {
            '': {gauche[self.initial_state], droite[autre.initial_state]}
        }
        return type(self)(
            states=set(gauche.values()) | set(droite.values()) | {'union'},
            input_symbols=self.input_symbols | autre.input_symbols,
            transitions=transitions,
            initial_state='union',
            final_states={gauche[f] for f in self.final_states}
            | {droite[f] for f in autre.final_states},
        )

    @classmethod
    def from_regex_thompson(
        cls, regex: str, *, input_symbols: Optional[Iterable[str]] = None
    ) -> "ExtendedNFA":
        """Construit l'automate de Thompson d'une expression régulière.

        La syntaxe est celle de `automata_extensions.regex.syntaxe` :
        concaténation implicite, `|`, `*`, `+`, `?`, parenthèses, `ε` ou
        `()` pour le mot vide, `∅` pour le langage vide, `\\` pour
        échapper un caractère réservé. L'automate obtenu a des
        transitions epsilon, un seul état final et des états nommés
        q0, q1, ...

        Paramètres
        ----------
        regex : str
            L'expression régulière.
        input_symbols : Iterable[str], optionnel
            L'alphabet de l'automate. Par défaut : les lettres qui
            apparaissent dans l'expression. S'il est donné, il doit les
            contenir toutes.

        Retourne
        --------
        ExtendedNFA
            Automate reconnaissant le langage de l'expression.

        Lève
        ----
        ValueError
            Si l'expression est mal formée (la position est indiquée),
            ou si `input_symbols` ne contient pas toutes ses lettres.

        Complexité
        ----------
        O(n) en temps et en espace, n étant la longueur de `regex` : au
        plus 2 états par symbole ou opérateur.

        Références
        ----------
        Thompson (1968) ; Hopcroft, Motwani & Ullman.
        """
        arbre = parse_regex(regex)
        lettres = regex_symbols(arbre)
        if input_symbols is None:
            alphabet = lettres
        else:
            alphabet = frozenset(input_symbols)
            manquantes = lettres - alphabet
            if manquantes:
                raise ValueError(
                    "Lettres de l'expression absentes de l'alphabet : "
                    f"{sorted(manquantes)}."
                )
        etats, transitions, initial, final = thompson(arbre)
        return cls(
            states=etats,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=initial,
            final_states={final},
        )
