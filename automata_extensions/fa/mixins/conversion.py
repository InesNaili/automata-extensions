"""Conversion d'un automate en automate généralisé, puis en expression."""

from typing import Hashable, Iterable, Optional

from ...regex.equations import resoudre_systeme
from ...regex.expressions import alternative, regex_to_string
from ...regex.syntaxe import Epsilon, Symbol
from .export import _cle_naturelle, _nom_affichage


def _cle_etat(etat: Hashable):
    """Clé de tri reproductible pour des états de types quelconques."""
    nom = _nom_affichage(etat)
    return (_cle_naturelle(nom), nom, type(etat).__name__)


def _nom_libre(etats, base: str) -> str:
    """Renvoie `base`, avec des « _ » ajoutés tant que le nom est pris."""
    nom = base
    while nom in etats:
        nom += '_'
    return nom


class ConversionMixin:
    """Conversion d'un automate fini en automate généralisé et en regex."""

    def _verifier_alphabet(self) -> None:
        """Méthode d'aide : lève une ValueError si un symbole a 0 ou 2+
        caractères (les expressions régulières lisent des lettres)."""
        if any(len(lettre) != 1 for lettre in self.input_symbols):
            raise ValueError(
                "Chaque symbole de l'alphabet doit avoir un seul caractère."
            )

    def to_gnfa(self):
        """Renvoie l'automate généralisé équivalent (forme normalisée).

        On ajoute un nouvel état initial « debut », sans transition
        entrante, avec une transition epsilon vers l'ancien état initial,
        et un nouvel état final « fin », sans transition sortante, atteint
        par epsilon depuis chaque ancien état final (les noms prennent des
        « _ » s'ils sont déjà pris). Les lettres de plusieurs transitions
        entre deux mêmes états sont réunies : a et b donnent `a|b`.
        L'automate obtenu a, comme celui de la bibliothèque, une entrée
        pour chaque couple (origine, cible) autorisé, `None` signalant
        l'absence de transition.

        Retourne
        --------
        ExtendedGNFA
            Un nouvel automate. L'original n'est pas modifié.

        Lève
        ----
        ValueError
            Si un symbole de l'alphabet n'a pas exactement un caractère.

        Complexité
        ----------
        O(|Q|² + |E| log |E|) : la table complète a |Q|² cases.
        """
        from ..gnfa import ExtendedGNFA

        self._verifier_alphabet()
        debut = _nom_libre(self.states, 'debut')
        fin = _nom_libre(self.states, 'fin')
        table = {}

        def ajouter(origine, cible, noeud):
            table[(origine, cible)] = alternative(
                table.get((origine, cible)), noeud)

        ajouter(debut, self.initial_state, Epsilon())
        for final in sorted(self.final_states, key=_cle_etat):
            ajouter(final, fin, Epsilon())
        aretes = self._aretes_etiquetees()
        for origine, cible in sorted(
                aretes, key=lambda c: (_cle_etat(c[0]), _cle_etat(c[1]))):
            # Le mot vide en dernier : a, b puis ε donne (a|b)?.
            for lettre in sorted(aretes[(origine, cible)],
                                 key=lambda x: (x == '', x)):
                ajouter(origine, cible,
                        Epsilon() if lettre == '' else Symbol(lettre))
        return ExtendedGNFA._from_table(
            set(self.states) | {debut, fin}, self.input_symbols, table,
            debut, fin,
        )

    def to_regex(self, order: Optional[Iterable[Hashable]] = None) -> str:
        """Renvoie une expression régulière équivalente à l'automate.

        On passe par l'automate généralisé (`to_gnfa`), puis on élimine les
        états un par un (`ExtendedGNFA.to_regex`).
        Cette méthode ne remplace rien dans la bibliothèque : l'automate
        déterministe et l'automate non déterministe n'ont pas de `to_regex`.

        Paramètres
        ----------
        order : itérable d'états, optionnel
            L'ordre d'élimination des états de l'automate (les deux états
            ajoutés ne comptent pas). Par défaut, on choisit à chaque fois
            l'état dont l'élimination crée le moins de transitions.

        Retourne
        --------
        str
            Expression dans la syntaxe de `automata_extensions.regex`
            (`ε` pour le mot vide, `∅` pour le langage vide).

        Complexité
        ----------
        O(|Q|³) opérations sur les expressions ; la taille des expressions
        peut croître de façon exponentielle dans le pire cas.

        Références
        ----------
        Hopcroft, Motwani & Ullman, élimination d'états.
        """
        return self.to_gnfa().to_regex(order)

    def to_regex_arden(
        self, order: Optional[Iterable[Hashable]] = None
    ) -> str:
        """Renvoie une expression régulière équivalente, par le lemme d'Arden.

        On écrit une équation par état : X_q = Σ a·X_r (pour chaque
        transition q -a-> r), plus ε si q est final. X_q est le langage des
        mots qui mènent de q à un état final. On résout le système avec
        `resoudre_systeme` (lemme d'Arden et substitutions), et le langage
        de l'automate est la solution X_initial.

        Paramètres
        ----------
        order : itérable d'états, optionnel
            L'ordre dans lequel on traite les inconnues : tous les états de
            l'automate, une seule fois chacun. Par défaut, l'ordre naturel
            des noms (q2 avant q10).

        Retourne
        --------
        str
            Expression dans la syntaxe de `automata_extensions.regex`
            (`ε` pour le mot vide, `∅` pour le langage vide).

        Lève
        ----
        ValueError
            Si un symbole de l'alphabet n'a pas un seul caractère, ou si
            `order` ne contient pas exactement les états de l'automate.

        Complexité
        ----------
        O(|Q|³) opérations sur les expressions ; leur taille peut croître
        de façon exponentielle dans le pire cas.

        Références
        ----------
        Arden (1961) ; Hopcroft, Motwani & Ullman.
        """
        self._verifier_alphabet()
        if order is None:
            ordre = sorted(self.states, key=_cle_etat)
        else:
            ordre = list(order)
            if (len(ordre) != len(self.states)
                    or set(ordre) != set(self.states)):
                raise ValueError(
                    "`order` doit contenir exactement une fois chaque état "
                    "de l'automate."
                )
        coefficients = {}
        aretes = self._aretes_etiquetees()
        for couple in sorted(
                aretes, key=lambda c: (_cle_etat(c[0]), _cle_etat(c[1]))):
            for lettre in sorted(aretes[couple],
                                 key=lambda x: (x == '', x)):
                coefficients[couple] = alternative(
                    coefficients.get(couple),
                    Epsilon() if lettre == '' else Symbol(lettre))
        constantes = {etat: Epsilon() for etat in self.final_states}
        noeud = resoudre_systeme(ordre, coefficients, constantes)[
            self.initial_state]
        return '∅' if noeud is None else regex_to_string(noeud)

    def to_grammar(self):
        """Renvoie la grammaire régulière équivalente à l'automate.

        Les états deviennent les non-terminaux et l'état initial l'axiome.
        Chaque transition q -a-> r donne la règle q -> a r, et chaque état
        final q donne la règle q -> ε. Un automate avec des transitions
        epsilon est d'abord converti en un automate sans transition epsilon
        (`remove_epsilon_transitions`).

        Retourne
        --------
        RegularGrammar
            La grammaire, qui engendre le langage de l'automate.
            L'automate d'origine n'est pas modifié.

        Lève
        ----
        ValueError
            Si un symbole de l'alphabet n'a pas exactement un caractère.

        Complexité
        ----------
        O(|Q| + |E|), plus le coût de la suppression des transitions
        epsilon s'il y en a.

        Références
        ----------
        Hopcroft, Motwani & Ullman.
        """
        from ...grammar.regular import RegularGrammar

        aretes = self._aretes_etiquetees()
        if any('' in lettres for lettres in aretes.values()):
            return self.remove_epsilon_transitions().to_grammar()
        self._verifier_alphabet()
        regles = {
            (origine, lettre, cible)
            for (origine, cible), lettres in aretes.items()
            for lettre in lettres
        }
        regles |= {(final, '', None) for final in self.final_states}
        return RegularGrammar(
            non_terminals=self.states,
            terminals=self.input_symbols,
            productions=regles,
            start_symbol=self.initial_state,
        )
