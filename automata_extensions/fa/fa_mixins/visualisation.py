from typing import Dict, Hashable, Tuple, Set
from math import cos, sin, pi
from pathlib import Path


class VisualisationMixin:

    @staticmethod
    def _dot_quote(value: str) -> str:
        """Protège une chaîne utilisée comme étiquette DOT."""

        value = value.replace("\\", "\\\\")
        value = value.replace('"', '\\"')
        value = value.replace("\n", "\\n")
        value = value.replace("\r", "\\r")

        return f'"{value}"'

    @staticmethod
    def _latex_escape(value: str) -> str:
        """Protège les caractères spéciaux de LaTeX."""

        replacements = {
            "\\": r"\textbackslash{}",
            "{": r"\{",
            "}": r"\}",
            "_": r"\_",
            "%": r"\%",
            "&": r"\&",
            "#": r"\#",
            "$": r"\$",
            "^": r"\textasciicircum{}",
            "~": r"\textasciitilde{}",
        }

        return "".join(
            replacements.get(character, character)
            for character in value
        )

    def _visualisation_state_ids(self) -> Dict[Hashable, str]:
        """Associe un identifiant graphique unique à chaque état."""

        return {
            state: f"s{index}"
            for index, state in enumerate(
                sorted(self.states, key=str)
            )
        }

    def _visualisation_edges(
        self
    ) -> Dict[Tuple[Hashable, Hashable], Set[str]]:
        """Regroupe les étiquettes des transitions par couple d'états."""

        edges = {}

        for source, target, symbol in self.iter_transitions():

            if symbol is None:
                continue

            edges.setdefault(
                (source, target), set()
            ).add(symbol)

        return edges
    
    def dot(self) -> str:
        """
        Génère la représentation DOT de l'automate.

        Précondition :
            L'automate est valide.

        Postconditions :
            Chaque état possède un identifiant graphique unique.
            Les états initiaux et finaux sont représentés.
            Toutes les transitions existantes sont représentées.
            L'automate original reste inchangé.

        Complexité temporelle :
            O(n log n + t log t + s).

        Complexité spatiale :
            O(n + t + s).

        n : nombre d'états.
        t : nombre de transitions.
        s : taille du texte produit.
        Les coûts de comparaison et de conversion des noms
        d'états sont considérés séparément.
        """

        state_ids = self._visualisation_state_ids()
        edges = self._visualisation_edges()

        lines = [
            "digraph {",
            "\trankdir=LR",
            "\t__start__ [shape=point style=invis]",
            f"\t__start__ -> {state_ids[self.initial_state]}"
        ]

        for state, identifier in state_ids.items():

            shape = (
                "doublecircle"
                if state in self.final_states
                else "circle"
            )

            label = self._dot_quote(str(state))

            lines.append(
                f"\t{identifier} [label={label} shape={shape}]"
            )

        ordered_edges = sorted(
            edges,
            key=lambda edge: (
                state_ids[edge[0]],
                state_ids[edge[1]]
            )
        )

        for source, target in ordered_edges:

            symbols = edges[(source, target)]

            label = ", ".join(
                "ε" if symbol == "" else symbol
                for symbol in sorted(symbols)
            )

            label = self._dot_quote(label)

            lines.append(
                f"\t{state_ids[source]} -> "
                f"{state_ids[target]} [label={label}]"
            )

        lines.append("}")

        return "\n".join(lines)
    
    def tikz(self) -> str:
        """
        Génère le code TikZ de l'automate.

        Précondition :
            L'automate est valide.

        Postconditions :
            Les états sont disposés sur un cercle.
            Les transitions sont représentées.
            L'automate original reste inchangé.

        Complexité temporelle :
            O(n log n + t log t + s).

        Complexité spatiale :
            O(n + t + s).
        """

        state_ids = self._visualisation_state_ids()
        edges = self._visualisation_edges()

        n = len(state_ids)
        radius = max(2.0, n / pi)

        lines = [
            r"\begin{tikzpicture}[automata,>=stealth]"
        ]

        for index, (state, identifier) in enumerate(
            state_ids.items()
        ):

            angle = 2 * pi * index / n

            x = radius * cos(angle)
            y = radius * sin(angle)

            options = ["state"]

            if state == self.initial_state:
                options.append("initial")

            if state in self.final_states:
                options.append("accepting")

            style = ", ".join(options)

            label = self._latex_escape(str(state))

            lines.append(
                rf"    \node[{style}] ({identifier}) "
                rf"at ({x:.3f},{y:.3f}) {{{label}}};"
            )

        ordered_edges = sorted(
            edges,
            key=lambda edge: (
                state_ids[edge[0]],
                state_ids[edge[1]]
            )
        )

        for source, target in ordered_edges:

            symbols = edges[(source, target)]

            label = ", ".join(
                r"$\varepsilon$"
                if symbol == ""
                else self._latex_escape(symbol)
                for symbol in sorted(symbols)
            )

            if source == target:
                style = "loop above"

            elif (target, source) in edges:
                style = "bend left"

            else:
                style = ""

            lines.append(
                rf"    \path[->] ({state_ids[source]}) "
                rf"edge[{style}] node[auto] {{{label}}} "
                rf"({state_ids[target]});"
            )

        lines.append(r"\end{tikzpicture}")

        return "\n".join(lines)
    
    def latex(self) -> str:
        """
        Génère un document LaTeX autonome contenant l'automate.

        Précondition :
            L'automate est valide.

        Postconditions :
            Le document contient les packages nécessaires à TikZ.
            L'automate original reste inchangé.

        Complexité temporelle :
            O(n log n + t log t + s).

        Complexité spatiale :
            O(n + t + s).
        """

        lines = [
            r"\documentclass[tikz,border=10pt]{standalone}",
            r"\usepackage[T1]{fontenc}",
            r"\usepackage[utf8]{inputenc}",
            r"\usepackage{tikz}",
            r"\usetikzlibrary{automata,positioning,arrows.meta}",
            r"\begin{document}",
            self.tikz(),
            r"\end{document}"
        ]

        return "\n".join(lines)
    
    def graph(self):
        """
        Construit un objet graphviz.Source représentant l'automate.

        Précondition :
            Le paquet Python graphviz est installé.

        Postconditions :
            L'objet contient la représentation DOT de l'automate.
            L'automate original reste inchangé.

        Complexité temporelle :
            O(n log n + t log t + s).

        Complexité spatiale :
            O(n + t + s).
        """

        try:
            from graphviz import Source

        except ImportError as error:
            raise ImportError(
                "Le paquet Python graphviz est nécessaire. "
                "Installez-le avec : pip install graphviz"
            ) from error

        return Source(self.dot())
    
    def _render_graph(
        self,
        output_format: str,
        filename=None
    ) -> bytes:
        """
        Produit un rendu graphique de l'automate.

        Paramètres :
            output_format : format de sortie.
            filename : chemin facultatif du fichier de sortie.

        Préconditions :
            Le paquet Python graphviz est installé.
            Le binaire dot est disponible.

        Postconditions :
            Le rendu est retourné sous forme d'octets.
            Si filename est fourni, le rendu est sauvegardé.
            L'automate original reste inchangé.

        Complexité :
            Dépend du moteur de rendu Graphviz.
        """

        data = self.graph().pipe(format=output_format)

        if filename is not None:
            Path(filename).write_bytes(data)

        return data
    
    def svg(self, filename=None) -> bytes:
        """
        Génère le rendu SVG de l'automate.

        Paramètre :
            filename : chemin facultatif du fichier SVG.

        Préconditions :
            Graphviz et le binaire dot sont disponibles.

        Postconditions :
            Retourne le rendu SVG sous forme d'octets.
            Sauvegarde le rendu si filename est fourni.
            L'automate original reste inchangé.

        Complexité :
            Dépend du moteur Graphviz.
        """

        return self._render_graph("svg", filename)

    def png(self, filename=None) -> bytes:
        """
        Génère le rendu PNG de l'automate.

        Paramètre :
            filename : chemin facultatif du fichier PNG.

        Préconditions :
            Graphviz et le binaire dot sont disponibles.

        Postconditions :
            Retourne le rendu PNG sous forme d'octets.
            Sauvegarde le rendu si filename est fourni.
            L'automate original reste inchangé.

        Complexité :
            Dépend du moteur Graphviz.
        """

        return self._render_graph("png", filename)

    def pdf(self, filename=None) -> bytes:
        """
        Génère le rendu PDF de l'automate.

        Paramètre :
            filename : chemin facultatif du fichier PDF.

        Préconditions :
            Graphviz et le binaire dot sont disponibles.

        Postconditions :
            Retourne le rendu PDF sous forme d'octets.
            Sauvegarde le rendu si filename est fourni.
            L'automate original reste inchangé.

        Complexité :
            Dépend du moteur Graphviz.
        """

        return self._render_graph("pdf", filename)
    
    