"""Automate généralisé : élimination d'états et conversion en expression."""

from typing import Dict, Hashable, Iterable, Optional, Tuple

from automata.fa.gnfa import GNFA

from ..regex.expressions import (
    alternative, concatenation, etoile, regex_to_string,
)
from ..regex.syntaxe import Empty, Epsilon, parse_regex
from .base import ExtendedFA
from .mixins.conversion import _cle_etat


def _eliminer_dans(table: dict, etat: Hashable) -> dict:
    """Élimine `etat` d'une table {(origine, cible): expression}.

    Pour chaque transition entrante p -> etat (étiquette a), chaque
    transition sortante etat -> r (étiquette b) et la boucle éventuelle
    etat -> etat (étiquette c), on réunit à p -> r l'expression a c* b.
    Renvoie une nouvelle table ; l'ancienne n'est pas modifiée.

    Complexité : O(|E_entrantes| * |E_sortantes|) opérations d'expressions.
    """
    boucle = etoile(table.get((etat, etat)))
    entrantes = sorted(
        ((p, n) for (p, c), n in table.items() if c == etat and p != etat),
        key=lambda x: _cle_etat(x[0]))
    sortantes = sorted(
        ((c, n) for (p, c), n in table.items() if p == etat and c != etat),
        key=lambda x: _cle_etat(x[0]))
    nouvelle = {couple: n for couple, n in table.items() if etat not in couple}
    for origine, entree in entrantes:
        for cible, sortie in sortantes:
            chemin = concatenation(concatenation(entree, boucle), sortie)
            fusion = alternative(nouvelle.get((origine, cible)), chemin)
            if fusion is not None:
                nouvelle[(origine, cible)] = fusion
    return nouvelle


def _choisir_etat(table: dict, restants: Iterable[Hashable]) -> Hashable:
    """Choisit l'état dont l'élimination crée le moins de transitions.

    Coût = (transitions entrantes) x (transitions sortantes), boucle
    exclue. Les égalités sont départagées par l'ordre naturel des noms.
    """
    def cout(etat):
        entrees = sum(1 for (p, c) in table if c == etat and p != etat)
        sorties = sum(1 for (p, c) in table if p == etat and c != etat)
        return (entrees * sorties, _cle_etat(etat))
    return min(restants, key=cout)


def _etiquette(noeud) -> Optional[str]:
    """Écrit une étiquette comme la bibliothèque : '' pour le mot vide."""
    if noeud is None:
        return None
    if isinstance(noeud, Epsilon):
        return ''
    return regex_to_string(noeud)


