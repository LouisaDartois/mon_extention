#from automata_extensions.fa.dfa import ExtendedDFA
#from automata_extensions.fa.nfa import ExtendedNFA
from collections import deque

class ConversionsMixin:

    def _regex_union(self, r1, r2):

        if r1 is None:
            return r2

        if r2 is None:
            return r1

        if r1 == r2:
            return r1

        return f"({r1}|{r2})"

    def _successors_symbol(self, state, symbol):

        destination = (
            self.transitions
            .get(state, {})
            .get(symbol)
        )

        if destination is None:
            return set()

        if isinstance(destination, str):
            return {destination}

        return set(destination)

    def _reverse_transitions(self):
        reverse = {
            state: {}
            for state in self.states
        }

        for source, transitions in self.transitions.items():

            for symbol, destination in transitions.items():

                if isinstance(destination, str):
                    destination = {destination}

                for target in destination:

                    reverse[target].setdefault(
                        symbol,
                        set()
                    ).add(source)

        return reverse

    def _product_graph(self, other):

        if self.input_symbols != other.input_symbols:
            raise ValueError(
                "Les alphabets doivent être identiques."
            )

        initial_state = (
            self.initial_state,
            other.initial_state
        )

        states = {initial_state}
        transitions = {}

        queue = deque([initial_state])

        while queue:

            state = queue.popleft()

            q1, q2 = state

            transitions[state] = {}

            for symbol in self.input_symbols:

                next_state = (
                    self.transitions[q1][symbol],
                    other.transitions[q2][symbol]
                )

                transitions[state][symbol] = next_state

                if next_state not in states:
                    states.add(next_state)
                    queue.append(next_state)

        return (
            states,
            transitions,
            initial_state
        )

    def _prefixed_states(self, prefix):
        """
        Renomme tous les états d'un automate en leur ajoutant
        un préfixe.

        Parameters
        ----------
        prefix : str

        Returns
        -------
        tuple
            (
                states,
                transitions,
                initial_state,
                final_states,
                mapping
            )
        """
        mapping = {
            state: f"{prefix}{state}"
            for state in self.states
        }

        states = set(mapping.values())

        transitions = {}

        for state in self.states:

            new_state = mapping[state]
            transitions[new_state] = {}

            for symbol, destination in (
                self.transitions.get(state, {}).items()
            ):

                # DFA
                if isinstance(destination, str):

                    transitions[new_state][symbol] = (
                        mapping[destination]
                    )

                # NFA
                else:

                    transitions[new_state][symbol] = {
                        mapping[q]
                        for q in destination
                    }

        initial_state = mapping[self.initial_state]

        final_states = {
            mapping[state]
            for state in self.final_states
        }

        return (
            states,
            transitions,
            initial_state,
            final_states,
            mapping,
        )

    def _symbol_fragment(self, symbol, factory):

        start = factory.new_state()
        end = factory.new_state()

        return (
            start,
            end,
            {start, end},
            {
                start: {
                    symbol: {end}
                },
                end: {}
            }
        )

    def _concat_fragment(
        self,
        left,
        right
    ):

        EPSILON = ""

        (
            start1,
            end1,
            states1,
            transitions1
        ) = left

        (
            start2,
            end2,
            states2,
            transitions2
        ) = right

        transitions = {
            **transitions1,
            **transitions2
        }

        transitions[end1].setdefault(
            EPSILON,
            set()
        ).add(start2)

        return (
            start1,
            end2,
            states1 | states2,
            transitions
        )

    def _union_fragment(
        self,
        left,
        right,
        factory
    ):

        EPSILON = ""

        (
            start1,
            end1,
            states1,
            transitions1
        ) = left

        (
            start2,
            end2,
            states2,
            transitions2
        ) = right

        start = factory.new_state()
        end = factory.new_state()

        transitions = {
            **transitions1,
            **transitions2,
            start: {
                EPSILON: {
                    start1,
                    start2
                }
            },
            end: {}
        }

        transitions[end1].setdefault(
            EPSILON,
            set()
        ).add(end)

        transitions[end2].setdefault(
            EPSILON,
            set()
        ).add(end)

        return (
            start,
            end,
            states1 | states2 | {start, end},
            transitions
        )

    def _star_fragment(
        self,
        fragment,
        factory
    ):

        EPSILON = ""

        (
            old_start,
            old_end,
            states,
            transitions
        ) = fragment

        start = factory.new_state()
        end = factory.new_state()

        transitions[start] = {
            EPSILON: {
                old_start,
                end
            }
        }

        transitions.setdefault(
            old_end,
            {}
        )

        transitions[old_end].setdefault(
            EPSILON,
            set()
        )

        transitions[old_end][EPSILON].update(
            {
                old_start,
                end
            }
        )

        transitions[end] = {}

        return (
            start,
            end,
            states | {start, end},
            transitions
        )

    def induced_subautomaton(self, states):
        """
        Extrait le sous-automate induit par un ensemble d'états.

        Parameters
        ----------
        states : set
            Ensemble des états à conserver.

        Returns
        -------
        type(self)
            Sous-automate induit.
        """
        states = set(states)

        unknown = states - self.states
        if unknown:
            raise ValueError(
                f"États inconnus : {unknown}"
            )

        if self.initial_state not in states:
            raise ValueError(
                "L'état initial doit appartenir au sous-automate."
            )

        transitions = {}

        for source in states:
            transitions[source] = {}

            for symbol, destination in self.transitions.get(source, {}).items():

                # DFA
                if isinstance(destination, str):

                    if destination in states:
                        transitions[source][symbol] = destination

                # NFA
                else:
                    filtered = set(destination) & states

                    if filtered:
                        transitions[source][symbol] = filtered

        return self.__class__(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=set(self.final_states) & states,
            allow_partial=True
        )

    def trim(self):
            return self.induced_subautomaton(
                self.useful_states()
            )

    def complete(self, sink_state="sink"):
            states = set(self.states)
            transitions = {}
    
            sink_needed = False
    
            for state in self.states:
    
                state_transitions = {}
    
                for symbol in self.input_symbols:
    
                    if symbol in self.transitions.get(state, {}):
    
                        state_transitions[symbol] = (
                            self.transitions[state][symbol]
                        )
    
                    else:
    
                        sink_needed = True
    
                        state_transitions[symbol] = (
                            self._sink_destination(
                                sink_state
                            )
                        )
    
                transitions[state] = state_transitions
    
            if not sink_needed:
                return self
    
            states.add(sink_state)
    
            transitions[sink_state] = {
                symbol: self._sink_destination(
                    sink_state
                )
                for symbol in self.input_symbols
            }
    
            return self.__class__(
                states=states,
                input_symbols=self.input_symbols,
                transitions=transitions,
                initial_state=self.initial_state,
                final_states=set(self.final_states)
            )
    
    def complement(self):
        """
        Construit l'automate complémentaire.

        L'automate est complété si nécessaire avant
        l'échange des états accepteurs et non accepteurs.

        Returns
        -------
        type(self)
        """
        if self._is_nondeterministic():
            raise NotImplementedError(
                "Le complément d'un NFA nécessite "
                "une déterminisation préalable."
            )
        else :
            automaton = self.complete()

            return automaton.__class__(
                states=set(automaton.states),
                input_symbols=set(automaton.input_symbols),
                transitions={
                    state: dict(transitions)
                    for state, transitions
                    in automaton.transitions.items()
                },
                initial_state=automaton.initial_state,
                final_states=(
                    set(automaton.states)
                    - set(automaton.final_states)
                )
            )
    
    def minimize(self):
        """
        Fusionne les états équivalents.

        Returns
        -------
        type(self)
            Automate quotient.
        """
        classes = self.myhill_nerode_classes()

        # état -> classe
        state_to_class = {}

        for cls in classes:
            representative = frozenset(cls)

            for state in cls:
                state_to_class[state] = representative

        new_states = {
            frozenset(cls)
            for cls in classes
        }

        new_transitions = {}

        for cls in classes:

            representative = next(iter(cls))
            source = frozenset(cls)

            new_transitions[source] = {}

            for symbol, destination in self.transitions.get(
                representative,
                {}
            ).items():

                if isinstance(destination, str):

                    new_transitions[source][symbol] = (
                        state_to_class[destination]
                    )

                else:

                    new_transitions[source][symbol] = {
                        state_to_class[q]
                        for q in destination
                    }

        new_initial = state_to_class[
            self.initial_state
        ]

        new_finals = {
            frozenset(cls)
            for cls in classes
            if any(
                state in self.final_states
                for state in cls
            )
        }

        return self.__class__(
            states=new_states,
            input_symbols=set(self.input_symbols),
            transitions=new_transitions,
            initial_state=new_initial,
            final_states=new_finals,
            allow_partial=True
        )

    def determinize(self):
        """
        Déterminisation d'un DFA ou epsilon-NFA
        par construction des sous-ensembles.

        Returns
        -------
        ExtendedDFA
            Automate déterministe équivalent.
        """
        from collections import deque
        from automata_extensions.fa.dfa import ExtendedDFA

        def epsilon_closure(states):
            closure = set(states)
            stack = list(states)

            while stack:
                state = stack.pop()

                destinations = self.transitions.get(
                    state, {}
                ).get("", set())

                if not isinstance(destinations, (set, frozenset)):
                    destinations = {destinations}

                for target in destinations:
                    if target not in closure:
                        closure.add(target)
                        stack.append(target)

            return closure

        def successors(state, symbol):
            destination = self.transitions.get(
                state, {}
            ).get(symbol)

            if destination is None:
                return set()

            if isinstance(destination, (set, frozenset)):
                return set(destination)

            return {destination}

        # Construction de l'état initial
        initial = frozenset(
            epsilon_closure({self.initial_state})
        )

        states = {initial}
        transitions = {}
        final_states = set()

        queue = deque([initial])

        # Construction des sous-ensembles accessibles
        while queue:
            current = queue.popleft()

            transitions[current] = {}

            # Un sous-ensemble est final s'il contient
            # au moins un état final de l'automate initial
            if current & self.final_states:
                final_states.add(current)

            for symbol in self.input_symbols:
                destinations = set()

                # Calcul des successeurs
                for state in current:
                    destinations.update(
                        successors(state, symbol)
                    )

                # Fermeture epsilon du nouvel ensemble
                target = frozenset(
                    epsilon_closure(destinations)
                )

                transitions[current][symbol] = target

                # Ajout des nouveaux états
                if target not in states:
                    states.add(target)
                    queue.append(target)

        return ExtendedDFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial,
            final_states=final_states
        )

    def epsilon_closure(self, state):
        """
        Calcule l'ε-fermeture d'un état.
        """
        closure = {state}
        stack = [state]

        while stack:

            current = stack.pop()

            epsilon_successors = (
                self.transitions
                .get(current, {})
                .get("", set())
            )

            if isinstance(epsilon_successors, str):
                epsilon_successors = {
                    epsilon_successors
                }

            for successor in epsilon_successors:

                if successor not in closure:

                    closure.add(successor)
                    stack.append(successor)

        return closure

    def remove_epsilon_transitions(self):
        """
        Supprime les transitions epsilon d'un NFA.

        Returns
        -------
        ExtendedNFA
            Automate sans transitions epsilon.
        """
        from automata_extensions.fa.nfa import ExtendedNFA

        def closure(start_states):
            visited = set(start_states)
            stack = list(start_states)

            while stack:
                state = stack.pop()

                for target in self.transitions.get(
                    state, {}
                ).get("", set()):

                    if target not in visited:
                        visited.add(target)
                        stack.append(target)

            return visited

        # Calcul des epsilon-fermetures
        closures = {
            state: closure({state})
            for state in self.states
        }

        # Initialisation des nouvelles transitions
        transitions = {
            state: {}
            for state in self.states
        }

        # Propagation des transitions
        for state in self.states:

            for symbol in self.input_symbols:

                targets = set()

                for closure_state in closures[state]:

                    destinations = self.transitions.get(
                        closure_state, {}
                    ).get(symbol, set())

                    for target in destinations:
                        targets.update(closures[target])

                if targets:
                    transitions[state][symbol] = targets

        # Calcul des nouveaux états finaux
        final_states = {
            state
            for state in self.states
            if closures[state] & self.final_states
        }

        return ExtendedNFA(
            states=set(self.states),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=final_states
        )

    def eliminate_state(self, transitions, state):

        predecessors = [
            p
            for p, dests in transitions.items()
            if state in dests and p != state
        ]

        successors = [
            s
            for s in transitions.get(state, {})
            if s != state
        ]

        loop = (
            transitions
            .get(state, {})
            .get(state)
        )

        loop_regex = ""

        if loop is not None:
            loop_regex = f"({loop})*"

        for p in predecessors:

            r1 = transitions[p][state]

            for s in successors:

                r3 = transitions[state][s]

                new_regex = (
                    f"{r1}{loop_regex}{r3}"
                )

                old_regex = (
                    transitions[p]
                    .get(s)
                )

                transitions[p][s] = (
                    self._regex_union(
                        old_regex,
                        new_regex
                    )
                )

        # suppression des arcs vers state

        for p in transitions:

            transitions[p].pop(
                state,
                None
            )

        transitions.pop(
            state,
            None
        )

    def to_regex(self):
        """
        Conversion par élimination des états.
        """
        automaton = self.normalize()

        transitions = (
            automaton.regex_transitions()
        )

        initial = automaton.initial_state
        final = next(
            iter(
                automaton.final_states
            )
        )

        states = (
            set(automaton.states)
            - {initial, final}
        )

        for state in list(states):

            self.eliminate_state(
                transitions,
                state
            )

        return transitions[initial][final]
    
    def product(self, other):
            """
            Produit cartésien de deux automates.

            Seuls les couples accessibles sont construits.

            Parameters
            ----------
            other

            Returns
            -------
            type(self)
            """
            if self.input_symbols != other.input_symbols:
                raise ValueError(
                    "Les alphabets doivent être identiques."
                )

            initial = (
                self.initial_state,
                other.initial_state
            )

            states = {initial}
            transitions = {}

            queue = deque([initial])

            while queue:

                q1, q2 = queue.popleft()

                transitions[(q1, q2)] = {}

                for symbol in self.input_symbols:

                    p1 = self.transitions[q1][symbol]
                    p2 = other.transitions[q2][symbol]

                    successor = (p1, p2)

                    transitions[(q1, q2)][symbol] = successor

                    if successor not in states:
                        states.add(successor)
                        queue.append(successor)

            return states, transitions

    def union(self, other):
        """
        Construit un automate reconnaissant
        L(self) ∪ L(other).

        Parameters
        ----------
        other

        Returns
        -------
        type(self)
        """
        states, transitions, initial_state = (
            self._product_graph(other)
        )

        final_states = {
            (q1, q2)
            for q1, q2 in states
            if (
                q1 in self.final_states
                or q2 in other.final_states
            )
        }

        return self.__class__(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states
        )

    def intersection(self, other):
        """
        Construit un automate reconnaissant
        L(self) ∩ L(other).

        Parameters
        ----------
        other

        Returns
        -------
        type(self)
        """
        states, transitions, initial_state = (
            self._product_graph(other)
        )

        final_states = {
            (q1, q2)
            for q1, q2 in states
            if (
                q1 in self.final_states
                and q2 in other.final_states
            )
        }

        return self.__class__(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states
        )

    def difference(self, other):

        states, transitions, initial_state = (
            self._product_graph(other)
        )

        final_states = {
            (q1, q2)
            for q1, q2 in states
            if (
                q1 in self.final_states
                and q2 not in other.final_states
            )
        }

        return self.__class__(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states
        )

    def concatenate(self, other):
        from automata_extensions.fa.nfa import ExtendedNFA

        (
            states1,
            transitions1,
            initial1,
            finals1,
            _
        ) = self._prefixed_states("A1_")

        (
            states2,
            transitions2,
            initial2,
            finals2,
            _
        ) = other._prefixed_states("A2_")

        states = states1 | states2

        transitions = {}

        for source, paths in {
              **transitions1,
              **transitions2
        }.items():

            transitions[source] = {}

            for symbol, destination in paths.items():

               if isinstance(destination, (set, frozenset)):
                    transitions[source][symbol] = set(destination)
               else:
                  transitions[source][symbol] = {destination}

        for state in finals1:
            transitions[state].setdefault(
                "",
                set()
            ).add(initial2)

        return ExtendedNFA(
         states=states,
            input_symbols=(
                set(self.input_symbols)
                | set(other.input_symbols)
            ),
            transitions=transitions,
            initial_state=initial1,
            final_states=finals2
        )

    def kleene_star(self):
        """
        Construit un NFA reconnaissant L(self)*.

        Returns
        -------
        ExtendedNFA
        """
        from automata_extensions.fa.nfa import ExtendedNFA

        (
            states,
            old_transitions,
            initial_state,
            final_states,
            _
        ) = self._prefixed_states("K_")

        transitions = {}

        # Conversion des transitions au format NFA
        for source, paths in old_transitions.items():
            transitions[source] = {}

            for symbol, destination in paths.items():

                if isinstance(destination, (set, frozenset)):
                    transitions[source][symbol] = set(destination)
                else:
                    transitions[source][symbol] = {destination}

        # Nouvel état initial et final
        new_initial = "__kleene_init__"

        while new_initial in states:
            new_initial += "_"

        states.add(new_initial)

        transitions[new_initial] = {
            "": {initial_state}
        }

        # Retour vers l'ancien état initial
        for final_state in final_states:

            transitions[final_state].setdefault(
                "",
                set()
            ).add(initial_state)

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states=set(final_states) | {new_initial}
        )

    def left_quotient(self, word):
        """
        Calcule le quotient à gauche par un mot.

        L' = {v | word + v appartient à L(self)}

        Returns
        -------
        ExtendedNFA
        """
        from automata_extensions.fa.nfa import ExtendedNFA

        initials = self.states_after_word(word)

        states = set(self.states)

        new_initial = "__quotient_init__"

        while new_initial in states:
            new_initial += "_"

        states.add(new_initial)

        transitions = {}

        for source, paths in self.transitions.items():

            transitions[source] = {}

            for symbol, destination in paths.items():

                if isinstance(destination, (set, frozenset)):
                    transitions[source][symbol] = set(destination)
                else:
                    transitions[source][symbol] = {destination}

        # Nouvel état initial
        transitions[new_initial] = {
            "": set(initials)
        }

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states=set(self.final_states)
        )

    def right_quotient(self, word):
        """
        Calcule L(self) / word.

        Version pour les DFA.
        """
        from automata_extensions.fa.dfa import ExtendedDFA
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA):
            raise NotImplementedError(
                "Cette version directe nécessite un DFA."
            )

        new_finals = set()

        for state in self.states:

            current = state

            for symbol in word:
                current = self.transitions.get(
                    current, {}
                ).get(symbol)

                if current is None:
                    break

            if current in self.final_states:
                new_finals.add(state)

        return ExtendedDFA(
            states=set(self.states),
            input_symbols=set(self.input_symbols),
            transitions={
                state: dict(self.transitions.get(state, {}))
                for state in self.states
            },
            initial_state=self.initial_state,
            final_states=new_finals,
            allow_partial=self.allow_partial
        )

    def brzozowski_minimize(self):
        return (
            self
            .reverse()
            .determinize()
            .reverse()
            .determinize()
            .trim()
        )

    def to_nfa(self, expression):
        """
        Convertit une expression régulière en NFA
        par la construction de Thompson.

        Parameters
        ----------
        expression : str
            Expression régulière.

        Returns
        -------
        NFA
            Automate reconnaissant le langage
            de l'expression.
        """
        from automata_extensions.fa.nfa import ExtendedNFA
        
        EPSILON = ""
        
        counter = 0
        position = 0

        states = set()
        transitions = {}
        alphabet = set()

        # Génération des états
        def new_state():
            nonlocal counter

            state = f"q{counter}"
            counter += 1

            states.add(state)
            transitions[state] = {}

            return state

        # Ajout d'une transition
        def add_transition(source, symbol, target):

            transitions[source].setdefault(
                symbol,
                set()
            ).add(target)

        # Construction d'un symbole
        def symbol_fragment(symbol):

            start = new_state()
            end = new_state()

            add_transition(start, symbol, end)

            if symbol != EPSILON:
                alphabet.add(symbol)

            return start, end

        # Construction du langage vide
        def empty_fragment():

            start = new_state()
            end = new_state()

            return start, end

        # Concaténation
        def concat_fragment(left, right):

            start1, end1 = left
            start2, end2 = right

            add_transition(
                end1,
                EPSILON,
                start2
            )

            return start1, end2

        # Union
        def union_fragment(left, right):

            start1, end1 = left
            start2, end2 = right

            start = new_state()
            end = new_state()

            add_transition(start, EPSILON, start1)
            add_transition(start, EPSILON, start2)

            add_transition(end1, EPSILON, end)
            add_transition(end2, EPSILON, end)

            return start, end

        # Étoile de Kleene
        def star_fragment(fragment):

            old_start, old_end = fragment

            start = new_state()
            end = new_state()

            add_transition(start, EPSILON, old_start)
            add_transition(start, EPSILON, end)

            add_transition(old_end, EPSILON, old_start)
            add_transition(old_end, EPSILON, end)

            return start, end

        # Analyse d'un symbole ou parenthèse
        def parse_atom():
            nonlocal position

            if position >= len(expression):
                raise ValueError(
                    "Expression régulière incomplète."
                )

            char = expression[position]

            if char == "(":

                position += 1

                fragment = parse_union()

                if (
                    position >= len(expression)
                    or expression[position] != ")"
                ):
                    raise ValueError(
                        "Parenthèse fermante manquante."
                    )

                position += 1

                return fragment

            if char in "|*)":
                raise ValueError(
                    f"Symbole inattendu : {char}"
                )

            position += 1

            if char == "ε":
                return symbol_fragment(EPSILON)

            if char == "∅":
                return empty_fragment()

            return symbol_fragment(char)

        # Analyse de l'étoile
        def parse_star():
            nonlocal position

            fragment = parse_atom()

            while (
                position < len(expression)
                and expression[position] == "*"
            ):

                position += 1

                fragment = star_fragment(fragment)

            return fragment

        # Analyse de la concaténation
        def parse_concat():

            fragments = []

            while (
                position < len(expression)
                and expression[position] not in "|)"
            ):

                fragments.append(parse_star())

            if not fragments:
                raise ValueError(
                    "Concaténation vide."
                )

            result = fragments[0]

            for fragment in fragments[1:]:
                result = concat_fragment(
                    result,
                    fragment
                )

            return result

        # Analyse de l'union
        def parse_union():
            nonlocal position

            result = parse_concat()

            while (
                position < len(expression)
                and expression[position] == "|"
            ):

                position += 1

                right = parse_concat()

                result = union_fragment(
                    result,
                    right
                )

            return result

        # Construction de Thompson
        if expression == "":
            start, end = symbol_fragment(EPSILON)
        else:
            start, end = parse_union()

        if position != len(expression):
            raise ValueError(
                "Expression régulière invalide."
            )

        return ExtendedNFA(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=start,
            final_states={end}
        )



    def to_regex(self):
        """
        Conversion DFA -> expression rationnelle
        par élimination successive des états.

        Returns
        -------
        str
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
            if any(part is None for part in parts):
                return None

            filtered = [
                part
                for part in parts
                if part != "ε"
            ]

            if not filtered:        
                return "ε"

            return "".join(filtered)
            parts = [p for p in parts if p is not None and p != "ε"]

            if not parts:
                return "ε"

            return "".join(parts)

        def regex_star(r):
            if r is None:
                return "ε"

            if r == "ε":
                return "ε"

            return f"({r})*"

        INITIAL = "__init__"
        FINAL = "__final__"

        states = set(self.states)
        states.add(INITIAL)
        states.add(FINAL)

        labels = {}

        # ancien état initial
        labels[(INITIAL, self.initial_state)] = "ε"

        # anciens états finaux
        for f in self.final_states:
            labels[(f, FINAL)] = "ε"

        # transitions du DFA
        for source, transitions in self.transitions.items():

            for symbol, target in transitions.items():

                key = (source, target)

                labels[key] = regex_union(
                    labels.get(key),
                    str(symbol)
                )

        # états à éliminer
        removable = [
            q for q in states
            if q not in {INITIAL, FINAL}
        ]

        for k in removable:

            incoming = [
                i for i in states
                if (i, k) in labels
                and i != k
            ]

            outgoing = [
                j for j in states
                if (k, j) in labels
                and j != k
            ]

            loop = labels.get((k, k))

            for i in incoming:

                rik = labels[(i, k)]

                for j in outgoing:

                    rkj = labels[(k, j)]

                    new_regex = regex_concat(
                        rik,
                        regex_star(loop),
                        rkj
                    )

                    labels[(i, j)] = regex_union(
                        labels.get((i, j)),
                        new_regex
                    )

            # suppression de k
            for key in list(labels.keys()):

                if k in key:
                    del labels[key]

            states.remove(k)

        return labels.get(
            (INITIAL, FINAL),
            "∅"
        )

    def to_regex_arden(self):
        """
        Conversion DFA -> regex par système d'équations
        et application du lemme d'Arden.

        Returns
        -------
        str
            Expression rationnelle équivalente.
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
            filtered = [
                p for p in parts
                if p is not None
            ]

            if not filtered:
                return None

            result = ""

            for p in filtered:

                if p == "ε":
                    continue

                result += p

            return result if result else "ε"

        def regex_star(r):
            if r is None:
                return "ε"

            if r == "ε":
                return "ε"

            return f"({r})*"

        #
        # Construction des équations
        #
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

            for symbol, target in transitions.items():

                current = (
                    equations[source]
                    ["vars"]
                    .get(target)
                )

                equations[source]["vars"][target] = (
                    regex_union(
                        current,
                        str(symbol)
                    )
                )

        #
        # Élimination des variables
        #
        states = list(self.states)

        for k in states:

            #
            # Application du lemme d'Arden
            #
            loop = (
                equations[k]["vars"]
                .pop(k, None)
            )

            if loop is not None:

                loop_star = regex_star(loop)

                equations[k]["const"] = (
                    regex_concat(
                        loop_star,
                        equations[k]["const"]
                    )
                )

                for target in list(
                    equations[k]["vars"]
                ):

                    equations[k]["vars"][target] = (
                        regex_concat(
                            loop_star,
                            equations[k]["vars"][target]
                        )
                    )

            #
            # Substitution dans les autres équations
            #
            for i in states:

                if i == k:
                    continue

                coefficient = (
                    equations[i]["vars"]
                    .pop(k, None)
                )

                if coefficient is None:
                    continue

                #
                # Partie constante
                #
                new_const = regex_concat(
                    coefficient,
                    equations[k]["const"]
                )

                equations[i]["const"] = (
                    regex_union(
                        equations[i]["const"],
                        new_const
                    )
                )

                #
                # Parties variables
                #
                for target, expr in (
                    equations[k]["vars"]
                    .items()
                ):

                    contribution = (
                        regex_concat(
                            coefficient,
                            expr
                        )
                    )

                    current = (
                        equations[i]
                        ["vars"]
                        .get(target)
                    )

                    equations[i]["vars"][target] = (
                        regex_union(
                            current,
                            contribution
                        )
                    )

        #
        # Résultat pour l'état initial
        #
        return (
            equations[
                self.initial_state
            ]["const"]
            or "∅"
        )

    def myhill_nerode_quotient(self):
        """
        Construit l'automate quotient de Myhill-Nerode.

        Chaque classe d'équivalence devient un état.

        Returns
        -------
        type(self)
            Automate quotient.
        """

        classes = self.myhill_nerode_classes()

        # état -> classe
        state_to_class = {}

        for cls in classes:

            quotient_state = frozenset(cls)

            for state in cls:
                state_to_class[state] = quotient_state

        quotient_states = {
            frozenset(cls)
            for cls in classes
        }

        quotient_transitions = {}

        for cls in classes:

            representative = next(iter(cls))

            source = frozenset(cls)

            quotient_transitions[source] = {}

            for symbol, destination in (
                self.transitions
                .get(representative, {})
                .items()
            ):

                # DFA
                if isinstance(destination, str):

                    quotient_transitions[source][symbol] = (
                        state_to_class[destination]
                    )

                # NFA
                else:

                    quotient_transitions[source][symbol] = {
                        state_to_class[q]
                        for q in destination
                    }

        quotient_initial = state_to_class[
            self.initial_state
        ]

        quotient_finals = {
            frozenset(cls)
            for cls in classes
            if any(
                state in self.final_states
                for state in cls
            )
        }

        return self.__class__(
            states=quotient_states,
            input_symbols=set(self.input_symbols),
            transitions=quotient_transitions,
            initial_state=quotient_initial,
            final_states=quotient_finals
        )

    def residual_automaton(self):
        """
        Construit l'automate résiduel.

        Returns
        -------
        type(self)
        """
        return self.myhill_nerode_quotient()

    def apply_morphism(self,mapping):
        """
        Construit l'automate image d'un morphisme.
        """

        states = set(mapping.values())

        transitions = {}

        for state in states:
            transitions[state] = {}

        for source, trans in self.transitions.items():

            image_source = mapping[source]

            for symbol, destination in trans.items():

                if isinstance(destination, str):

                    transitions[
                        image_source
                    ][symbol] = (
                        mapping[destination]
                    )

                else:

                    transitions[
                        image_source
                    ][symbol] = {
                        mapping[q]
                        for q in destination
                    }

        final_states = {
            mapping[q]
            for q in self.final_states
        }

        return self.__class__(
            states=states,
            input_symbols=set(
                self.input_symbols
            ),
            transitions=transitions,
            initial_state=mapping[
                self.initial_state
            ],
            final_states=final_states
        )

    def reverse(self):
        """
        Construit l'automate miroir.

        Returns
        -------
        ExtendedNFA
        """
        from automata_extensions.fa.nfa import ExtendedNFA

        states = set(self.states)

        transitions = {
            state: {}
            for state in states
        }

        for source, paths in self.transitions.items():

            for symbol, destination in paths.items():

                if isinstance(destination, (set, frozenset)):
                    destinations = destination
                else:
                    destinations = {destination}

                for target in destinations:

                    transitions[target].setdefault(
                        symbol,
                        set()
                    ).add(source)

        new_initial = "__reverse_init__"

        counter = 0

        while new_initial in states:
            counter += 1
            new_initial = f"__reverse_init__{counter}"

        states.add(new_initial)

        transitions[new_initial] = {
            "": set(self.final_states)
        }

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states={self.initial_state}
        )