"""Grammaire régulière (linéaire à droite) et conversion en automate.

Les règles ont l'une des trois formes :
    A -> aB   (lire a, puis continuer avec B)
    A -> a    (lire a et s'arrêter)
    A -> ε    (s'arrêter)
où A et B sont des non-terminaux et a un terminal (un caractère).
"""

from dataclasses import dataclass, field
from typing import FrozenSet, Hashable, List, Optional, Tuple

from ..fa.mixins.conversion import _cle_etat
from ..fa.mixins.export import _nom_affichage
from .tree import Leaf, Node, ParseTree

# Une règle : (non-terminal de gauche, terminal ou '' pour ε,
#              non-terminal de droite ou None).
Regle = Tuple[Hashable, str, Optional[Hashable]]


def _cle_regle(regle: Regle):
    """Clé de tri d'une règle : terminaux triés, ε en dernier, et à terminal
    égal la règle finale A -> a avant A -> aB (puis ordre naturel de B)."""
    _, terminal, droite = regle
    return (terminal == '', terminal, droite is not None,
            _cle_etat(droite) if droite is not None else ())


def _ecrire_forme(prefixe: str, non_terminal: Hashable) -> str:
    """Forme de phrase « prefixe + non-terminal » (espace si le nom du
    non-terminal a plusieurs caractères)."""
    nom = _nom_affichage(non_terminal)
    return prefixe + (nom if len(nom) == 1 or not prefixe else ' ' + nom)


