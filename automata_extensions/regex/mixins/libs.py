class Libs:

    def derivative_word(self, word):

        expr = self

        for symbol in word:
            expr = expr.derivative(symbol)

        return expr

    def arden(A, B):
        """
        Résout l'équation :

            X = A X ∪ B

        en utilisant le lemme d'Arden.

        Parameters
        ----------
        A : str | None
        B : str | None

        Returns
        -------
        str
        """

        if A is None:
            return B

        if A == "ε":
            raise ValueError(
                "Le lemme d'Arden n'est applicable "
                "que si ε ∉ L(A)."
            )

        if B is None:
            return "∅"

        return f"({A})*{B}"

    def rational_equations(self):
        """
        Construit le système d'équations rationnelles
        associé à l'automate.

        Returns
        -------
        dict
        """
        equations = {}

        for state in self.states:

            equations[state] = {
                "const": (
                    "ε"
                    if state in self.final_states
                    else None
                ),
                "vars": {}
            }

        for source, transitions in self.transitions.items():

            for symbol, destination in transitions.items():

                if isinstance(destination, str):
                    destinations = {destination}
                else:
                    destinations = destination

                for target in destinations:

                    current = (
                        equations[source]
                        ["vars"]
                        .get(target)
                    )

                    if current is None:
                        equations[source]["vars"][target] = (
                            str(symbol)
                        )
                    else:
                        equations[source]["vars"][target] = (
                            f"({current}|{symbol})"
                        )

        return equations

    def solve_rational_equations(self, equations):
        """
        Résout un système d'équations rationnelles.

        Parameters
        ----------
        equations : dict

        Returns
        -------
        str
            Expression rationnelle associée à l'état initial.
        """

        def regex_union(r1, r2):
            if r1 is None:
                return r2

            if r2 is None:
                return r1

            if r1 == r2:
                return r1

            return f"({r1}|{r2})"

        def regex_concat(*parts):
            parts = [
                p for p in parts
                if p is not None
            ]

            if not parts:
                return None

            if all(p == "ε" for p in parts):
                return "ε"

            result = ""

            for p in parts:

                if p == "ε":
                    continue

                result += p

            return result if result else "ε"

        def regex_star(regex):
            if regex is None:
                return "ε"

            if regex == "ε":
                return "ε"

            return f"({regex})*"

        states = list(equations.keys())

        for k in states:

            #
            # Application du lemme d'Arden
            #
            loop = equations[k]["vars"].pop(
                k,
                None
            )

            if loop is not None:

                star_loop = regex_star(loop)

                equations[k]["const"] = (
                    regex_concat(
                        star_loop,
                        equations[k]["const"]
                    )
                )

                for target in list(
                    equations[k]["vars"]
                ):

                    equations[k]["vars"][target] = (
                        regex_concat(
                            star_loop,
                            equations[k]["vars"][target]
                        )
                    )

            #
            # Substitution dans les autres équations
            #
            for i in states:

                if i == k:
                    continue

                coeff = (
                    equations[i]["vars"]
                    .pop(k, None)
                )

                if coeff is None:
                    continue

                #
                # Partie constante
                #
                contribution = regex_concat(
                    coeff,
                    equations[k]["const"]
                )

                equations[i]["const"] = (
                    regex_union(
                        equations[i]["const"],
                        contribution
                    )
                )

                #
                # Parties variables
                #
                for target, expr in (
                    equations[k]["vars"]
                    .items()
                ):

                    contribution = regex_concat(
                        coeff,
                        expr
                    )

                    current = (
                        equations[i]["vars"]
                        .get(target)
                    )

                    equations[i]["vars"][target] = (
                        regex_union(
                            current,
                            contribution
                        )
                    )

        result = equations[self.initial_state]

        if result["vars"]:
            raise ValueError(
                "Le système n'a pas été complètement résolu."
            )

        return result["const"] or "∅"