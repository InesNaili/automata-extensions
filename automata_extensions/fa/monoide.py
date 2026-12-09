"""Monoïde de transition d'un automate : les fonctions induites par les mots.

Un mot u induit sur les états d'un automate complet la fonction
f_u : q -> état atteint en lisant u depuis q. L'ensemble de ces fonctions,
avec la composition « d'abord u, puis v » (f_uv = f_v ∘ f_u), est un monoïde
dont l'élément neutre est f_ε. Quand l'automate est le minimal complet du
langage L, c'est le monoïde syntaxique de L.
"""

from types import MappingProxyType
from typing import Dict, Hashable, Iterable, Iterator, Mapping, Tuple


class TransitionMonoid:
    """Monoïde de transition d'un automate complet (immuable).

    Chaque élément est désigné par son représentant : le plus petit mot
    (le plus court, puis le premier dans l'ordre alphabétique) qui induit
    la même fonction. Le mot vide représente toujours l'élément neutre.
    """

    __slots__ = ('_etats', '_lettres', '_delta', '_elements', '_mot_de_image')

    def __init__(
        self,
        states: Iterable[Hashable],
        input_symbols: Iterable[str],
        transitions: Mapping[Hashable, Mapping[str, Hashable]],
    ) -> None:
        """Construit le monoïde par un parcours en largeur des mots.

        Paramètres
        ----------
        states : itérable d'états
            Les états, dans l'ordre où on veut écrire les images (une
            fonction s'écrit comme le tuple des images des états, dans cet
            ordre).
        input_symbols : itérable de lettres
            L'alphabet.
        transitions : {état: {lettre: état}}
            La fonction de transition, qui doit être complète.

        Lève
        ----
        ValueError
            Si les transitions ne sont pas complètes, ou mènent à un
            objet qui n'est pas un état.

        Complexité
        ----------
        O(|M| * |Σ| * |Q|), où |M| est le nombre d'éléments du monoïde
        (au pire |Q|^|Q|).
        """
        etats = tuple(states)
        connus = set(etats)
        lettres = tuple(sorted(input_symbols, key=str))
        delta = {}
        for etat in etats:
            delta[etat] = {}
            for lettre in lettres:
                try:
                    cible = transitions[etat][lettre]
                except KeyError:
                    raise ValueError(
                        f"Transition manquante : ({etat!r}, {lettre!r}). "
                        "L'automate doit être complet."
                    ) from None
                if cible not in connus:
                    raise ValueError(
                        f"{cible!r} (cible de ({etat!r}, {lettre!r})) n'est "
                        "pas un état."
                    )
                delta[etat][lettre] = cible
        elements = {'': etats}
        mot_de_image = {etats: ''}
        file = [('', etats)]
        for mot, image in file:                    # file qui s'allonge
            for lettre in lettres:
                suivante = tuple(delta[e][lettre] for e in image)
                if suivante not in mot_de_image:
                    mot_de_image[suivante] = mot + lettre
                    elements[mot + lettre] = suivante
                    file.append((mot + lettre, suivante))
        for nom, valeur in (
            ('_etats', etats), ('_lettres', lettres), ('_delta', delta),
            ('_elements', MappingProxyType(elements)),
            ('_mot_de_image', mot_de_image),
        ):
            object.__setattr__(self, nom, valeur)

    def __setattr__(self, nom, valeur):
        raise AttributeError("TransitionMonoid est immuable.")

    @property
    def states(self) -> Tuple[Hashable, ...]:
        """Les états, dans l'ordre utilisé pour écrire les images."""
        return self._etats

    @property
    def input_symbols(self) -> Tuple[str, ...]:
        """L'alphabet, trié."""
        return self._lettres

    @property
    def elements(self) -> Mapping[str, Tuple[Hashable, ...]]:
        """{représentant: image}, dans l'ordre longueur puis alphabétique."""
        return self._elements

    @property
    def identity(self) -> str:
        """Le représentant de l'élément neutre : le mot vide."""
        return ''

    def __len__(self) -> int:
        return len(self._elements)

    def __iter__(self) -> Iterator[str]:
        return iter(self._elements)

    def __repr__(self) -> str:
        return f"TransitionMonoid({len(self)} éléments : {list(self)!r})"

    def image(self, mot: str) -> Tuple[Hashable, ...]:
        """Renvoie la fonction induite par `mot`, comme tuple d'images.

        Lève une ValueError si une lettre n'est pas dans l'alphabet.

        Complexité : O(|mot| * |Q|).
        """
        image = self._etats
        for lettre in mot:
            if lettre not in self._lettres:
                raise ValueError(
                    f"La lettre {lettre!r} n'est pas dans l'alphabet.")
            image = tuple(self._delta[e][lettre] for e in image)
        return image

    def representative(self, mot: str) -> str:
        """Renvoie le représentant de l'élément induit par `mot`.

        Complexité : O(|mot| * |Q|).
        """
        return self._mot_de_image[self.image(mot)]

    def product(self, u: str, v: str) -> str:
        """Renvoie le représentant du produit u·v (d'abord u, puis v).

        Complexité : O((|u| + |v|) * |Q|).
        """
        return self.representative(u + v)

    def multiplication_table(self) -> Dict[Tuple[str, str], str]:
        """Renvoie la table de multiplication {(u, v): représentant de uv}.

        Complexité : O(|M|² * |Q|).
        """
        return {(u, v): self.product(u, v) for u in self for v in self}

    def is_commutative(self) -> bool:
        """Teste si uv = vu pour tous les éléments.

        Le monoïde est engendré par les lettres : il suffit de tester les
        couples de lettres.

        Complexité : O(|Σ|² * |Q|).
        """
        return all(
            self.image(a + b) == self.image(b + a)
            for a in self._lettres for b in self._lettres
        )

    def idempotents(self) -> Tuple[str, ...]:
        """Renvoie les représentants des idempotents (e·e = e).

        Complexité : O(|M| * |Q|).
        """
        return tuple(e for e in self if self.product(e, e) == e)