@dataclass(frozen=True)
class RegularGrammar:
    """Grammaire régulière linéaire à droite (immuable).

    Paramètres
    ----------
    non_terminals : ensemble d'objets hachables
        Les non-terminaux.
    terminals : ensemble de caractères
        Les terminaux.
    productions : ensemble de triplets (gauche, terminal, droite)
        Les règles. (A, 'a', B) est A -> aB ; (A, 'a', None) est A -> a ;
        (A, '', None) est A -> ε.
    start_symbol : non-terminal
        L'axiome.

    Lève
    ----
    ValueError
        Si l'axiome ou un non-terminal d'une règle est inconnu, si un
        terminal n'est pas un caractère de `terminals`, ou si une règle
        n'a pas l'une des trois formes ci-dessus.
    """

    non_terminals: FrozenSet[Hashable]
    terminals: FrozenSet[str]
    productions: FrozenSet[Regle]
    start_symbol: Hashable
    _index: dict = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        non_terminaux = frozenset(self.non_terminals)
        terminaux = frozenset(self.terminals)
        regles = frozenset(self.productions)
        if self.start_symbol not in non_terminaux:
            raise ValueError(
                f"L'axiome {self.start_symbol!r} n'est pas un non-terminal.")
        if any(len(t) != 1 for t in terminaux):
            raise ValueError("Chaque terminal doit être un seul caractère.")
        index = {nt: set() for nt in non_terminaux}
        for regle in regles:
            if len(regle) != 3:
                raise ValueError(f"Règle mal formée : {regle!r}.")
            gauche, terminal, droite = regle
            if gauche not in non_terminaux:
                raise ValueError(
                    f"{gauche!r} n'est pas un non-terminal "
                    f"(règle {regle!r}).")
            if terminal == '':
                if droite is not None:
                    raise ValueError(
                        f"Une règle en ε n'a pas de suite : {regle!r}.")
            elif terminal not in terminaux:
                raise ValueError(
                    f"{terminal!r} n'est pas un terminal (règle {regle!r}).")
            if droite is not None and droite not in non_terminaux:
                raise ValueError(
                    f"{droite!r} n'est pas un non-terminal "
                    f"(règle {regle!r}).")
            index[gauche].add((terminal, droite))
        object.__setattr__(self, 'non_terminals', non_terminaux)
        object.__setattr__(self, 'terminals', terminaux)
        object.__setattr__(self, 'productions', regles)
        object.__setattr__(
            self, '_index', {nt: frozenset(r) for nt, r in index.items()})

    def rules_of(
        self, non_terminal: Hashable
    ) -> FrozenSet[Tuple[str, Optional[Hashable]]]:
        """Renvoie les membres droits des règles de `non_terminal`, sous la
        forme (terminal, non-terminal suivant ou None).

        Complexité : O(1).
        """
        return self._index[non_terminal]

    def generates(self, mot: str) -> bool:
        """Indique si la grammaire engendre `mot`.

        On avance dans le mot en gardant l'ensemble des non-terminaux
        possibles (comme la simulation d'un automate non déterministe).

        Complexité
        ----------
        O(|mot| * |P|), |P| étant le nombre de règles.
        """
        longueur = len(mot)
        courants = {self.start_symbol}
        for i, lettre in enumerate(mot):
            suivants = set()
            for non_terminal in courants:
                for terminal, droite in self._index[non_terminal]:
                    if terminal != lettre:
                        continue
                    if droite is None:
                        if i == longueur - 1:
                            return True
                    else:
                        suivants.add(droite)
            courants = suivants
            if not courants:
                return False
        return any(('', None) in self._index[nt] for nt in courants)

    def _atteignables(self, mot: str) -> List[set]:
        """`bons[i]` : les non-terminaux qui peuvent produire `mot[i:]`.

        Calcul de droite à gauche. Complexité : O(|mot| * |P|).
        """
        n = len(mot)
        bons = [set() for _ in range(n + 1)]
        bons[n] = {nt for nt in self.non_terminals
                   if ('', None) in self._index[nt]}
        for i in range(n - 1, -1, -1):
            for nt in self.non_terminals:
                for terminal, droite in self._index[nt]:
                    if terminal != mot[i]:
                        continue
                    if (droite is None and i == n - 1) or \
                            (droite is not None and droite in bons[i + 1]):
                        bons[i].add(nt)
                        break
        return bons

    def derivation(self, mot: str) -> Optional[List[Regle]]:
        """Renvoie la liste des règles qui dérivent `mot` à partir de
        l'axiome, ou None si la grammaire n'engendre pas `mot`.

        Si plusieurs dérivations existent, on choisit toujours la première
        règle dans l'ordre de `to_text` : le résultat est le même à chaque
        lancement.

        Complexité : O(|mot| * |P|).
        """
        n = len(mot)
        bons = self._atteignables(mot)
        if self.start_symbol not in bons[0]:
            return None
        regles: List[Regle] = []
        courant = self.start_symbol
        for i in range(n):
            choix = sorted(
                ((courant,) + r for r in self._index[courant]), key=_cle_regle)
            for regle in choix:
                _, terminal, droite = regle
                if terminal != mot[i]:
                    continue
                if (droite is None and i == n - 1) or \
                        (droite is not None and droite in bons[i + 1]):
                    regles.append(regle)
                    courant = droite
                    break
        if courant is not None:
            regles.append((courant, '', None))
        return regles

    def derive(self, mot: str) -> Optional[List[str]]:
        """Renvoie les formes de phrase successives de l'axiome jusqu'à `mot`
        (None si `mot` n'est pas engendré).

        Exemple : pour S -> aS | bA et A -> ε, `derive('ab')` donne
        ``['S', 'aS', 'abA', 'ab']`` (le mot vide s'écrit « ε »).

        Complexité : O(|mot| * |P|) pour trouver la dérivation, puis
        O(|mot|^2) pour écrire les formes.
        """
        regles = self.derivation(mot)
        if regles is None:
            return None
        formes = [_ecrire_forme('', self.start_symbol)]
        prefixe = ''
        for _, terminal, droite in regles:
            prefixe += terminal
            if droite is None:
                formes.append(prefixe or 'ε')
            else:
                formes.append(_ecrire_forme(prefixe, droite))
        return formes

    def leftmost_derivation(self, mot: str) -> Optional[List[str]]:
        """Dérivation gauche : identique à `derive`, car une grammaire
        linéaire à droite n'a qu'un seul non-terminal à chaque étape."""
        return self.derive(mot)

    def rightmost_derivation(self, mot: str) -> Optional[List[str]]:
        """Dérivation droite : identique à `derive` (un seul non-terminal
        à chaque étape)."""
        return self.derive(mot)

    def parse(self, mot: str) -> Optional[ParseTree]:
        """Renvoie un arbre de dérivation de `mot` (None s'il n'est pas
        engendré).

        Une règle A -> aB donne un nœud A d'enfants `a` et le sous-arbre de B ;
        A -> a donne un nœud A d'enfant `a` ; A -> ε donne un nœud A d'enfant
        la feuille `ε`. L'arbre est celui de `derivation(mot)`.

        Complexité : O(|mot| * |P|).
        """
        regles = self.derivation(mot)
        if regles is None:
            return None
        arbre = None
        for gauche, terminal, droite in reversed(regles):
            if droite is not None:
                arbre = Node(gauche, (Leaf(terminal), arbre))
            else:
                arbre = Node(gauche, (Leaf(terminal or 'ε'),))
        return ParseTree(arbre)

    def count_derivations(self, mot: str) -> int:
        """Compte les arbres de dérivation (différents) de `mot` ; 0 si le
        mot n'est pas engendré. Une valeur supérieure à 1 montre que la
        grammaire est ambiguë.

        Complexité : O(|mot| * |P|) opérations sur des entiers.
        """
        n = len(mot)
        nombres = {nt: 1 if ('', None) in self._index[nt] else 0
                   for nt in self.non_terminals}
        for i in range(n - 1, -1, -1):
            precedents = nombres
            nombres = {}
            for nt in self.non_terminals:
                total = 0
                for terminal, droite in self._index[nt]:
                    if terminal != mot[i]:
                        continue
                    if droite is None:
                        total += 1 if i == n - 1 else 0
                    else:
                        total += precedents[droite]
                nombres[nt] = total
        return nombres[self.start_symbol]

    def to_text(self) -> str:
        """Écrit la grammaire, une ligne par non-terminal.

        L'axiome est écrit en premier, les autres non-terminaux dans l'ordre
        naturel de leurs noms, et les règles de chaque ligne dans l'ordre :
        terminaux triés, puis ε. Un non-terminal sans règle s'écrit « ∅ ».
        Le texte est identique d'un lancement à l'autre.

        Exemple : ``S -> aS | bA`` puis ``A -> ε``.

        Complexité : O(|P| log |P|).
        """
        def ecrire(terminal, droite):
            if terminal == '':
                return 'ε'
            if droite is None:
                return terminal
            nom = _nom_affichage(droite)
            return terminal + (nom if len(nom) == 1 else ' ' + nom)

        autres = sorted(self.non_terminals - {self.start_symbol},
                        key=_cle_etat)
        lignes = []
        for nt in [self.start_symbol] + autres:
            regles = sorted(
                self._index[nt], key=lambda r: _cle_regle((nt,) + r))
            membres = ' | '.join(ecrire(t, d) for t, d in regles) or '∅'
            lignes.append(f'{_nom_affichage(nt)} -> {membres}')
        return '\n'.join(lignes) + '\n'

    def __str__(self) -> str:
        return self.to_text()

    def to_nfa(self):
        """Construit l'automate non déterministe équivalent.

        Les états sont les non-terminaux (plus un état final supplémentaire,
        nommé « fin », s'il y a des règles A -> a ; des « _ » sont ajoutés
        si ce nom est pris). Chaque règle A -> aB donne la transition
        A -a-> B, chaque règle A -> a la transition A -a-> fin, et chaque
        non-terminal A avec une règle A -> ε est final. L'état initial est
        l'axiome.

        Retourne
        --------
        ExtendedNFA
            Un automate sans transition epsilon, qui reconnaît le langage de
            la grammaire.

        Complexité
        ----------
        O(|N| + |P|).

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        from ..fa.nfa import ExtendedNFA

        fin = 'fin'
        while fin in self.non_terminals:
            fin += '_'
        transitions = {nt: {} for nt in self.non_terminals}
        finals = set()
        utilise_fin = False
        for gauche, terminal, droite in self.productions:
            if terminal == '':
                finals.add(gauche)
                continue
            cible = fin if droite is None else droite
            utilise_fin = utilise_fin or droite is None
            transitions[gauche].setdefault(terminal, set()).add(cible)
        etats = set(self.non_terminals)
        if utilise_fin:
            etats.add(fin)
            transitions[fin] = {}
            finals.add(fin)
        return ExtendedNFA(
            states=etats,
            input_symbols=self.terminals,
            transitions=transitions,
            initial_state=self.start_symbol,
            final_states=finals,
        )
