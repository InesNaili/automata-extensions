"""Export des automates : texte DOT, code TikZ, fichiers SVG et PDF.

Tout est produit en Python pur, sauf `export_svg` et `export_pdf` qui
appellent le programme `dot` de Graphviz. Le mixin ne dépend que de ce que
fournit chaque type d'automate : `states`, `initial_state`, `final_states`
et `_aretes_etiquetees()`.
"""

import math
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Hashable, List, Tuple, Union

Chemin = Union[str, Path]

_SPECIAUX_LATEX = {
    '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '_': r'\_',
    '%': r'\%', '&': r'\&', '#': r'\#', '$': r'\$', '^': r'\^{}',
    '~': r'\~{}',
}


def _nom_affichage(etat: Hashable) -> str:
    """Nom lisible et reproductible d'un état.

    Les ensembles sont écrits dans l'ordre (un `frozenset` n'a pas d'ordre
    stable d'un lancement à l'autre), par exemple ``{q0, q1}``.
    """
    if isinstance(etat, (set, frozenset)):
        noms = sorted((_nom_affichage(e) for e in etat), key=_cle_naturelle)
        return '{' + ', '.join(noms) + '}'
    if isinstance(etat, tuple):
        return '(' + ', '.join(_nom_affichage(e) for e in etat) + ')'
    return str(etat)


def _cle_naturelle(texte: str) -> list:
    """Clé de tri « naturel » : q2 avant q10."""
    return [(0, int(p)) if p.isdigit() else (1, p)
            for p in re.split(r'(\d+)', texte) if p != '']


def _echapper_dot(texte: str) -> str:
    return texte.replace('\\', '\\\\').replace('"', '\\"')


def _echapper_latex(texte: str) -> str:
    return ''.join(_SPECIAUX_LATEX.get(c, c) for c in texte)


def convertir_dot(texte_dot: str, chemin: Chemin, format_sortie: str) -> None:
    """Convertit un texte DOT en fichier (`svg`, `pdf`...) avec Graphviz.

    Lève une RuntimeError si le programme `dot` est introuvable ou échoue.
    Sert à tous les objets qui savent produire du DOT (automates, arbres).

    Complexité : celle de `dot`.
    """
    programme = shutil.which('dot')
    if programme is None:
        raise RuntimeError(
            "Graphviz est introuvable : le programme `dot` doit être "
            "installé et présent dans le PATH."
        )
    resultat = subprocess.run(
        [programme, f'-T{format_sortie}', '-o', str(chemin)],
        input=texte_dot.encode('utf-8'),
        capture_output=True,
    )
    if resultat.returncode != 0:
        raise RuntimeError(
            "Graphviz a échoué : "
            + resultat.stderr.decode('utf-8', errors='replace')
        )


