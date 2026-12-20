import pytest
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


@pytest.fixture
def nfa():
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {}
        },
        initial_state="q0",
        final_states={"q2"}
    )

@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

@pytest.fixture
def dfa1():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q0", "b": "q1"}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )


@pytest.fixture
def dfa2():
    return ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a", "b"},
        transitions={
            "p0": {"a": "p1", "b": "p0"},
            "p1": {"a": "p1", "b": "p0"}
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True
    )



def test_trim():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    trimmed = dfa.trim()

    assert trimmed.states == {
        'q0',
        'q1',
        'q2'
    }

def test_induced_subautomaton():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    sub = dfa.induced_subautomaton(
        {'q0', 'q1'}
    )

    assert sub.states == {
        'q0',
        'q1'
    }

    assert sub.final_states == set()

    assert sub.transitions == {
        'q0': {'a': 'q1'},
        'q1': {}
    }
#########################################################################
def test_complete():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    completed = dfa.complete()

    assert completed.is_complete()

def test_complete_sink_state(dfa):

    completed = dfa.complete(
        sink_state="⊥"
    )

    assert "⊥" in completed.states

    assert completed.transitions["⊥"] == {
        "a": "⊥",
        "b": "⊥"
    }

def test_complete_already_complete(dfa):
    completed = dfa.complete()

    assert completed.is_complete()
    #####################################################################################

def test_complement():
    dfa = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )

    comp = dfa.complement()

    assert comp.final_states == set()

def test_complement_after_completion():
    dfa = ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )

    comp = dfa.complement()

    assert comp.is_complete()

def test_product_accessible_states(dfa1, dfa2):

    product = dfa1._product_graph(dfa2)

    states, _, _ = product

    assert (
        dfa1.initial_state,
        dfa2.initial_state
    ) in states

def test_prefix_closure():

    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    closure = dfa.prefix_closure()

    assert closure.final_states == {
        'q0',
        'q1',
        'q2'
    }

def test_minimize(dfa):

    minimized = dfa.minimize()

    assert minimized.is_minimal()
    assert minimized.is_language_equal_to(dfa)

#def test_determinize():

 #   dfa = nfa.determinize()

  #  assert dfa.is_deterministic()

#assert (
 #   dfa.is_language_equal_to(nfa)
#)

def test_determinize_language_preservation(nfa):

    dfa = nfa.determinize()

    assert dfa.is_language_equal_to(nfa)

def test_reverse():
    from automata_extensions.fa.dfa import ExtendedDFA

    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {}
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True
    )

    reversed_automaton = dfa.reverse()

    assert reversed_automaton.accepts_input("ba")
    assert not reversed_automaton.accepts_input("ab")

def test_remove_epsilon_transitions(nfa):
    result = nfa.remove_epsilon_transitions()

    for transitions in result.transitions.values():
        assert "" not in transitions

    assert result.accepts_input("a")
    assert not result.accepts_input("")


def test_gnfa_state_elimination():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {}
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True
    )

    regex = dfa.to_regex()

    assert isinstance(regex, str)
    assert regex
    assert "a" in regex
    assert "b" in regex