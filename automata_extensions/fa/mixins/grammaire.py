class GrammaireMixin:

    def to_regular_grammar(self):
        """
        Convertit un automate en grammaire régulière à droite.

        Returns
        -------
        dict
        """

        productions = {
            str(state): set()
            for state in self.states
        }

        for source, transitions in self.transitions.items():

            for symbol, destination in transitions.items():

                if isinstance(destination, str):
                    destinations = {destination}
                else:
                    destinations = destination

                for target in destinations:

                    productions[str(source)].add(
                        f"{symbol}{target}"
                    )

        for final_state in self.final_states:

            productions[str(final_state)].add("ε")

        return {
            "start": str(self.initial_state),
            "non_terminals": {
                str(q)
                for q in self.states
            },
            "terminals": set(self.input_symbols),
            "productions": productions
        }

    
    @classmethod
    def from_regular_grammar(cls, grammar):
        """
        Construit un automate à partir d'une grammaire régulière
        à droite.

        Formats de production acceptés :
            A -> ε
            A -> a
            A -> aB
        """

        start = grammar["start"]
        non_terminals = set(grammar["non_terminals"])
        terminals = set(grammar["terminals"])
        productions = grammar["productions"]

        states = set(non_terminals)
        transitions = {state: {} for state in states}
        final_states = set()

        sink_final = "__FINAL__"
        states.add(sink_final)
        transitions[sink_final] = {}
        
        for left, rules in productions.items():
            for right in rules:

                # Production vide : A -> ε
                if right == "ε":
                    final_states.add(left)

                # Production terminale : A -> a
                elif len(right) == 1 and right in terminals:
                    transitions[left].setdefault(right, set()).add(sink_final)

                # Production terminale + non-terminal : A -> aB
                elif (
                    len(right) >= 2
                    and right[0] in terminals
                    and right[1:] in non_terminals
                ):
                    symbol = right[0]
                    target = right[1:]

                    transitions[left].setdefault(symbol, set()).add(target)

                else:
                    raise ValueError(
                        f"Production non reconnue : {left} -> {right}"
                    )

        final_states.add(sink_final)

        return cls(
            states=states,
            input_symbols=terminals,
            transitions=transitions,
            initial_state=start,
            final_states=final_states
        )


    def derivation_tree(self, word):
        """
        Construit un arbre de dérivation pour un mot.

        Returns
        -------
        tuple | None
        """

        def derive(non_terminal, pos):

            #
            # Fin du mot
            #
            if pos == len(word):

                if "ε" in self.productions.get(
                    non_terminal,
                    set()
                ):
                    return (
                        (non_terminal,
                        [("ε", [])]),
                        pos
                    )

                return None

            current = word[pos]

            for rule in self.productions.get(
                non_terminal,
                set()
            ):

                # règle A -> a
                if len(rule) == 1:

                    if (
                        pos == len(word) - 1
                        and rule == current
                    ):

                        return (
                            (
                                non_terminal,
                                [(current, [])]
                            ),
                            pos + 1
                        )

                # règle A -> aB
                elif len(rule) >= 2:

                    terminal = rule[0]
                    target = rule[1:]

                    if terminal != current:
                        continue

                    result = derive(
                        target,
                        pos + 1
                    )

                    if result is not None:

                        subtree, end = result

                        return (
                            (
                                non_terminal,
                                [
                                    (terminal, []),
                                    subtree
                                ]
                            ),
                            end
                        )

            return None

        result = derive(
            self.start_symbol,
            0
        )

        if result is None:
            return None

        tree, final_pos = result

        if final_pos != len(word):
            return None

        return tree

    def derivation_tree_str(self, tree, indent=0):
        symbol, children = tree

        result = " " * indent + str(symbol) + "\n"

        for child in children:
            result += self.derivation_tree_str(
                child,
                indent + 2
            )

        return result

    def rational_equations(self):
        """
        Construit le système d'équations rationnelles
        associé à un automate fini.

        Returns
        -------
        dict
        """

        equations = {
            state: {
                "const": (
                    "ε"
                    if state in self.final_states
                    else None
                ),
                "vars": {}
            }
            for state in self.states
        }

        for source, paths in self.transitions.items():

            for symbol, destination in paths.items():

                if isinstance(destination, (set, frozenset)):
                    destinations = destination
                else:
                    destinations = {destination}

                for target in destinations:

                    current = equations[source]["vars"].get(
                        target
                    )

                    if current is None:
                        equations[source]["vars"][target] = (
                            "ε" if symbol == "" else str(symbol)
                        )

                    else:
                        label = (
                            "ε" if symbol == "" else str(symbol)
                        )

                        if current != label:
                            equations[source]["vars"][target] = (
                                f"({current}|{label})"
                            )

        return equations

    def solve_rational_equations(self, equations):
        """
        Résout un système d'équations rationnelles
        par substitutions successives et lemme d'Arden.

        Returns
        -------
        str
            Expression régulière associée à l'état initial.
        """

        def regex_union(a, b):
            if a is None:
                return b

            if b is None:
                return a

            if a == b:
                return a

            return f"({a}|{b})"

        def regex_concat(*parts):
            if any(p is None for p in parts):
                return None

            parts = [
                p for p in parts
                if p != "ε"
            ]

            if not parts:
                return "ε"

            return "".join(parts)

        def regex_star(regex):
            if regex is None or regex == "ε":
                return "ε"

            return f"({regex})*"

        equations = {
            state: {
                "const": data["const"],
                "vars": dict(data["vars"])
            }
            for state, data in equations.items()
        }

        states = list(equations)

        for k in states:

            loop = equations[k]["vars"].pop(
                k,
                None
            )

            if loop is not None:
                star = regex_star(loop)

                equations[k]["const"] = regex_concat(
                    star,
                    equations[k]["const"]
                )

                for target in equations[k]["vars"]:
                    equations[k]["vars"][target] = (
                        regex_concat(
                            star,
                            equations[k]["vars"][target]
                        )
                    )

            for i in states:
                if i == k:
                    continue

                coefficient = equations[i]["vars"].pop(
                    k,
                    None
                )

                if coefficient is None:
                    continue

                contribution = regex_concat(
                    coefficient,
                    equations[k]["const"]
                )

                equations[i]["const"] = regex_union(
                    equations[i]["const"],
                    contribution
                )

                for target, expr in equations[k]["vars"].items():

                    contribution = regex_concat(
                        coefficient,
                        expr
                    )

                    previous = equations[i]["vars"].get(
                        target
                    )

                    equations[i]["vars"][target] = regex_union(
                        previous,
                        contribution
                    )

        return equations[self.initial_state]["const"] or "∅"