class ExportMixin:
    """Export d'un automate vers DOT, TikZ, SVG et PDF."""

    def _plan_export(self) -> Tuple[list, Dict, Dict, List]:
        """Prépare l'export : états ordonnés, noms, numéros et arêtes.

        Les états sont triés par nom d'affichage (ordre naturel), puis
        numérotés 0, 1, 2... Les arêtes sont des triplets
        (numéro de l'origine, numéro de la cible, étiquettes triées), triés
        par numéros. Le résultat ne dépend donc pas de l'ordre interne des
        ensembles et dictionnaires.
        """
        noms = {e: _nom_affichage(e) for e in self.states}
        ordre = sorted(
            self.states,
            key=lambda e: (_cle_naturelle(noms[e]), noms[e], type(e).__name__),
        )
        index = {e: i for i, e in enumerate(ordre)}
        aretes = sorted(
            (
                (index[origine], index[cible],
                 sorted('ε' if lettre == '' else lettre for lettre in lettres))
                for (origine, cible), lettres
                in self._aretes_etiquetees().items()
            ),
            key=lambda arete: (arete[0], arete[1]),
        )
        return ordre, noms, index, aretes

    def to_dot(self) -> str:
        """Renvoie la description Graphviz (langage DOT) de l'automate.

        Les états finaux sont en double cercle, une flèche arrive sur
        l'état initial, et les transitions qui relient les mêmes deux
        états sont fusionnées en une seule arête (étiquette ``a,b``). Les
        transitions epsilon sont étiquetées ``ε``.

        Retourne
        --------
        str
            Le texte DOT, identique d'un lancement à l'autre.

        Complexité
        ----------
        O(|Q| log |Q| + |E| log |E|), à cause des tris qui rendent le
        résultat reproductible.
        """
        ordre, noms, index, aretes = self._plan_export()
        lignes = [
            'digraph automate {',
            '    rankdir=LR;',
            '    debut [shape=point];',
        ]
        for i, etat in enumerate(ordre):
            forme = 'doublecircle' if etat in self.final_states else 'circle'
            nom = _echapper_dot(noms[etat])
            lignes.append(f'    n{i} [label="{nom}", shape={forme}];')
        lignes.append(f'    debut -> n{index[self.initial_state]};')
        for origine, cible, lettres in aretes:
            etiquette = _echapper_dot(','.join(lettres))
            lignes.append(
                f'    n{origine} -> n{cible} [label="{etiquette}"];')
        lignes.append('}')
        return '\n'.join(lignes) + '\n'

    def to_tikz(self, complet: bool = False) -> str:
        """Renvoie le code TikZ de l'automate (bibliothèque `automata`).

        Les états sont placés sur une grille, dans l'ordre naturel de leurs
        noms (3 cm entre colonnes, 2,5 cm entre lignes). Deux transitions
        en sens inverse sont courbées (`bend left`) et une boucle est
        dessinée au-dessus de l'état. Pour un grand automate, un export
        Graphviz (`export_svg`, `export_pdf`) placera mieux les états.

        Paramètres
        ----------
        complet : bool, défaut False
            Si vrai, renvoie un document LaTeX complet (classe
            `standalone`) qu'on peut compiler directement. Sinon, renvoie
            seulement l'environnement `tikzpicture`, qui demande
            ``\\usetikzlibrary{automata}`` dans le préambule.

        Retourne
        --------
        str
            Le code TikZ.

        Complexité
        ----------
        O(|Q| log |Q| + |E| log |E|).
        """
        ordre, noms, _, aretes = self._plan_export()
        colonnes = math.isqrt(len(ordre) - 1) + 1 if ordre else 1
        lignes = [r"\begin{tikzpicture}[->, >=stealth', auto, initial text=]"]
        for i, etat in enumerate(ordre):
            ligne, colonne = divmod(i, colonnes)
            options = ['state']
            if etat == self.initial_state:
                options.append('initial')
            if etat in self.final_states:
                options.append('accepting')
            x = 3.0 * colonne
            y = 0.0 - 2.5 * ligne
            lignes.append(
                f"  \\node[{', '.join(options)}] (n{i}) at ({x:g}, {y:g}) "
                "{" + _echapper_latex(noms[etat]) + "};"
            )
        if aretes:
            existantes = {(o, c) for o, c, _ in aretes}
            lignes.append(r'  \path')
            for k, (origine, cible, lettres) in enumerate(aretes):
                if origine == cible:
                    option = '[loop above]'
                elif (cible, origine) in existantes:
                    option = '[bend left]'
                else:
                    option = ''
                etiquette = ','.join(
                    r'$\varepsilon$' if lettre == 'ε'
                    else _echapper_latex(lettre)
                    for lettre in lettres
                )
                fin = ';' if k == len(aretes) - 1 else ''
                lignes.append(
                    f'    (n{origine}) edge{option} node {{{etiquette}}} '
                    f'(n{cible}){fin}'
                )
        lignes.append(r'\end{tikzpicture}')
        corps = '\n'.join(lignes) + '\n'
        if not complet:
            return corps
        return (
            '\\documentclass[tikz, border=5pt]{standalone}\n'
            '\\usetikzlibrary{automata}\n'
            '\\begin{document}\n' + corps + '\\end{document}\n'
        )

    def export_dot(self, chemin: Chemin) -> None:
        """Écrit la description DOT dans le fichier `chemin` (UTF-8).

        Complexité : celle de `to_dot`.
        """
        Path(chemin).write_text(self.to_dot(), encoding='utf-8')

    def export_tikz(self, chemin: Chemin, complet: bool = False) -> None:
        """Écrit le code TikZ dans le fichier `chemin` (UTF-8).

        Paramètres : voir `to_tikz`. Complexité : celle de `to_tikz`.
        """
        Path(chemin).write_text(self.to_tikz(complet), encoding='utf-8')

    def export_svg(self, chemin: Chemin) -> None:
        """Écrit le dessin de l'automate au format SVG.

        Lève une RuntimeError si Graphviz (programme `dot`) est introuvable
        ou échoue. Complexité : celle de `to_dot`, plus le temps de `dot`.
        """
        self._exporter_avec_dot(chemin, 'svg')

    def export_pdf(self, chemin: Chemin) -> None:
        """Écrit le dessin de l'automate au format PDF.

        Lève une RuntimeError si Graphviz (programme `dot`) est introuvable
        ou échoue. Complexité : celle de `to_dot`, plus le temps de `dot`.
        """
        self._exporter_avec_dot(chemin, 'pdf')

    def _exporter_avec_dot(self, chemin: Chemin, format_sortie: str) -> None:
        """Méthode d'aide : convertit le texte DOT avec `dot -T<format>`."""
        convertir_dot(self.to_dot(), chemin, format_sortie)
