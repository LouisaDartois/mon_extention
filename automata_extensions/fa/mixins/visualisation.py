import graphviz

class VisualisationMixin:

    def _repr_svg_(self):
        return self.to_svg()

    def to_dot(self):
        """
        Génère une représentation Graphviz DOT.

        Returns
        -------
        str
        """
        lines = [
            "digraph Automaton {",
            "    rankdir=LR;",
            "",
            "    node [shape=point]; __start__;"
        ]

        # États finaux
        for state in sorted(map(str, self.final_states)):
            lines.append(
                f'    "{state}" [shape=doublecircle];'
            )

        # Autres états
        for state in sorted(map(str, self.states)):
            if state not in map(str, self.final_states):
                lines.append(
                    f'    "{state}" [shape=circle];'
                )

        lines.append("")

        # Flèche initiale
        lines.append(
            f'    __start__ -> "{self.initial_state}";'
        )

        lines.append("")

        # Regroupement des labels
        edges = {}

        for source, transitions in self.transitions.items():

            for symbol, destination in transitions.items():

                if isinstance(destination, str):
                    destinations = [destination]
                else:
                    destinations = destination

                for target in destinations:

                    key = (
                        str(source),
                        str(target)
                    )

                    edges.setdefault(
                        key,
                        []
                    ).append(str(symbol))

        for (source, target), labels in sorted(edges.items()):

            label = ", ".join(
                sorted(labels)
            )

            lines.append(
                f'    "{source}" -> "{target}" '
                f'[label="{label}"];'
            )

        lines.append("}")

        return "\n".join(lines)

    def export_dot(self, filename):
        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as file:
            file.write(self.to_dot())

    def to_svg(self):
        """
        Exporte l'automate au format SVG.

        Returns
        -------
        str
            Contenu SVG.
        """
        source = graphviz.Source(
            self.to_dot(),
            format="svg"
        )

        return source.pipe().decode("utf-8")

    def to_pdf(self, filename):
        """
        Exporte l'automate au format PDF.
        """
        source = graphviz.Source(
            self.to_dot(),
            format="pdf"
        )

        source.render(
            filename,
            cleanup=True
        )

    def to_png(self, filename):
        graphviz.Source(
            self.to_dot(),
            format="png"
        ).render(
            filename,
            cleanup=True
        )

    def to_tikz(self):
        """
        Génère un code TikZ basique.
        """
        lines = [
            r"\begin{tikzpicture}[->,>=stealth',shorten >=1pt,auto,node distance=2cm]"
        ]

        for state in self.states:

            attrs = []

            if state == self.initial_state:
                attrs.append("initial")

            if state in self.final_states:
                attrs.append("accepting")

            options = ",".join(attrs)

            lines.append(
                rf"\node[state,{options}] ({state}) {{$ {state} $}};"
            )

        for source, transitions in self.transitions.items():

            for symbol, destination in transitions.items():

                if isinstance(destination, str):
                    destinations = [destination]
                else:
                    destinations = destination

                for target in destinations:

                    lines.append(
                        rf"\path ({source}) edge node {{{symbol}}} ({target});"
                    )

        lines.append(r"\end{tikzpicture}")

        return "\n".join(lines)