"""Algorithmes d'analyse des automates finis."""

from collections import deque
from typing import FrozenSet, Hashable, Tuple


class AnalyseMixin:
    """Méthodes d'analyse communes aux automates finis."""

    def accessible_states(self) -> FrozenSet[Hashable]:
        """Calcule l'ensemble des états accessibles depuis l'état initial.

        Un état est accessible s'il existe un chemin (de longueur quelconque,
        éventuellement nulle) de l'état initial jusqu'à lui.

        Retourne
        --------
        frozenset
            Les états accessibles, l'état initial compris.

        Complexité
        ----------
        O(|Q| + |E|), où |Q| est le nombre d'états et |E| le nombre de
        transitions : chaque état et chaque transition est vu une seule fois.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        etats_visites = set()
        pile = [self.initial_state]

        while pile:
            etat = pile.pop()
            if etat not in etats_visites:
                etats_visites.add(etat)
                for successeur in self._successors(etat):
                    pile.append(successeur)

        return frozenset(etats_visites)

    def _predecessors(self, state: Hashable) -> FrozenSet[Hashable]:
        """Renvoie les états qui ont une transition vers `state`."""
        return frozenset(
            etat for etat in self.states if state in self._successors(etat)
        )

    def coaccessible_states(self) -> FrozenSet[Hashable]:
        """Calcule l'ensemble des états coaccessibles.

        Un état est coaccessible si, depuis lui, on peut atteindre un état
        final par un chemin de longueur quelconque, éventuellement nulle.

        Retourne
        --------
        frozenset
            Les états coaccessibles, les états finaux compris.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)) : chaque état est visité une fois, et le calcul
        de ses prédécesseurs parcourt tous les états.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        coaccessibles = set(self.final_states)
        a_visiter = set(self.final_states)
        deja_visites = set()

        while a_visiter:
            etat = a_visiter.pop()
            deja_visites.add(etat)
            predecesseurs = self._predecessors(etat)
            coaccessibles |= predecesseurs
            a_visiter |= predecesseurs - deja_visites

        return frozenset(coaccessibles)

    def useful_states(self) -> FrozenSet[Hashable]:
        """Calcule l'ensemble des états utiles.

        Un état est utile s'il est à la fois accessible (atteint depuis
        l'état initial) et coaccessible (il mène à un état final).

        Retourne
        --------
        frozenset
            L'intersection des états accessibles et coaccessibles.

        Complexité
        ----------
        Dominée par `coaccessible_states` : O(|Q| * (|Q| + |E|)).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.accessible_states() & self.coaccessible_states()

    def trim(self):
        """Émonde l'automate : supprime les états non utiles.

        Un état est utile s'il est accessible et coaccessible. L'automate
        renvoyé reconnaît le même langage. L'automate d'origine n'est pas
        modifié.

        Retourne
        --------
        Automate de même type que `self`, limité aux états utiles. Il est
        en général incomplet (le puits disparaît).

        Remarque
        --------
        Si le langage est vide, aucun état n'est utile : on garde alors
        seulement l'état initial (choix provisoire, à confirmer).

        Complexité
        ----------
        Dominée par `coaccessible_states` : O(|Q| * (|Q| + |E|)).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        utiles = self.useful_states()
        if not utiles:
            utiles = frozenset({self.initial_state})
        return self._restrict_to(utiles)

    def is_complete(self) -> bool:
        """Teste si l'automate est complet.

        Un automate est complet si chaque état possède au moins une
        transition pour chaque symbole de l'alphabet.

        Retourne
        --------
        bool
            True si l'automate est complet, False sinon.

        Complexité
        ----------
        O(|Q| * |Σ|) : pour chaque état, on compare ses lettres à
        l'alphabet.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return all(
            self.input_symbols <= self._letters_from(etat)
            for etat in self.states
        )

    def complete(self):
        """Complète l'automate en ajoutant un état puits si nécessaire.

        Chaque transition manquante pointe vers le puits, qui boucle sur
        lui-même et n'est pas final : le langage reconnu ne change pas.
        L'automate d'origine n'est pas modifié.

        Retourne
        --------
        Automate complet de même type que `self`. Si `self` est déjà
        complet, on le renvoie tel quel (il est immuable).

        Complexité
        ----------
        O(|Q| * |Σ|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if self.is_complete():
            return self
        puits = "puits"
        while puits in self.states:
            puits += "_"
        return self._add_sink(puits)

    def is_accessible(self, state: Hashable) -> bool:
        """Teste si `state` est accessible depuis l'état initial.

        Paramètres
        ----------
        state : Hashable
            L'état à tester. Un état qui n'existe pas dans l'automate
            n'est pas accessible : on renvoie False.

        Retourne
        --------
        bool
            True si `state` appartient à `accessible_states()`.

        Complexité
        ----------
        O(|Q| + |E|), le coût de `accessible_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return state in self.accessible_states()

    def is_coaccessible(self, state: Hashable) -> bool:
        """Teste si `state` est coaccessible.

        Un état est coaccessible si, depuis lui, on peut atteindre un
        état final.

        Paramètres
        ----------
        state : Hashable
            L'état à tester. Un état qui n'existe pas dans l'automate
            n'est pas coaccessible : on renvoie False.

        Retourne
        --------
        bool
            True si `state` appartient à `coaccessible_states()`.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)), le coût de `coaccessible_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return state in self.coaccessible_states()

    def is_trim(self) -> bool:
        """Teste si l'automate est émondé.

        Un automate est émondé si tous ses états sont utiles, c'est-à-dire
        à la fois accessibles et coaccessibles.

        Retourne
        --------
        bool
            True si `useful_states()` contient tous les états.

        Complexité
        ----------
        O(|Q| * (|Q| + |E|)), le coût de `coaccessible_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        return self.useful_states() == self.states

    def is_empty(self) -> bool:
        """Teste si le langage reconnu est vide.

        Le langage est vide si aucun état final n'est accessible depuis
        l'état initial : aucun mot ne peut alors être accepté.

        Retourne
        --------
        bool
            True si le langage est vide.

        Complexité
        ----------
        O(|Q| + |E|), le coût de `accessible_states`.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        # final_states : automates déterministes et non déterministes
        # (l'automate généralisé a un seul `final_state`, à adapter)
        return not (self.accessible_states() & self.final_states)

    def reachable_states_from(self, state: Hashable) -> FrozenSet[Hashable]:
        """Calcule les états atteignables depuis `state`.

        C'est le parcours en profondeur de `accessible_states`, avec un
        état de départ quelconque. `state` fait toujours partie du
        résultat (chemin de longueur nulle).

        Paramètres
        ----------
        state : Hashable
            L'état de départ. Il doit appartenir à l'automate, sinon on
            lève une ValueError.

        Retourne
        --------
        frozenset
            Les états atteignables depuis `state`, `state` compris.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if state not in self.states:
            raise ValueError(f"L'état {state!r} n'existe pas dans l'automate.")
        etats_visites = set()
        pile = [state]

        while pile:
            etat = pile.pop()
            if etat not in etats_visites:
                etats_visites.add(etat)
                for successeur in self._successors(etat):
                    pile.append(successeur)

        return frozenset(etats_visites)

    def predecessors(self, state: Hashable) -> FrozenSet[Hashable]:
        """Calcule les prédécesseurs directs de `state`.

        Un état p est un prédécesseur de `state` s'il a une transition
        vers `state` (parcours inverse des transitions).

        Paramètres
        ----------
        state : Hashable
            L'état dont on cherche les prédécesseurs. Il doit appartenir
            à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        frozenset
            Les états qui ont une transition vers `state`.

        Complexité
        ----------
        O(|Q| + |E|) : on parcourt les transitions de chaque état.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if state not in self.states:
            raise ValueError(f"L'état {state!r} n'existe pas dans l'automate.")
        return self._predecessors(state)

    def predecessor_states(self, state: Hashable) -> FrozenSet[Hashable]:
        """Calcule les prédécesseurs directs de `state`.

        Un état p est un prédécesseur de `state` s'il a une transition
        vers `state` (parcours inverse des transitions). Cette méthode ne
        doit pas être confondue avec `predecessors` de la bibliothèque,
        qui génère des mots dans l'ordre lexicographique.

        Paramètres
        ----------
        state : Hashable
            L'état dont on cherche les prédécesseurs. Il doit appartenir
            à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        frozenset
            Les états qui ont une transition vers `state`.

        Complexité
        ----------
        O(|Q| + |E|) : on parcourt les transitions de chaque état.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        if state not in self.states:
            raise ValueError(f"L'état {state!r} n'existe pas dans l'automate.")
        return self._predecessors(state)

    def has_cycle(self) -> bool:
        """Teste si l'automate contient un cycle.

        On cherche un cycle dans tout le graphe de l'automate, y compris
        dans les états inaccessibles. Une boucle sur un état est un cycle,
        et les transitions epsilon comptent comme les autres.

        Retourne
        --------
        bool
            True si un cycle existe.

        Complexité
        ----------
        O(|Q| + |E|) : chaque état et chaque transition est vu une fois.

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein (parcours en profondeur).
        """
        return self._has_cycle_from_states(self.states)

    def has_cycle_from(self, state: Hashable) -> bool:
        """Teste s'il existe un cycle atteignable depuis `state`.

        Le parcours est limité à la partie de l'automate atteignable
        depuis `state` (`state` compris).

        Paramètres
        ----------
        state : Hashable
            L'état de départ. Il doit appartenir à l'automate, sinon on
            lève une ValueError.

        Retourne
        --------
        bool
            True si un cycle est atteignable depuis `state`.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein (parcours en profondeur).
        """
        if state not in self.states:
            raise ValueError(f"L'état {state!r} n'existe pas dans l'automate.")
        return self._has_cycle_from_states([state])

    def _has_cycle_from_states(self, departs, autorises=None) -> bool:
        """Cherche un cycle dans la partie atteignable depuis `departs`.

        Parcours en profondeur itératif. Un état est « en cours » tant
        qu'il est sur le chemin exploré, « terminé » quand tous ses
        successeurs ont été explorés. Retomber sur un état en cours
        signifie qu'on a trouvé un cycle. Si `autorises` est donné, le
        parcours ne passe que par ces états.
        """
        def suivants(etat):
            successeurs = self._successors(etat)
            if autorises is None:
                return successeurs
            return successeurs & autorises

        en_cours = set()
        termines = set()
        for depart in departs:
            if depart in termines:
                continue
            en_cours.add(depart)
            pile = [(depart, iter(suivants(depart)))]
            while pile:
                etat, successeurs = pile[-1]
                for suivant in successeurs:
                    if suivant in en_cours:
                        return True
                    if suivant not in termines:
                        en_cours.add(suivant)
                        pile.append((suivant, iter(suivants(suivant))))
                        break
                else:
                    pile.pop()
                    en_cours.discard(etat)
                    termines.add(etat)
        return False

    def _sorted_successors(self, state: Hashable) -> list:
        """Renvoie les successeurs de `state` dans l'ordre alphabétique.

        Un ordre fixe rend les parcours reproductibles : sans lui, l'ordre
        dépendrait de celui des ensembles, qui change d'une exécution à
        l'autre.
        """
        return sorted(self._successors(state), key=str)

    def _start_state(self, state=None) -> Hashable:
        """Renvoie l'état de départ d'un parcours.

        Sans argument, c'est l'état initial. Un état qui n'existe pas dans
        l'automate lève une ValueError.
        """
        if state is None:
            return self.initial_state
        if state not in self.states:
            raise ValueError(f"L'état {state!r} n'existe pas dans l'automate.")
        return state

    def dfs(self, state=None) -> Tuple[Hashable, ...]:
        """Parcours en profondeur itératif, avec une pile.

        Les états sont visités dans l'ordre où le parcours les rencontre
        (préordre), en explorant les successeurs dans l'ordre alphabétique.
        Seuls les états atteignables depuis `state` sont visités.

        Paramètres
        ----------
        state : Hashable, facultatif
            L'état de départ (l'état initial par défaut). Il doit
            appartenir à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        tuple
            Les états atteignables depuis `state`, dans l'ordre de visite,
            `state` en premier.

        Complexité
        ----------
        O(|Q| + |E|) : chaque état et chaque transition est vu une fois.

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein.
        """
        depart = self._start_state(state)
        visites = []
        vus = set()
        pile = [depart]
        while pile:
            etat = pile.pop()
            if etat not in vus:
                vus.add(etat)
                visites.append(etat)
                # ordre inverse : le plus petit nom sort de la pile en premier
                for suivant in reversed(self._sorted_successors(etat)):
                    pile.append(suivant)
        return tuple(visites)

    def dfs_recursive(self, state=None) -> Tuple[Hashable, ...]:
        """Parcours en profondeur récursif.

        Donne le même résultat que `dfs`. La profondeur de récursion de
        Python (environ 1000 appels) limite la taille des automates qu'on
        peut parcourir : au-delà, une RecursionError est levée.

        Paramètres
        ----------
        state : Hashable, facultatif
            L'état de départ (l'état initial par défaut). Il doit
            appartenir à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        tuple
            Les états atteignables depuis `state`, dans l'ordre de visite.

        Complexité
        ----------
        O(|Q| + |E|), avec une pile d'appels de profondeur O(|Q|).

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein.
        """
        depart = self._start_state(state)
        visites = []
        vus = set()

        def explorer(etat):
            vus.add(etat)
            visites.append(etat)
            for suivant in self._sorted_successors(etat):
                if suivant not in vus:
                    explorer(suivant)

        explorer(depart)
        return tuple(visites)

    def bfs(self, state=None) -> Tuple[Hashable, ...]:
        """Parcours en largeur, avec une file.

        On visite d'abord le départ, puis ses successeurs, puis les
        successeurs de ceux-ci, et ainsi de suite, niveau par niveau.
        Les successeurs sont pris dans l'ordre alphabétique.

        Paramètres
        ----------
        state : Hashable, facultatif
            L'état de départ (l'état initial par défaut). Il doit
            appartenir à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        tuple
            Les états atteignables depuis `state`, dans l'ordre de visite,
            `state` en premier.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein.
        """
        depart = self._start_state(state)
        visites = [depart]
        vus = {depart}
        file = deque([depart])
        while file:
            etat = file.popleft()
            for suivant in self._sorted_successors(etat):
                if suivant not in vus:
                    vus.add(suivant)
                    visites.append(suivant)
                    file.append(suivant)
        return tuple(visites)

    def bfs_levels(self, state=None) -> Tuple[FrozenSet[Hashable], ...]:
        """Parcours en largeur, regroupé par niveaux.

        Le niveau k contient les états dont le plus court chemin depuis
        `state` compte exactement k transitions. Le niveau 0 est {state}.

        Paramètres
        ----------
        state : Hashable, facultatif
            L'état de départ (l'état initial par défaut). Il doit
            appartenir à l'automate, sinon on lève une ValueError.

        Retourne
        --------
        tuple
            Un frozenset d'états par niveau, du niveau 0 au dernier niveau
            non vide.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein.
        """
        depart = self._start_state(state)
        vus = {depart}
        niveau = [depart]
        niveaux = []
        while niveau:
            niveaux.append(frozenset(niveau))
            suivants = []
            for etat in niveau:
                for suivant in self._sorted_successors(etat):
                    if suivant not in vus:
                        vus.add(suivant)
                        suivants.append(suivant)
            niveau = suivants
        return tuple(niveaux)

    def strongly_connected_components(self) -> FrozenSet[FrozenSet[Hashable]]:
        """Calcule les composantes fortement connexes (algorithme de Kosaraju).

        Deux états sont dans la même composante si chacun est atteignable
        depuis l'autre. Les composantes forment une partition des états :
        un état sans cycle forme une composante à lui seul.

        Étapes : un premier parcours en profondeur note l'ordre de fin de
        visite des états ; on parcourt ensuite le graphe inversé dans
        l'ordre inverse de cette liste, et chaque parcours donne une
        composante.

        Retourne
        --------
        frozenset
            Un frozenset d'états par composante.

        Complexité
        ----------
        O(|Q| + |E|) : deux parcours, et le graphe inversé est construit
        une seule fois.

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein (algorithme de Kosaraju).
        """
        # Étape 1 : parcours en profondeur itératif, ordre de fin de visite
        vus = set()
        ordre_fin = []
        for depart in self.states:
            if depart in vus:
                continue
            vus.add(depart)
            pile = [(depart, iter(self._successors(depart)))]
            while pile:
                etat, successeurs = pile[-1]
                for suivant in successeurs:
                    if suivant not in vus:
                        vus.add(suivant)
                        pile.append((suivant, iter(self._successors(suivant))))
                        break
                else:
                    pile.pop()
                    ordre_fin.append(etat)

        # Graphe inversé, construit une seule fois
        inverse = {etat: [] for etat in self.states}
        for etat in self.states:
            for suivant in self._successors(etat):
                inverse[suivant].append(etat)

        # Étape 2 : parcours du graphe inversé dans l'ordre de fin inverse
        affectes = set()
        composantes = []
        for depart in reversed(ordre_fin):
            if depart in affectes:
                continue
            affectes.add(depart)
            composante = set()
            pile = [depart]
            while pile:
                etat = pile.pop()
                composante.add(etat)
                for precedent in inverse[etat]:
                    if precedent not in affectes:
                        affectes.add(precedent)
                        pile.append(precedent)
            composantes.append(frozenset(composante))
        return frozenset(composantes)

    def is_strongly_connected(self) -> bool:
        """Teste si l'automate est fortement connexe.

        L'automate est fortement connexe s'il n'a qu'une seule composante :
        chaque état est atteignable depuis tous les autres.

        Retourne
        --------
        bool
            True s'il n'y a qu'une composante fortement connexe.

        Complexité
        ----------
        O(|Q| + |E|), le coût de `strongly_connected_components`.

        Références
        ----------
        Cormen, Leiserson, Rivest & Stein.
        """
        return len(self.strongly_connected_components()) == 1

    def induced_subautomaton(self, states):
        """Extrait le sous-automate induit par un ensemble d'états.

        On garde les états donnés, les transitions entre ces états
        seulement, et les états finaux qui sont gardés. L'état initial doit
        faire partie de l'ensemble. Le résultat est en général incomplet.

        Paramètres
        ----------
        states : iterable
            Les états à garder. Ils doivent tous appartenir à l'automate,
            et l'état initial doit en faire partie, sinon on lève une
            ValueError.

        Retourne
        --------
        Automate de même type que `self`, limité à ces états.

        Complexité
        ----------
        O(|Q| + |E|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        gardes = frozenset(states)
        inconnus = gardes - self.states
        if inconnus:
            raise ValueError(
                f"États inconnus : {sorted(inconnus, key=str)!r}."
            )
        if self.initial_state not in gardes:
            raise ValueError(
                "L'état initial doit appartenir au sous-automate."
            )
        return self._restrict_to(gardes)
