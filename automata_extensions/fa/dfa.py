"""Automate fini déterministe étendu."""

from automata.fa.dfa import DFA

from .base import ExtendedFA

from .nfa import ExtendedNFA

from typing import Dict, FrozenSet, Hashable, Optional, Tuple

from itertools import combinations
from collections import deque
from .monoide import TransitionMonoid


class ExtendedDFA(ExtendedFA, DFA):
    """Automate fini déterministe avec les méthodes d'extension."""

    def _successors(self, state: Hashable) -> FrozenSet[Hashable]:
        """Renvoie les états atteignables en une transition depuis `state`.

        Dans un automate déterministe, chaque valeur de
        `transitions[state]` est un état : on les rassemble dans un ensemble.
        """
        # .get : un état sans transition sortante peut ne pas figurer
        # dans le dictionnaire (automate incomplet)
        transitions_sortantes = self.transitions.get(state, {})
        return frozenset(transitions_sortantes.values())

    def _aretes_etiquetees(
        self
    ) -> Dict[Tuple[Hashable, Hashable], FrozenSet[str]]:
        """Renvoie les arêtes du dessin : {(origine, cible): lettres}.

        Une seule entrée par couple d'états reliés, avec toutes les lettres
        de leurs transitions. Utilisée par `ExportMixin`.

        Complexité : O(|E|).
        """
        aretes = {}
        for origine, par_lettre in self.transitions.items():
            for lettre, cible in par_lettre.items():
                aretes.setdefault((origine, cible), set()).add(lettre)
        return {couple: frozenset(l) for couple, l in aretes.items()}

    def _restrict_to(self, kept_states: FrozenSet[Hashable]) -> "ExtendedDFA":
        """Construit un nouvel automate limité à `kept_states`.

        On garde les transitions dont le départ et l'arrivée sont conservés,
        et les états finaux qui sont conservés. L'automate d'origine n'est
        pas modifié.
        """
        nouvelles_transitions = {
            etat: {
                lettre: cible
                for lettre, cible in self.transitions.get(etat, {}).items()
                if cible in kept_states
            }
            for etat in kept_states
        }
        return type(self)(
            states=set(kept_states),
            input_symbols=self.input_symbols,
            transitions=nouvelles_transitions,
            initial_state=self.initial_state,
            final_states=self.final_states & kept_states,
            allow_partial=True,
        )

    def _letters_from(self, state: Hashable) -> FrozenSet[Hashable]:
        """Renvoie les lettres pour lesquelles `state` a une transition.

        Dans un automate déterministe, ce sont les clés du dictionnaire
        des transitions de l'état.
        """
        # .get : un état sans transition sortante peut ne pas figurer
        # dans le dictionnaire
        return frozenset(self.transitions.get(state, {}))

    def _add_sink(self, sink: Hashable) -> "ExtendedDFA":
        """Construit un nouvel automate complété avec l'état puits `sink`.

        Chaque transition manquante pointe vers `sink`, qui boucle sur
        lui-même pour toutes les lettres. Le puits n'est pas final : le
        langage reconnu ne change pas. L'automate d'origine n'est pas
        modifié.
        """
        nouvelles_transitions = {
            etat: {
                lettre: self.transitions.get(etat, {}).get(lettre, sink)
                for lettre in self.input_symbols
            }
            for etat in self.states
        }
        nouvelles_transitions[sink] = {
            lettre: sink for lettre in self.input_symbols
        }
        return type(self)(
            states=self.states | {sink},
            input_symbols=self.input_symbols,
            transitions=nouvelles_transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
        )

    def complement(self) -> "ExtendedDFA":
        """Renvoie l'automate qui reconnaît le complément du langage.

        On complète d'abord l'automate (sinon un mot qui bloque sur une
        transition manquante resterait rejeté), puis on échange les états
        finaux et non finaux. L'automate d'origine n'est pas modifié.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant l'ensemble des mots de
            l'alphabet qui ne sont pas acceptés par `self`.

        Complexité
        ----------
        O(|Q| * |Σ|), le coût de la complétion.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        complet = self.complete()
        return type(complet)(
            states=complet.states,
            input_symbols=complet.input_symbols,
            transitions=complet.transitions,
            initial_state=complet.initial_state,
            final_states=complet.states - complet.final_states,
        )

    def reverse(self) -> ExtendedNFA:
        """Renvoie un automate non déterministe qui reconnaît le miroir.

        Si `self` accepte le mot `ab`, le résultat accepte `ba`. On convertit
        d'abord `self` en automate non déterministe, puis on appelle le
        `reverse` de la bibliothèque (wrapper, comme le demande le sujet).
        L'automate d'origine n'est pas modifié.

        Retourne
        --------
        ExtendedNFA
            Automate non déterministe reconnaissant le miroir du langage.
            Il n'est pas déterministe, car les anciens états finaux
            deviennent initiaux et peuvent être plusieurs.

        Complexité
        ----------
        Linéaire en la taille de l'automate (conversion, puis inversion
        des transitions).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return ExtendedNFA.from_dfa(self).reverse()

    def _read_word(self, state: Hashable, word: str) -> Hashable:
        """Lit `word` à partir de `state` et renvoie l'état d'arrivée.

        L'automate doit être complet : chaque lettre mène alors toujours
        à un état. Une lettre hors de l'alphabet lève une ValueError.
        """
        for lettre in word:
            if lettre not in self.input_symbols:
                raise ValueError(
                    f"La lettre {lettre!r} n'est pas dans l'alphabet."
                )
            state = self.transitions[state][lettre]
        return state

    def quotient_gauche(self, mot: str) -> "ExtendedDFA":
        """Renvoie le quotient à gauche du langage par `mot`.

        Le quotient à gauche par u est l'ensemble des mots w tels que uw
        est accepté. On lit u depuis l'état initial : l'état atteint
        devient le nouvel état initial. Les transitions et les états
        finaux ne changent pas. On complète d'abord l'automate, pour
        qu'un mot qui bloquait mène au puits (langage vide).
        L'automate d'origine n'est pas modifié.

        Paramètres
        ----------
        mot : str
            Le mot u, dont chaque lettre doit être dans l'alphabet.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant le quotient à gauche.

        Complexité
        ----------
        O(|Q| * |Σ| + |u|) : la complétion, puis la lecture du mot.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        complet = self.complete()
        nouvel_initial = complet._read_word(complet.initial_state, mot)
        return type(complet)(
            states=complet.states,
            input_symbols=complet.input_symbols,
            transitions=complet.transitions,
            initial_state=nouvel_initial,
            final_states=complet.final_states,
        )

    def quotient_droit(self, mot: str) -> "ExtendedDFA":
        """Renvoie le quotient à droite du langage par `mot`.

        Le quotient à droite par u est l'ensemble des mots w tels que wu
        est accepté. Un état devient final si la lecture de u depuis cet
        état mène à un état final de l'automate d'origine. On complète
        d'abord l'automate. L'automate d'origine n'est pas modifié.

        Paramètres
        ----------
        mot : str
            Le mot u, dont chaque lettre doit être dans l'alphabet.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant le quotient à droite.

        Complexité
        ----------
        O(|Q| * (|Σ| + |u|)) : la complétion, puis une lecture de u
        depuis chaque état.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        complet = self.complete()
        nouveaux_finals = {
            etat for etat in complet.states
            if complet._read_word(etat, mot) in complet.final_states
        }
        return type(complet)(
            states=complet.states,
            input_symbols=complet.input_symbols,
            transitions=complet.transitions,
            initial_state=complet.initial_state,
            final_states=nouveaux_finals,
        )

    def trace(self, mot: str) -> Tuple[Hashable, ...]:
        """Renvoie la suite des états parcourus en lisant `mot`.

        La trace commence par l'état initial et contient un état de plus
        que de lettres lues. Si une transition manque, la trace s'arrête
        à l'état où l'on est bloqué : sa longueur est alors inférieure à
        len(mot) + 1.

        Paramètres
        ----------
        mot : str
            Le mot à lire. Chaque lettre doit être dans l'alphabet, sinon
            on lève une ValueError (même si le mot bloque avant).

        Retourne
        --------
        tuple
            Les états parcourus, l'état initial compris.

        Complexité
        ----------
        O(|mot|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        for lettre in mot:
            if lettre not in self.input_symbols:
                raise ValueError(
                    f"La lettre {lettre!r} n'est pas dans l'alphabet."
                )
        etat = self.initial_state
        parcours = [etat]
        for lettre in mot:
            transitions_sortantes = self.transitions.get(etat, {})
            if lettre not in transitions_sortantes:
                break
            etat = transitions_sortantes[lettre]
            parcours.append(etat)
        return tuple(parcours)

    def accepte(self, mot: str) -> bool:
        """Teste si l'automate accepte `mot`.

        Le mot est accepté s'il est lu en entier (sans blocage) et si l'état
        d'arrivée est final.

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
        O(|mot|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        parcours = self.trace(mot)
        lu_en_entier = len(parcours) == len(mot) + 1
        return lu_en_entier and parcours[-1] in self.final_states

    def run(self, mot: str) -> str:
        """Décrit l'exécution de l'automate sur `mot`.

        Renvoie par exemple « q0 → q1 → q2 → accepté ». Le verdict est
        « accepté », « rejeté » (mot lu en entier, état d'arrivée non
        final) ou « bloqué » (transition manquante).

        Paramètres
        ----------
        mot : str
            Le mot à lire. Une lettre hors de l'alphabet lève une
            ValueError.

        Retourne
        --------
        str
            Les états parcourus séparés par « → », suivis du verdict.

        Complexité
        ----------
        O(|mot|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        parcours = self.trace(mot)
        texte = " → ".join(str(etat) for etat in parcours)
        if len(parcours) < len(mot) + 1:
            return texte + " → bloqué"
        verdict = "accepté" if parcours[-1] in self.final_states else "rejeté"
        return f"{texte} → {verdict}"

    def is_infinite(self) -> bool:
        """Teste si le langage reconnu est infini.

        Le langage est infini si et seulement s'il existe un cycle formé
        d'états utiles (accessibles et coaccessibles) : on peut le répéter
        autant de fois qu'on veut avant d'atteindre un état final. Un cycle
        inaccessible, ou situé dans un puits, ne compte pas.

        Retourne
        --------
        bool
            True si le langage est infini.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)), dominée par `coaccessible_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        utiles = self.useful_states()
        return self._has_cycle_from_states(utiles, autorises=utiles)

    def is_finite(self) -> bool:
        """Teste si le langage reconnu est fini.

        Le langage vide est fini. Cette méthode est l'opposé de
        `is_infinite`, dont elle partage la complexité.

        Retourne
        --------
        bool
            True si le langage est fini.
        """
        return not self.is_infinite()

    def is_deterministic(self) -> bool:
        """Teste si l'automate est déterministe.

        Toujours vrai pour un automate déterministe : chaque transition
        mène à un seul état par construction.

        Retourne
        --------
        bool
            True.
        """
        return True

    def _as_extended(self, autre) -> "ExtendedDFA":
        """Vérifie que `autre` est déterministe et le convertit si besoin.

        Un DFA de la bibliothèque est converti en ExtendedDFA, pour qu'on
        puisse appeler `complete()` dessus. Un objet qui n'est pas un
        automate déterministe lève une TypeError.
        """
        if not isinstance(autre, DFA):
            raise TypeError("`autre` doit être un automate déterministe.")
        if isinstance(autre, ExtendedDFA):
            return autre
        return type(self)(
            states=autre.states,
            input_symbols=autre.input_symbols,
            transitions=autre.transitions,
            initial_state=autre.initial_state,
            final_states=autre.final_states,
            allow_partial=autre.allow_partial,
        )

    def product(self, autre: "ExtendedDFA", condition) -> "ExtendedDFA":
        """Construit le produit cartésien de `self` et de `autre`.

        Les états du produit sont des couples (état de self, état de
        autre). On part du couple des deux états initiaux et on ne crée que
        les couples atteignables (construction paresseuse). Les deux
        automates sont d'abord complétés. Un couple est final si
        `condition(x, y)` est vrai, où x indique si le premier état est
        final dans `self` et y si le second l'est dans `autre`.

        Exemples de conditions : `lambda x, y: x and y` (intersection),
        `lambda x, y: x or y` (union), `lambda x, y: x and not y`
        (différence).

        Paramètres
        ----------
        autre : ExtendedDFA
            Le second automate, qui doit avoir le même alphabet.
        condition : callable
            Fonction de deux booléens qui renvoie un booléen.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant le langage défini par la
            condition.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|) dans le pire cas.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        if self.input_symbols != autre.input_symbols:
            raise ValueError(
                "Les deux automates doivent avoir le même alphabet.")
        a = self.complete()
        b = autre.complete()
        depart = (a.initial_state, b.initial_state)
        etats = {depart}
        pile = [depart]
        transitions = {}
        while pile:
            couple = pile.pop()
            p, q = couple
            transitions[couple] = {}
            for lettre in a.input_symbols:
                suivant = (a.transitions[p][lettre], b.transitions[q][lettre])
                transitions[couple][lettre] = suivant
                if suivant not in etats:
                    etats.add(suivant)
                    pile.append(suivant)
        finals = {
            (p, q) for (p, q) in etats
            if condition(p in a.final_states, q in b.final_states)
        }
        return type(a)(
            states=etats,
            input_symbols=a.input_symbols,
            transitions=transitions,
            initial_state=depart,
            final_states=finals,
        )

    def union(self, autre: DFA) -> "ExtendedDFA":
        """Renvoie un automate qui reconnaît l'union des deux langages.

        C'est le produit cartésien avec la condition « au moins un des deux
        états est final ». Cette méthode remplace celle de la bibliothèque :
        le résultat est complet, ses états sont des couples, et il n'est
        pas minimisé.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant L1 ∪ L2.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), le coût de `product`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.product(autre, lambda x, y: x or y)

    def intersection(self, autre: DFA) -> "ExtendedDFA":
        """Renvoie un automate qui reconnaît l'intersection des langages.

        C'est le produit cartésien avec la condition « les deux états sont
        finaux ». Cette méthode remplace celle de la bibliothèque.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant L1 ∩ L2.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), le coût de `product`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.product(autre, lambda x, y: x and y)

    def difference(self, autre: DFA) -> "ExtendedDFA":
        """Renvoie un automate qui reconnaît la différence L1 \\ L2.

        C'est le produit cartésien avec la condition « le premier état est
        final et le second ne l'est pas », ce qui revient à intersecter L1
        avec le complément de L2. Cette méthode remplace celle de la
        bibliothèque.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        ExtendedDFA
            Automate complet reconnaissant les mots de L1 qui ne sont pas
            dans L2.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), le coût de `product`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.product(autre, lambda x, y: x and not y)

    def language_subset(self, autre: DFA) -> bool:
        """Teste si le langage de `self` est inclus dans celui de `autre`.

        L1 est inclus dans L2 si et seulement si L1 \\ L2 est vide : aucun
        mot de L1 n'est hors de L2.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        bool
            True si L(self) ⊆ L(autre).

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), le coût de `difference`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.difference(autre).is_empty()

    def language_equals(self, autre: DFA) -> bool:
        """Teste si les deux automates reconnaissent le même langage.

        Double test d'inclusion : L1 ⊆ L2 et L2 ⊆ L1. Deux automates de
        structures différentes peuvent avoir le même langage.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        bool
            True si L(self) = L(autre).

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), deux fois le coût de `difference`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        return self.language_subset(autre) and autre.language_subset(self)

    def is_equivalent(self, autre: DFA) -> bool:
        """Teste si les deux automates sont équivalents.

        Synonyme de `language_equals` : deux automates sont équivalents
        s'ils reconnaissent le même langage.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        bool
            True si les deux langages sont égaux.

        Complexité
        ----------
        Celle de `language_equals`.
        """
        return self.language_equals(autre)

    def language_disjoint(self, autre: DFA) -> bool:
        """Teste si les deux langages n'ont aucun mot en commun.

        Les langages sont disjoints si et seulement si L1 ∩ L2 est vide.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        bool
            True si L(self) ∩ L(autre) est vide.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|), le coût de `intersection`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.intersection(autre).is_empty()

    def is_universal(self) -> bool:
        """Teste si le langage contient tous les mots de l'alphabet.

        Le langage est universel si et seulement si son complément est
        vide. Un automate incomplet n'est jamais universel : un mot qui
        bloque est rejeté.

        Retourne
        --------
        bool
            True si le langage est universel.

        Complexité
        ----------
        O(|Q| * |Σ|), le coût de `complement`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.complement().is_empty()

    def is_prefix_closed(self) -> bool:
        """Teste si le langage reconnu est préfixe clos.

        Un langage est préfixe clos si tout préfixe d'un mot du langage est
        aussi dans le langage. Pour un automate déterministe, c'est
        équivalent à : tous les états utiles (accessibles et
        coaccessibles) sont finaux. Le langage vide est préfixe clos : il
        n'a aucun mot à vérifier.

        Retourne
        --------
        bool
            True si le langage est préfixe clos.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)), le coût de `useful_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.useful_states() <= self.final_states

    def largest_prefix_closed_sublanguage(self) -> "ExtendedDFA":
        """Renvoie un automate du plus grand sous-langage préfixe clos.

        C'est l'ensemble des mots dont tous les préfixes sont acceptés. On
        ne garde que les états finaux, ce qui supprime les transitions qui
        sortent de la propriété, puis on émonde. Si l'état initial n'est
        pas final, le mot vide n'est pas accepté : le résultat est le
        langage vide, représenté par l'état initial seul, sans état final.

        Retourne
        --------
        ExtendedDFA
            Automate émondé, en général incomplet, dont le langage est
            préfixe clos et inclus dans celui de `self`.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)), dominée par `trim`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if self.initial_state in self.final_states:
            gardes = self.final_states
        else:
            gardes = frozenset({self.initial_state})
        return self.induced_subautomaton(gardes).trim()

    def distinguishable_pairs(self) -> FrozenSet[FrozenSet[Hashable]]:
        """Calcule les couples d'états distinguables.

        Deux états p et q sont distinguables s'il existe un mot w tel
        qu'un seul des deux mène à un état final en lisant w. On travaille
        sur l'automate complété : une transition manquante mène à un puits
        implicite, qui n'apparaît pas dans le résultat.

        Algorithme par raffinement : on marque d'abord les couples dont un
        seul état est final, puis on marque (p, q) dès qu'une lettre mène
        à un couple déjà marqué, jusqu'à stabilité.

        Retourne
        --------
        frozenset
            Les couples distinguables, chacun sous la forme d'un
            frozenset de deux états de `self`.

        Complexité
        ----------
        O(|Q|^3 * |Σ|) : chaque passage coûte O(|Q|^2 * |Σ|), et il y a
        au plus |Q| passages, car deux états distinguables le sont par un
        mot de longueur inférieure à |Q|.

        Références
        ----------
        Hopcroft, Motwani & Ullman (remplissage de table).
        """
        complet = self.complete()
        etats = sorted(complet.states, key=str)
        couples = [frozenset(c) for c in combinations(etats, 2)]
        marques = {
            c for c in couples if len(c & complet.final_states) == 1
        }
        change = True
        while change:
            change = False
            for couple in couples:
                if couple in marques:
                    continue
                p, q = sorted(couple, key=str)
                for lettre in complet.input_symbols:
                    suivants = frozenset({
                        complet.transitions[p][lettre],
                        complet.transitions[q][lettre],
                    })
                    if suivants in marques:
                        marques.add(couple)
                        change = True
                        break
        return frozenset(c for c in marques if c <= self.states)

    def equivalence_classes(self) -> FrozenSet[FrozenSet[Hashable]]:
        """Calcule les classes d'équivalence de Myhill-Nerode des états.

        Deux états sont équivalents s'ils ne sont pas distinguables,
        c'est-à-dire s'ils reconnaissent le même langage. Les classes
        forment une partition des états de `self`.

        Retourne
        --------
        frozenset
            Un frozenset d'états par classe.

        Complexité
        ----------
        O(|Q|^3 * |Σ|), le coût de `distinguishable_pairs`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        distinguables = self.distinguishable_pairs()
        classes = set()
        for p in self.states:
            classes.add(frozenset(
                q for q in self.states
                if q == p or frozenset({p, q}) not in distinguables
            ))
        return frozenset(classes)

    def is_minimal(self) -> bool:
        """Teste si l'automate est minimal.

        L'automate est minimal si tous ses états sont accessibles, si
        chaque classe d'équivalence contient un seul état et, quand il est
        incomplet, s'il n'a aucun état mort (non coaccessible). Un
        automate complet peut avoir un seul état mort.

        Retourne
        --------
        bool
            True si l'automate est minimal.

        Complexité
        ----------
        O(|Q|^3 * |Σ|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if self.accessible_states() != self.states:
            return False
        if any(len(classe) > 1 for classe in self.equivalence_classes()):
            return False
        return self.is_complete() or self.coaccessible_states() == self.states

    def minimize(self) -> "ExtendedDFA":
        """Renvoie l'automate minimal qui reconnaît le même langage.

        On retire les états inaccessibles, on complète, puis on fusionne
        chaque classe d'équivalence en un seul état (nommé d'après le plus
        petit de ses membres). Si l'automate d'origine était incomplet,
        on émonde le résultat : un automate complet donne un automate
        complet, un incomplet donne un incomplet.

        Retourne
        --------
        ExtendedDFA
            Automate minimal, de même langage que `self`.
            L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|Q|^3 * |Σ|), le coût de `equivalence_classes`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        accessibles = self.induced_subautomaton(self.accessible_states())
        complet = accessibles.complete()
        classes = complet.equivalence_classes()

        def nom(classe):
            membres = [e for e in classe if e in accessibles.states]
            return min(membres or classe, key=str)

        noms = {etat: nom(classe) for classe in classes for etat in classe}
        transitions = {}
        for classe in classes:
            representant = min(classe, key=str)
            transitions[nom(classe)] = {
                lettre: noms[complet.transitions[representant][lettre]]
                for lettre in complet.input_symbols
            }
        resultat = type(self)(
            states={nom(classe) for classe in classes},
            input_symbols=complet.input_symbols,
            transitions=transitions,
            initial_state=noms[complet.initial_state],
            final_states={
                nom(c) for c in classes if c & complet.final_states
            },
        )
        if not accessibles.is_complete():
            resultat = resultat.trim()
        return resultat

    def _representants_nerode(self):
        """Méthode d'aide : prépare le calcul des classes de Myhill-Nerode.

        On travaille sur la partie accessible, complétée. Un parcours en
        largeur (lettres dans l'ordre) donne à chaque état son plus petit
        mot d'accès dans l'ordre « longueur puis alphabétique ». Les états
        équivalents forment une classe, représentée par le plus petit de
        ces mots.

        Retourne
        --------
        tuple
            (automate complet, {représentant: état de cet automate atteint
            par le représentant} trié par représentant, {état: représentant
            de sa classe}).

        Complexité : O(|Q|^3 * |Σ|), le coût de `equivalence_classes`.
        """
        accessibles = self.induced_subautomaton(self.accessible_states())
        complet = accessibles.complete()
        lettres = sorted(complet.input_symbols, key=str)
        mot_de = {complet.initial_state: ''}
        file = deque([complet.initial_state])
        while file:
            etat = file.popleft()
            for lettre in lettres:
                suivant = complet.transitions[etat][lettre]
                if suivant not in mot_de:
                    mot_de[suivant] = mot_de[etat] + lettre
                    file.append(suivant)

        def cle(etat):
            return (len(mot_de[etat]), mot_de[etat])

        etat_de, classe_de = {}, {}
        for classe in complet.equivalence_classes():
            premier = min(classe, key=cle)
            etat_de[mot_de[premier]] = premier
            for etat in classe:
                classe_de[etat] = mot_de[premier]
        ordre = sorted(etat_de, key=lambda mot: (len(mot), mot))
        return complet, {mot: etat_de[mot] for mot in ordre}, classe_de

    def myhill_nerode_classes(self) -> Dict[str, "ExtendedDFA"]:
        """Calcule les classes de Myhill-Nerode du langage.

        Deux mots u et v sont équivalents si, pour tout mot w, uw est
        accepté exactement quand vw l'est, c'est-à-dire si leurs quotients
        à gauche u⁻¹L et v⁻¹L sont égaux. Chaque classe contient en général
        une infinité de mots : on la désigne par son plus petit mot (le plus
        court, puis le premier dans l'ordre alphabétique), et on renvoie son
        quotient à gauche. Le nombre de classes est le nombre d'états de
        l'automate minimal complet (théorème de Myhill-Nerode).

        Retourne
        --------
        dict
            {mot représentant: quotient à gauche (automate complet)},
            trié par représentant. Le mot vide « '' » représente toujours la
            classe de l'état initial. L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|Q|^3 * |Σ|) pour les classes, plus O(|Q| * |Σ|) par quotient.

        Références
        ----------
        Hopcroft, Motwani & Ullman ; théorème de Myhill-Nerode.
        """
        _, etat_de, _ = self._representants_nerode()
        return {mot: self.quotient_gauche(mot) for mot in etat_de}

    def residual_automaton(self) -> "ExtendedDFA":
        """Construit l'automate résiduel (des quotients à gauche).

        Ses états sont les quotients à gauche u⁻¹L, c'est-à-dire les classes
        de Myhill-Nerode, nommés d'après leur plus petit mot (« ε » pour le
        mot vide). L'état initial est le quotient par le mot vide, soit L
        lui-même. Un état est final s'il contient le mot vide, et la
        transition par a mène de u⁻¹L à (ua)⁻¹L. Le résultat est complet et
        minimal : c'est l'automate minimal, à un renommage près.

        Retourne
        --------
        ExtendedDFA
            L'automate résiduel, de même langage que `self`.
            L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|Q|^3 * |Σ|), le coût de `equivalence_classes`.

        Références
        ----------
        Hopcroft, Motwani & Ullman ; Brzozowski (1964).
        """
        complet, etat_de, classe_de = self._representants_nerode()
        noms = {mot: (mot if mot else 'ε') for mot in etat_de}
        # lettre « ε » en conflit
        if len(set(noms.values())) != len(noms):
            noms = {mot: repr(mot) for mot in etat_de}
        transitions = {
            noms[mot]: {
                lettre: noms[classe_de[complet.transitions[etat][lettre]]]
                for lettre in complet.input_symbols
            }
            for mot, etat in etat_de.items()
        }
        return type(self)(
            states=set(noms.values()),
            input_symbols=complet.input_symbols,
            transitions=transitions,
            initial_state=noms[classe_de[complet.initial_state]],
            final_states={noms[mot] for mot, etat in etat_de.items()
                          if etat in complet.final_states},
        )

    def brzozowski_automaton(self) -> "ExtendedDFA":
        """Renvoie l'automate minimal par l'algorithme de Brzozowski.

        On convertit `self` en automate non déterministe, puis on applique
        deux fois « renverser puis déterminiser » (voir
        `ExtendedNFA.brzozowski_automaton`). Le résultat est complet et
        minimal, et ne dépend pas de `minimize`.

        Retourne
        --------
        ExtendedDFA
            Automate déterministe, complet et minimal, de même langage que
            `self`.

        Complexité
        ----------
        Exponentielle dans le pire cas (deux déterminisations).

        Références
        ----------
        Brzozowski (1962) ; Hopcroft, Motwani & Ullman.
        """
        return ExtendedNFA.from_dfa(self).brzozowski_automaton()

    def find_isomorphism(
        self, autre: DFA
    ) -> Optional[Dict[Hashable, Hashable]]:
        """Cherche un isomorphisme entre `self` et `autre`.

        Un isomorphisme est une bijection entre les états qui conserve
        l'état initial, les états finaux et chaque transition. On compare
        les parties accessibles des deux automates : les états
        inaccessibles sont ignorés. Les automates ne sont pas complétés :
        une transition manquante d'un côté doit l'être aussi de l'autre.

        Algorithme : parcours simultané depuis les états initiaux. On
        associe les états au fur et à mesure et on s'arrête dès que la
        correspondance est incohérente.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        dict ou None
            La correspondance état de `self` -> état de `autre`, ou None
            si les deux automates ne sont pas isomorphes.

        Complexité
        ----------
        O(|Q| * |Σ|) : chaque transition est comparée une fois.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        if self.input_symbols != autre.input_symbols:
            raise ValueError(
                "Les deux automates doivent avoir le même alphabet.")
        a = self.induced_subautomaton(self.accessible_states())
        b = autre.induced_subautomaton(autre.accessible_states())
        if len(a.states) != len(b.states):
            return None
        correspondance = {a.initial_state: b.initial_state}
        inverse = {b.initial_state: a.initial_state}
        pile = [a.initial_state]
        while pile:
            p = pile.pop()
            q = correspondance[p]
            if (p in a.final_states) != (q in b.final_states):
                return None
            sortantes_p = a.transitions.get(p, {})
            sortantes_q = b.transitions.get(q, {})
            if set(sortantes_p) != set(sortantes_q):
                return None
            for lettre, suivant_p in sortantes_p.items():
                suivant_q = sortantes_q[lettre]
                if suivant_p in correspondance:
                    if correspondance[suivant_p] != suivant_q:
                        return None
                else:
                    if suivant_q in inverse:
                        return None
                    correspondance[suivant_p] = suivant_q
                    inverse[suivant_q] = suivant_p
                    pile.append(suivant_p)
        return correspondance

    def is_isomorphic(self, autre: DFA) -> bool:
        """Teste si `self` et `autre` sont isomorphes.

        Deux automates sont isomorphes s'ils ne diffèrent que par le nom
        de leurs états (voir `find_isomorphism`). C'est plus fort que
        l'égalité des langages : deux automates de tailles différentes
        peuvent avoir le même langage sans être isomorphes.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        bool
            True si les parties accessibles sont isomorphes.

        Complexité
        ----------
        O(|Q| * |Σ|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.find_isomorphism(autre) is not None

    def distinguishing_word(self, autre: DFA) -> Optional[str]:
        """Cherche un mot accepté par un seul des deux automates.

        Parcours en largeur du produit des deux automates complétés : le
        premier couple d'états dont un seul est final donne un
        contre-exemple. Le mot renvoyé est le plus court, et le premier
        dans l'ordre alphabétique parmi les plus courts. Les symboles de
        l'alphabet doivent être des caractères : le mot est la
        concaténation des symboles lus.

        Paramètres
        ----------
        autre : DFA
            Le second automate, qui doit avoir le même alphabet.

        Retourne
        --------
        str ou None
            Un mot accepté par exactement un des deux automates, ou None
            si les deux langages sont égaux. Le mot vide est renvoyé si
            un seul des deux accepte le mot vide.

        Complexité
        ----------
        O(|Q1| * |Q2| * |Σ|) dans le pire cas.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        if self.input_symbols != autre.input_symbols:
            raise ValueError(
                "Les deux automates doivent avoir le même alphabet.")
        a = self.complete()
        b = autre.complete()
        lettres = sorted(a.input_symbols, key=str)
        depart = (a.initial_state, b.initial_state)
        vus = {depart}
        file = deque([(depart, '')])
        while file:
            (p, q), mot = file.popleft()
            if (p in a.final_states) != (q in b.final_states):
                return mot
            for lettre in lettres:
                suivant = (a.transitions[p][lettre], b.transitions[q][lettre])
                if suivant not in vus:
                    vus.add(suivant)
                    file.append((suivant, mot + lettre))
        return None

    def transition_monoid(self):
        """Construit le monoïde de transition de l'automate.

        Chaque mot u induit une fonction des états dans les états (l'état
        atteint en lisant u). Ces fonctions, composées dans l'ordre de
        lecture, forment un monoïde fini. On complète d'abord l'automate.
        Les éléments sont désignés par leur plus petit mot.

        Retourne
        --------
        TransitionMonoid
            Le monoïde, avec ses éléments, sa table de multiplication, etc.
            L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|M| * |Σ| * |Q|), où |M| est la taille du monoïde : au pire
        |Q|^|Q|.

        Références
        ----------
        Pin, « Mathematical Foundations of Automata Theory ».
        """
        complet = self.complete()
        return TransitionMonoid(
            sorted(complet.states, key=str),
            complet.input_symbols,
            complet.transitions,
        )

    def syntactic_monoid(self):
        """Construit le monoïde syntaxique du langage de l'automate.

        C'est le monoïde de transition de l'automate minimal complet : deux
        mots ont la même image si et seulement si on ne peut pas les
        distinguer dans aucun contexte (xuy est accepté exactement quand
        xvy l'est, pour tous mots x et y). Il ne dépend que du langage, pas
        de l'automate de départ.

        Retourne
        --------
        TransitionMonoid
            Le monoïde syntaxique du langage.
            L'automate d'origine n'est pas modifié.

        Complexité
        ----------
        O(|Q|^3 * |Σ|) pour minimiser, plus le coût de
        `transition_monoid` sur l'automate minimal.

        Références
        ----------
        Pin, « Mathematical Foundations of Automata Theory ».
        """
        return self.complete().minimize().transition_monoid()

    def is_morphism(
        self, autre: DFA, phi: Dict[Hashable, Hashable], strict: bool = True
    ) -> bool:
        """Teste si `phi` est un morphisme d'automates de `self` vers `autre`.

        Un morphisme est une fonction des états de `self` vers ceux de
        `autre` qui :
          - envoie l'état initial sur l'état initial ;
          - préserve les transitions : si q -a-> r dans `self`, alors
            phi(q) -a-> phi(r) dans `autre` ;
          - préserve les états finaux : un état final est envoyé sur un
            état final et, si `strict`, un état non final sur un état non
            final (l'image réciproque des finaux de `autre` est exactement
            l'ensemble des finaux de `self`).
        Comme pour `find_isomorphism`, seuls les états accessibles de `self`
        comptent. Une transition absente dans `self` n'impose rien à `autre`.
        Un morphisme strict garantit que les deux langages sont égaux ; un
        morphisme non strict, que L(self) ⊆ L(autre).

        Paramètres
        ----------
        autre : DFA
            L'automate d'arrivée, de même alphabet.
        phi : dict
            {état de self: état de autre}, défini sur tous les états
            accessibles de `self`.
        strict : bool, défaut True
            Si faux, on exige seulement que les finaux aillent sur des
            finaux.

        Retourne
        --------
        bool
            True si `phi` est un morphisme. False s'il ne l'est pas, ou s'il
            n'est pas défini sur un état accessible.

        Lève
        ----
        ValueError
            Si les alphabets diffèrent, ou si `phi` contient un objet qui
            n'est pas un état (clé de `self`, valeur de `autre`).

        Complexité
        ----------
        O(|Q| * |Σ|) : chaque transition accessible est comparée une fois.

        Références
        ----------
        Eilenberg ; Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        if self.input_symbols != autre.input_symbols:
            raise ValueError(
                "Les deux automates doivent avoir le même alphabet.")
        for etat, image in phi.items():
            if etat not in self.states:
                raise ValueError(
                    f"{etat!r} n'est pas un état de l'automate de départ.")
            if image not in autre.states:
                raise ValueError(
                    f"{image!r} n'est pas un état de l'automate d'arrivée.")
        accessibles = self.accessible_states()
        if not accessibles <= set(phi):
            return False
        if phi[self.initial_state] != autre.initial_state:
            return False
        for etat in accessibles:
            if (etat in self.final_states
                    and phi[etat] not in autre.final_states):
                return False
            if strict and (etat not in self.final_states) and (
                    phi[etat] in autre.final_states):
                return False
            for lettre, cible in self.transitions.get(etat, {}).items():
                if (autre.transitions.get(phi[etat], {}).get(lettre)
                        != phi[cible]):
                    return False
        return True

    def find_morphism(
        self, autre: DFA, strict: bool = True
    ) -> Optional[Dict[Hashable, Hashable]]:
        """Cherche un morphisme d'automates de `self` vers `autre`.

        Sur la partie accessible, un morphisme est entièrement déterminé : il
        envoie l'état initial sur l'état initial, puis suit les transitions.
        On parcourt donc `self` depuis l'état initial, et on s'arrête dès
        qu'une transition ou un état final n'a pas de correspondant.

        Paramètres
        ----------
        autre : DFA
            L'automate d'arrivée, de même alphabet.
        strict : bool, défaut True
            Voir `is_morphism`.

        Retourne
        --------
        dict ou None
            Le morphisme {état accessible de self: état de autre}, ou None
            s'il n'y en a pas.

        Lève
        ----
        ValueError
            Si les alphabets diffèrent.

        Complexité
        ----------
        O(|Q| * |Σ|).

        Références
        ----------
        Eilenberg ; Hopcroft, Motwani & Ullman.
        """
        autre = self._as_extended(autre)
        if self.input_symbols != autre.input_symbols:
            raise ValueError(
                "Les deux automates doivent avoir le même alphabet.")
        phi = {self.initial_state: autre.initial_state}
        pile = [self.initial_state]
        while pile:
            etat = pile.pop()
            image = phi[etat]
            if (etat in self.final_states) and image not in autre.final_states:
                return None
            if strict and (etat not in self.final_states) and (
                    image in autre.final_states):
                return None
            for lettre, cible in self.transitions.get(etat, {}).items():
                voulue = autre.transitions.get(image, {}).get(lettre)
                if voulue is None:
                    return None
                if cible in phi:
                    if phi[cible] != voulue:
                        return None
                else:
                    phi[cible] = voulue
                    pile.append(cible)
        return phi

    def _verifier_congruence(self, partition):
        """Méthode d'aide : vérifie qu'une partition est une congruence.

        Une congruence est une partition des états en blocs telle que, dans
        un même bloc, les états sont tous finaux ou tous non finaux, et pour
        chaque lettre, ils ont tous une transition vers un même bloc ou
        n'en ont aucune.

        Retourne
        --------
        tuple
            (liste des blocs en frozenset, {état: bloc}).

        Lève
        ----
        ValueError
            Avec la raison précise, si ce n'est pas une congruence.

        Complexité : O(|Q| * |Σ|).
        """
        blocs = [frozenset(bloc) for bloc in partition]
        bloc_de = {}
        for bloc in blocs:
            if not bloc:
                raise ValueError("La partition contient un bloc vide.")
            for etat in bloc:
                if etat not in self.states:
                    raise ValueError(
                        f"{etat!r} n'est pas un état de l'automate.")
                if etat in bloc_de:
                    raise ValueError(f"L'état {etat!r} est dans deux blocs.")
                bloc_de[etat] = bloc
        manquants = self.states - set(bloc_de)
        if manquants:
            raise ValueError(
                "Des états ne sont dans aucun bloc : "
                f"{sorted(map(str, manquants))}.")
        for bloc in blocs:
            if len({etat in self.final_states for etat in bloc}) > 1:
                raise ValueError(
                    f"Le bloc {sorted(map(str, bloc))} mélange des états "
                    "finaux et non finaux.")
            for lettre in self.input_symbols:
                cibles = {
                    bloc_de[self.transitions[etat][lettre]]
                    if lettre in self.transitions.get(etat, {}) else None
                    for etat in bloc
                }
                if len(cibles) > 1:
                    raise ValueError(
                        f"Le bloc {sorted(map(str, bloc))} n'est pas "
                        f"compatible avec la lettre {lettre!r}.")
        return blocs, bloc_de

    def is_congruence(self, partition) -> bool:
        """Teste si une partition des états est une congruence.

        Voir `_verifier_congruence` pour la définition. Renvoie False (au
        lieu de lever une erreur) quand ce n'est pas une partition des états
        ou quand elle n'est pas compatible avec les transitions et les
        états finaux.

        Complexité : O(|Q| * |Σ|).
        """
        try:
            self._verifier_congruence(partition)
        except ValueError:
            return False
        return True

    def quotient_automaton(self, partition) -> "ExtendedDFA":
        """Fusionne les états de chaque bloc d'une congruence.

        Les états du résultat sont les blocs (des frozenset d'états de
        `self`). L'état initial est le bloc de l'état initial, un bloc est
        final si ses états le sont, et la transition d'un bloc par une
        lettre mène au bloc de l'image de n'importe lequel de ses états. Le
        langage ne change pas, et `projection(partition)` est un morphisme
        de `self` vers le résultat. Avec les classes de Myhill-Nerode d'un
        automate complet, on retrouve l'automate minimal.

        Paramètres
        ----------
        partition : itérable d'ensembles d'états
            Une partition des états de `self`, qui doit être une congruence.

        Retourne
        --------
        ExtendedDFA
            L'automate quotient. L'automate d'origine n'est pas modifié.

        Lève
        ----
        ValueError
            Si `partition` n'est pas une congruence (la raison est donnée).

        Complexité
        ----------
        O(|Q| * |Σ|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        blocs, bloc_de = self._verifier_congruence(partition)
        transitions = {}
        for bloc in blocs:
            representant = next(iter(bloc))
            transitions[bloc] = {
                lettre: bloc_de[cible]
                for lettre, cible
                in self.transitions.get(representant, {}).items()
            }
        return type(self)(
            states=set(blocs),
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=bloc_de[self.initial_state],
            final_states={bloc for bloc in blocs if bloc & self.final_states},
            allow_partial=True,
        )

    def projection(self, partition) -> Dict[Hashable, FrozenSet[Hashable]]:
        """Renvoie la projection sur le quotient : état -> son bloc.

        C'est un morphisme d'automates de `self` vers
        `quotient_automaton(partition)`.

        Lève une ValueError si `partition` n'est pas une congruence.

        Complexité : O(|Q| * |Σ|).
        """
        return dict(self._verifier_congruence(partition)[1])