class ExtendedGNFA(ExtendedFA, GNFA):
    """Automate généralisé enrichi (élimination d'états, `to_regex`).

    Les étiquettes de transition sont des expressions régulières écrites
    avec `|`, `*`, `+`, `?` et les parenthèses (`''` pour le mot vide,
    `None` pour l'absence de transition).

    Les algorithmes d'analyse hérités de `ExtendedFA` (accessibles,
    émondage, ...) ne sont pas encore adaptés à ce type d'automate.
    """

    @classmethod
    def _from_table(cls, states, input_symbols, table, initial_state,
                    final_state) -> "ExtendedGNFA":
        """Méthode d'aide : construit l'automate à partir d'une table.

        Complexité : O(|Q|²).
        """
        transitions = {
            origine: {
                cible: _etiquette(table.get((origine, cible)))
                for cible in states if cible != initial_state
            }
            for origine in states if origine != final_state
        }
        return cls(
            states=set(states),
            input_symbols=input_symbols,
            transitions=transitions,
            initial_state=initial_state,
            final_state=final_state,
        )

    def _table(self) -> Dict[Tuple[Hashable, Hashable], object]:
        """Méthode d'aide : étiquettes lues comme arbres, sans les `None`.

        Lève une ValueError si une étiquette est mal formée.
        Complexité : O(somme des tailles des étiquettes).
        """
        table = {}
        for origine in sorted(self.transitions, key=_cle_etat):
            par_cible = self.transitions[origine]
            for cible in sorted(par_cible, key=_cle_etat):
                etiquette = par_cible[cible]
                if etiquette is None:
                    continue
                if etiquette == '':
                    noeud = Epsilon()
                else:
                    noeud = parse_regex(etiquette)
                if not isinstance(noeud, Empty):
                    table[(origine, cible)] = noeud
        return table

    def to_gnfa(self) -> "ExtendedGNFA":
        """Renvoie l'automate lui-même (il est déjà généralisé)."""
        return self

    def eliminate_state(self, state: Hashable) -> "ExtendedGNFA":
        """Renvoie un automate généralisé équivalent, sans l'état `state`.

        Chaque chemin p -> state -> r est remplacé par une transition
        p -> r, étiquetée a c* b (a : étiquette de p vers state, c : boucle
        sur state, b : étiquette de state vers r) et réunie à l'étiquette
        existante. Les états initial et final ne peuvent pas être éliminés.

        Paramètres
        ----------
        state : état
            L'état à éliminer.

        Retourne
        --------
        ExtendedGNFA
            Un nouvel automate qui reconnaît le même langage.
            L'automate d'origine n'est pas modifié.

        Lève
        ----
        ValueError
            Si `state` n'est pas un état, ou est l'état initial ou final.

        Complexité
        ----------
        O(|Q|²) opérations sur les expressions, plus la lecture et
        l'écriture des étiquettes.

        Références
        ----------
        Hopcroft, Motwani & Ullman, élimination d'états.
        """
        if state not in self.states:
            raise ValueError(f"{state!r} n'est pas un état de l'automate.")
        if state in (self.initial_state, self.final_state):
            raise ValueError(
                f"L'état {state!r} est initial ou final : il ne peut pas "
                "être éliminé."
            )
        table = _eliminer_dans(self._table(), state)
        return type(self)._from_table(
            self.states - {state}, self.input_symbols, table,
            self.initial_state, self.final_state,
        )

    def to_regex(self, order: Optional[Iterable[Hashable]] = None) -> str:
        """Renvoie l'expression régulière du langage de l'automate.

        On élimine tous les états sauf l'initial et le final ; l'étiquette
        qui reste entre eux est l'expression. Cette méthode remplace celle
        de la bibliothèque : l'expression est simplifiée (`ε`, `∅`, doublons)
        et écrite dans la syntaxe de `automata_extensions.regex`, avec `ε`
        pour le mot vide et `∅` pour le langage vide.

        Paramètres
        ----------
        order : itérable d'états, optionnel
            L'ordre d'élimination des états autres que l'initial et le
            final. Par défaut, on choisit à chaque fois l'état dont
            l'élimination crée le moins de transitions.

        Retourne
        --------
        str
            L'expression régulière.

        Lève
        ----
        ValueError
            Si `order` ne contient pas exactement les états à éliminer.

        Complexité
        ----------
        O(|Q|³) opérations sur les expressions ; leur taille peut croître
        de façon exponentielle dans le pire cas.

        Références
        ----------
        Hopcroft, Motwani & Ullman, élimination d'états.
        """
        internes = [e for e in self.states
                    if e not in (self.initial_state, self.final_state)]
        if order is None:
            ordre = None
        else:
            ordre = list(order)
            if len(ordre) != len(internes) or set(ordre) != set(internes):
                raise ValueError(
                    "`order` doit contenir exactement une fois chaque état "
                    "autre que l'état initial et l'état final."
                )
        table = self._table()
        restants = set(internes)
        while restants:
            etat = ordre.pop(0) if ordre is not None else _choisir_etat(
                table, restants)
            table = _eliminer_dans(table, etat)
            restants.discard(etat)
        noeud = table.get((self.initial_state, self.final_state))
        return '∅' if noeud is None else regex_to_string(noeud)
