from collections import deque

class AnalyseMixin:
    def _successors(self, state):
        successors = set()

        for destination in self.transitions.get(state, {}).values():
            if isinstance(destination, str):
                successors.add(destination)
            else:
                successors.update(destination)

        return successors

    def _predecessors_map(self):
        """
        Construit la relation prédécesseur de l'automate.

        Returns
        -------
        dict
            pred[q] = ensemble des prédécesseurs de q.
        """
        predecessors = {state: set() for state in self.states}

        for source, transitions in self.transitions.items():
            for destination in transitions.values():

                if isinstance(destination, str):
                    predecessors[destination].add(source)
                else:
                    for target in destination:
                        predecessors[target].add(source)

        return predecessors

    def _is_nfa(self):
        for transitions in self.transitions.values():
            for destination in transitions.values():
                return isinstance(
                    destination,
                    (set, frozenset)
                )
        return False

    def _sink_destination(self, sink_state):
        if self._is_nfa():
            return {sink_state}
        return sink_state

    def _is_nondeterministic(self):
        for transitions in self.transitions.values():
            for destination in transitions.values():
                return isinstance(
                    destination,
                    (set, frozenset)
                )
        return False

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

                transitions[state][symbol] = (
                    next_state
                )

                if next_state not in states:

                    states.add(next_state)
                    queue.append(next_state)

        return (
            states,
            transitions,
            initial_state
        )

    def _symbol_transformation(self, symbol):
            """
            Transformation induite par une lettre.
            """
            states = list(self.states)
    
            return tuple(
                self.transitions[q][symbol]
                for q in states
            )
    
    def _compose_transformations(self,t1,t2):
        return tuple(
            t2[i]
            for i in t1
        )
    

    def dfs_iterative(self):
        """
        Parcours en profondeur itératif.
        
        Returns
        -------
        list
            Ordre de visite des états accessibles.
        """
        visited = set()
        stack = [self.initial_state]
        order = []

        while stack:
            state = stack.pop()

            if state in visited:
                continue

            visited.add(state)
            order.append(state)

            successors = []

            for destination in self.transitions.get(state, {}).values():
                if isinstance(destination, str):
                    successors.append(destination)
                else:
                    successors.extend(destination)

            stack.extend(reversed(successors))

        return order
    
    def dfs_recursive(self):
        """
        Parcours en profondeur récursif.

        Returns
        -------
        list
            Ordre de visite des états accessibles.
        """
        visited = set()
        order = []

        def explore(state):
            if state in visited:
                return

            visited.add(state)
            order.append(state)

            for destination in self.transitions.get(state, {}).values():
                if isinstance(destination, str):
                    explore(destination)
                else:
                    for next_state in destination:
                        explore(next_state)

        explore(self.initial_state)

        return order

    def bfs(self):
        """
        Parcours en largeur (Breadth First Search).

        Returns
        -------
        list
            Ordre de visite des états accessibles.
        """
        visited = {self.initial_state}
        queue = deque([self.initial_state])
        order = []

        while queue:
            state = queue.popleft()
            order.append(state)

            for successor in self._successors(state):
                if successor not in visited:
                    visited.add(successor)
                    queue.append(successor)

        return order

    def accessible_states(self):
        """
        Calcule l'ensemble des états accessibles depuis l'état initial.

        Returns
        -------
        set
            Ensemble des états accessibles.
        """
        visited = set()
        stack = [self.initial_state]

        while stack:
            state = stack.pop()

            if state in visited:
                continue

            visited.add(state)

            for successor in self._successors(state):
                if successor not in visited:
                    stack.append(successor)

        return visited

    def is_accessible(self, state):
        """
        Indique si un état est accessible depuis l'état initial.

        Parameters
        ----------
        state :
            État à tester.

        Returns
        -------
        bool
            True si l'état est accessible, False sinon.
        """
        return state in self.accessible_states()

    def coaccessible_states(self):
        """
        Calcule les états depuis lesquels
        un état final est atteignable.

        Returns
        -------
        set
            États coaccessibles.
        """

        predecessors = {
            state: set()
            for state in self.states
        }

        # Construction du graphe inverse
        for source, transitions in self.transitions.items():

            for destination in transitions.values():

                if isinstance(destination, (set, frozenset)):
                    destinations = destination
                else:
                    destinations = {destination}

                for target in destinations:
                    predecessors[target].add(source)

        # Parcours inverse depuis les états finaux
        visited = set(self.final_states)
        stack = list(self.final_states)

        while stack:
            state = stack.pop()

            for predecessor in predecessors[state]:

                if predecessor not in visited:
                    visited.add(predecessor)
                    stack.append(predecessor)

        return visited

    def is_coaccessible(self, state):
        """
        Indique si un état est coaccessible.
        """
        return state in self.coaccessible_states()

    def useful_states(self):
        """
        Calcule l'ensemble des états utiles.

        Un état est utile s'il est à la fois :
        - accessible depuis l'état initial ;
        - coaccessible vers un état final.

        Returns
        -------
        set
            Ensemble des états utiles.
        """
        return (
            self.accessible_states()
            & self.coaccessible_states()
        )

    def is_useful(self, state):
        """
        Indique si un état est utile.

        Parameters
        ----------
        state : hashable

        Returns
        -------
        bool
        """
        return state in self.useful_states()

    def is_trim(self):
        """
        Indique si l'automate est émondé.

        Un automate est émondé si tous ses états sont
        à la fois accessibles et coaccessibles.

        Returns
        -------
        bool
        """
        return self.states == self.useful_states()

    def strongly_connected_components(self):
        """
        Calcule les composantes fortement connexes de l'automate
        à l'aide de l'algorithme de Tarjan.

        Returns
        -------
        list[set]
            Liste des composantes fortement connexes.
        """
        index = 0
        indices = {}
        lowlinks = {}
        stack = []
        on_stack = set()
        sccs = []

        def strongconnect(state):
            nonlocal index

            indices[state] = index
            lowlinks[state] = index
            index += 1

            stack.append(state)
            on_stack.add(state)

            for successor in self._successors(state):

                if successor not in indices:

                    strongconnect(successor)

                    lowlinks[state] = min(
                        lowlinks[state],
                        lowlinks[successor]
                    )

                elif successor in on_stack:

                    lowlinks[state] = min(
                        lowlinks[state],
                        indices[successor]
                    )

            if lowlinks[state] == indices[state]:

                component = set()

                while True:
                    w = stack.pop()
                    on_stack.remove(w)
                    component.add(w)

                    if w == state:
                        break

                sccs.append(component)

        for state in self.states:
            if state not in indices:
                strongconnect(state)

        return sccs

    def has_cycle(self):
        """
        Détermine si l'automate contient un cycle.

        Returns
        -------
        bool
            True s'il existe un cycle, False sinon.
        """
        visited = set()
        recursion_stack = set()

        def dfs(state):
            visited.add(state)
            recursion_stack.add(state)

            for successor in self._successors(state):

                if successor not in visited:
                    if dfs(successor):
                        return True

                elif successor in recursion_stack:
                    return True

            recursion_stack.remove(state)
            return False

        for state in self.states:
            if state not in visited:
                if dfs(state):
                    return True

        return False

    def has_cycle_from(self, start_state):
        """
        Détermine s'il existe un cycle atteignable depuis
        l'état donné.

        Parameters
        ----------
        start_state
            État de départ du parcours.

        Returns
        -------
        bool
        """
        if start_state not in self.states:
            raise ValueError(
                f"État inconnu : {start_state}"
            )

        visited = set()
        recursion_stack = set()

        def dfs(state):
            visited.add(state)
            recursion_stack.add(state)

            for successor in self._successors(state):

                if successor not in visited:

                    if dfs(successor):
                        return True

                elif successor in recursion_stack:
                    return True

            recursion_stack.remove(state)
            return False

        return dfs(start_state)

    def is_empty_language(self):
        """
        Décision du problème du langage vide.
        """
        visited = set()
        stack = [self.initial_state]

        while stack:
            state = stack.pop()

            if state in visited:
                continue

            visited.add(state)

            if state in self.final_states:
                return False

            for successor in self._successors(state):
                stack.append(successor)

        return True

    def accepts_some_word(self):
        return not self.is_empty_language()

    def is_infinite_language(self):
        """
        Décide si le langage reconnu par l'automate est infini.

        Returns
        -------
        bool
        """
        useful = self.useful_states()

        for scc in self.strongly_connected_components():

            scc &= useful

            if not scc:
                continue

            # Cycle non trivial
            if len(scc) > 1:
                return True

            # Cas d'une boucle sur soi-même
            state = next(iter(scc))

            if state in self._successors(state):
                return True

        return False

    def accepts_word(self, word):
        """
        Indique si l'automate accepte le mot donné.

        Parameters
        ----------
        word : iterable
            Mot à reconnaître.

        Returns
        -------
        bool
        """
        current_states = {self.initial_state}

        for symbol in word:

            next_states = set()

            for state in current_states:

                transition = self.transitions.get(
                    state,
                    {}
                ).get(symbol)

                if transition is None:
                    continue

                if isinstance(transition, str):
                    next_states.add(transition)
                else:
                    next_states.update(transition)

            current_states = next_states

            if not current_states:
                return False

        return bool(
            current_states & self.final_states
        )

    def recognizes(self, word):
        return self.accepts_word(word)

    def accepts(self, word):
        return self.accepts_word(word)

    def word_trace(self, word):
        """
        Calcule la trace d'exécution d'un mot.

        Parameters
        ----------
        word : iterable

        Returns
        -------
        list[set]
            États actifs après chaque étape.
        """
        current_states = {self.initial_state}

        trace = [current_states.copy()]

        for symbol in word:

            next_states = set()

            for state in current_states:

                transition = (
                    self.transitions
                    .get(state, {})
                    .get(symbol)
                )

                if transition is None:
                    continue

                if isinstance(transition, str):
                    next_states.add(transition)
                else:
                    next_states.update(transition)

            current_states = next_states

            trace.append(current_states.copy())

        return trace

    def reachable_states_from(self, start_state):
        """
        Calcule les états atteignables depuis un état donné.

        Parameters
        ----------
        start_state
            État de départ.

        Returns
        -------
        set
            Ensemble des états atteignables depuis start_state.
        """
        if start_state not in self.states:
            raise ValueError(
                f"État inconnu : {start_state}"
            )

        visited = set()
        stack = [start_state]

        while stack:
            state = stack.pop()

            if state in visited:
                continue

            visited.add(state)

            for successor in self._successors(state):
                if successor not in visited:
                    stack.append(successor)

        return visited

    def predecessors(self, state):
        """
        Calcule les prédécesseurs directs d'un état.

        Parameters
        ----------
        state
            État cible.

        Returns
        -------
        set
            Ensemble des états possédant une transition
            vers state.
        """
        if state not in self.states:
            raise ValueError(
                f"État inconnu : {state}"
            )

        predecessors = set()

        for source, transitions in self.transitions.items():

            for destination in transitions.values():

                if isinstance(destination, str):
                    if destination == state:
                        predecessors.add(source)
                else:
                    if state in destination:
                        predecessors.add(source)

        return predecessors

    def all_predecessors(self, state):
        """
        Calcule tous les prédécesseurs d'un état.

        Parameters
        ----------
        state

        Returns
        -------
        set
            États permettant d'atteindre state.
        """
        if state not in self.states:
            raise ValueError(
                f"État inconnu : {state}"
            )

        visited = set()
        stack = [state]

        while stack:
            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)

            for pred in self.predecessors(current):
                if pred not in visited:
                    stack.append(pred)

        return visited

    def is_complete(self):
        """
        Indique si l'automate est complet.

        Un automate est complet si chaque état possède
        une transition définie pour chaque symbole.

        Returns
        -------
        bool
        """
        for state in self.states:

            state_transitions = self.transitions.get(
                state,
                {}
            )

            for symbol in self.input_symbols:

                if symbol not in state_transitions:
                    return False

        return True

    def is_language_subset_of(self, other):
        """
        L(self) ⊆ L(other)
        """

        other = other.complete()

        from collections import deque

        initial = (
            self.initial_state,
            other.initial_state
        )

        visited = {initial}
        queue = deque([initial])

        while queue:

            q1, q2 = queue.popleft()

            if (
                q1 in self.final_states
                and q2 not in other.final_states
            ):
                return False

            for symbol in self.input_symbols:

                successor = (
                    self.transitions[q1][symbol],
                    other.transitions[q2][symbol]
                )

                if successor not in visited:
                    visited.add(successor)
                    queue.append(successor)

        return True

    def is_language_equal_to(self, other):
        """
        Test direct d'équivalence de langages.
        """
        if self.input_symbols != other.input_symbols:
            return False

        initial = (
            self.initial_state,
            other.initial_state
        )

        visited = {initial}
        queue = deque([initial])

        while queue:

            q1, q2 = queue.popleft()

            final1 = q1 in self.final_states
            final2 = q2 in other.final_states

            if final1 != final2:
                return False

            for symbol in self.input_symbols:

                successor = (
                    self.transitions[q1][symbol],
                    other.transitions[q2][symbol]
                )

                if successor not in visited:
                    visited.add(successor)
                    queue.append(successor)

        return True

    def find_isomorphism(self, other):

        if self.input_symbols != other.input_symbols:
            return None

        if len(self.states) != len(other.states):
            return None

        if len(self.final_states) != len(other.final_states):
            return None

        mapping = {}
        reverse_mapping = {}

        queue = deque([
            (self.initial_state, other.initial_state)
        ])

        while queue:

            q1, q2 = queue.popleft()

            if q1 in mapping:
                if mapping[q1] != q2:
                    return None
                continue

            if q2 in reverse_mapping:
                return None

            mapping[q1] = q2
            reverse_mapping[q2] = q1

            if (
                (q1 in self.final_states)
                !=
                (q2 in other.final_states)
            ):
                return None

            transitions1 = self.transitions.get(q1, {})
            transitions2 = other.transitions.get(q2, {})

            if set(transitions1) != set(transitions2):
                return None

            for symbol in transitions1:

                dest1 = transitions1[symbol]
                dest2 = transitions2[symbol]

                if isinstance(dest1, str):
                    queue.append((dest1, dest2))
                else:
                    if len(dest1) != len(dest2):
                        return None

        if len(mapping) != len(self.states):
            return None

        return mapping

    def is_isomorphic_to(self, other):

        mapping = self.find_isomorphism(other)

        if mapping is None:
            return False

        for state in self.states:

            image_state = mapping[state]

            for symbol, destination in self.transitions.get(
                state, {}
            ).items():

                image_destination = (
                    other.transitions[image_state][symbol]
                )

                # DFA / GNFA
                if isinstance(destination, str):

                    if mapping[destination] != image_destination:
                        return False

                # NFA
                else:

                    mapped_set = {
                        mapping[q]
                        for q in destination
                    }

                    if mapped_set != image_destination:
                        return False

        return True

    def is_prefix_closed(self):
        """
        Teste si le langage reconnu est préfixe clos.

        Returns
        -------
        bool
        """
        return (
            self.useful_states()
            <= self.final_states
        )

    def prefix_closure(self):
        """
        Calcule la fermeture préfixe du langage.
        """
        from automata.fa.dfa import DFA

        coaccessible = self.coaccessible_states()

        kwargs = {
            "states": set(self.states),
            "input_symbols": set(self.input_symbols),
            "transitions": {
                state: {
                    symbol: (
                        set(destination)
                        if isinstance(destination, (set, frozenset))
                        else destination
                    )
                    for symbol, destination in paths.items()
                }
                for state, paths in self.transitions.items()
            },
            "initial_state": self.initial_state,
            "final_states": coaccessible
        }

        if isinstance(self, DFA):
            kwargs["allow_partial"] = self.allow_partial

        return self.__class__(**kwargs)

    def are_distinguishable(self, p, q):

        from collections import deque

        start = (p, q)

        queue = deque([start])
        visited = {start}

        while queue:

            s1, s2 = queue.popleft()

            accepting1 = s1 in self.final_states
            accepting2 = s2 in self.final_states

            if accepting1 != accepting2:
                return True

            for symbol in self.input_symbols:

                succ1 = self._successors_symbol(
                    s1,
                    symbol
                )

                succ2 = self._successors_symbol(
                    s2,
                    symbol
                )

                for a in succ1:
                    for b in succ2:

                        pair = (a, b)

                        if pair not in visited:
                            visited.add(pair)
                            queue.append(pair)

        return False

    def distinguishable_pairs(self):
        """
        Calcule tous les couples d'états distinguables.

        Returns
        -------
        set[frozenset]
            Ensemble des couples distinguables.
        """
        states = list(self.states)
        result = set()

        for i in range(len(states)):
            for j in range(i + 1, len(states)):

                p = states[i]
                q = states[j]

                if self.are_distinguishable(p, q):
                    result.add(frozenset((p, q)))

        return result

    def equivalent_pairs(self):
        states = list(self.states)
        distinguished = self.distinguishable_pairs()

        result = set()

        for i in range(len(states)):
            for j in range(i + 1, len(states)):

                pair = frozenset((states[i], states[j]))

                if pair not in distinguished:
                    result.add(pair)

        return result

    def myhill_nerode_classes(self):
        """
        Calcule les classes d'équivalence de Myhill-Nerode.

        Returns
        -------
        list[set]
            Liste des classes d'équivalence.
        """
        states = set(self.states)

        # Graphe des équivalences
        adjacency = {
            state: set()
            for state in states
        }

        for pair in self.equivalent_pairs():

            p, q = tuple(pair)

            adjacency[p].add(q)
            adjacency[q].add(p)

        visited = set()
        classes = []

        for state in states:

            if state in visited:
                continue

            component = set()
            stack = [state]

            while stack:

                current = stack.pop()

                if current in visited:
                    continue

                visited.add(current)
                component.add(current)

                stack.extend(
                    adjacency[current] - visited
                )

            classes.append(component)

        return classes

    def myhill_nerode_class(self, state):
        """
        Renvoie la classe d'équivalence d'un état.
        """
        for cls in self.myhill_nerode_classes():
            if state in cls:
                return cls

        return None

    def myhill_nerode_index(self):
        """
        Indice de Myhill-Nerode.
        """
        return len(
            self.myhill_nerode_classes()
        )

    def is_minimal(self):
        return len(self.equivalent_pairs()) == 0

    def is_deterministic(self):
        for transitions in self.transitions.values():

            for destination in transitions.values():

                if isinstance(
                    destination,
                    (set, frozenset)
                ):
                    if len(destination) > 1:
                        return False

            return True

    def epsilon_closure(self, states):
        """
        Calcule l'ε-fermeture d'un ensemble d'états.

        Parameters
        ----------
        states : iterable

        Returns
        -------
        set
        """
        closure = set(states)
        stack = list(states)

        while stack:

            state = stack.pop()

            epsilon_successors = (
                self.transitions
                .get(state, {})
                .get("", set())
            )

            if isinstance(
                epsilon_successors,
                str
            ):
                epsilon_successors = {
                    epsilon_successors
                }

            for successor in epsilon_successors:

                if successor not in closure:

                    closure.add(successor)
                    stack.append(successor)

        return closure

    def epsilon_closure_state(self, state):
        """
        Calcule l'ε-fermeture d'un état.
        """
        return self.epsilon_closure({state})

    def is_universal_language(self):
        automaton = self

        if not automaton.is_deterministic():
            automaton = automaton.determinize()

        automaton = automaton.complete()

        return (
            automaton
            .complement()
            .is_empty_language()
        )

    def states_after_word(self, word):
        """
        Calcule l'ensemble des états atteignables après
        lecture d'un mot.

        Parameters
        ----------
        word : iterable

        Returns
        -------
        set
        """
        current_states = {self.initial_state}

        for symbol in word:

            next_states = set()

            for state in current_states:
                next_states.update(
                    self._successors_symbol(
                        state,
                        symbol
                    )
                )

            current_states = next_states

        return current_states

    def is_homomorphism(
        self,
        other,
        mapping
    ):
        """
        Vérifie qu'une application d'états est un
        morphisme d'automates.

        Parameters
        ----------
        other
        mapping : dict

        Returns
        -------
        bool
        """

        if mapping[self.initial_state] != (
            other.initial_state
        ):
            return False

        for final_state in self.final_states:

            if (
                mapping[final_state]
                not in other.final_states
            ):
                return False

        for source, transitions in (
            self.transitions.items()
        ):

            image_source = mapping[source]

            for symbol, destination in (
                transitions.items()
            ):

                # DFA
                if isinstance(destination, str):

                    left = mapping[destination]

                    right = (
                        other.transitions
                        [image_source]
                        [symbol]
                    )

                    if left != right:
                        return False

                # NFA
                else:

                    left = {
                        mapping[q]
                        for q in destination
                    }

                    right = (
                        other.transitions
                        [image_source]
                        [symbol]
                    )

                    if left != right:
                        return False

        return True

    def syntactic_monoid(self):
        """
        Construit le monoïde syntaxique.

        Returns
        -------
        set
        """

        states = list(self.states)

        index = {
            state: i
            for i, state in enumerate(states)
        }

        generators = {
            self._symbol_transformation(symbol)
            for symbol in self.input_symbols
        }

        identity = tuple(states)

        monoid = {identity} | generators

        queue = deque(monoid)

        while queue:

            t1 = queue.popleft()

            for t2 in list(monoid):

                composed = tuple(
                    t2[index[s]]
                    for s in t1
                )

                if composed not in monoid:

                    monoid.add(composed)
                    queue.append(composed)

        return monoid

    def syntactic_monoid_size(self):
        return len(
            self.syntactic_monoid()
        )

    def syntactic_monoid(self):
        return (
            self.minimize()
            .transition_monoid()
        )

    def transition_monoid(self):
        """
        Calcule le monoïde de transition d'un DFA complet.

        Returns
        -------
        set[tuple]
            Ensemble des transformations.
        """
        if not self.is_complete():
            raise ValueError(
                "Le DFA doit être complet."
            )

        states = tuple(
            sorted(self.states, key=repr)
        )

        index = {
        state: i
            for i, state in enumerate(states)
        }

        identity = tuple(states)

        generators = {
            tuple(
                self.transitions[state][symbol]
                for state in states
        )
            for symbol in self.input_symbols
        }

        def compose(t1, t2):
            return tuple(
            t2[index[state]]
                for state in t1
            )

        monoid = {identity}
        queue = deque([identity])

        while queue:
            transformation = queue.popleft()

            for generator in generators :

                composed = compose(
                transformation,
                generator
                )

                if composed not in monoid:
                    monoid.add(composed)
                    queue.append(composed)

        return monoid