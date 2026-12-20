import pytest
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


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
def dfa_non_minimal():

    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"}
        },
        initial_state="q0",
        final_states={"q0", "q1"}
    )

@pytest.fixture
def dfa_equivalent():

    return ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a", "b"},
        transitions={
            "p0": {
                "a": "p1",
                "b": "p0"
            },
            "p1": {
                "a": "p0",
                "b": "p1"
            }
        },
        initial_state="p0",
        final_states={"p1"}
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



def test_bfs():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.bfs() == ['q0', 'q1', 'q2']

def test_accessible_states():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q2'},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.accessible_states() == {'q0', 'q1', 'q2'}

def test_is_accessible_true():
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

    assert dfa.is_accessible('q2')

def test_is_accessible_false():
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

    assert not dfa.is_accessible('q3')

def test_coaccessible_states():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q2"},
            "q3": {"a": "q3"}
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True
    )

    assert dfa.coaccessible_states() == {
        "q0", "q1", "q2"
    }

def test_useful_states():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3', 'q4'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'},
            'q3': {'a': 'q3'},
            'q4': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.useful_states() == {
        'q0',
        'q1',
        'q2'
    }

def test_is_trim_true():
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

    assert dfa.is_trim()

def test_is_trim_false():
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

    assert not dfa.is_trim()

def test_strongly_connected_components_single():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    sccs = dfa.strongly_connected_components()

    assert len(sccs) == 1
    assert sccs[0] == {'q0', 'q1'}

def test_strongly_connected_components_multiple():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q0'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    sccs = [frozenset(c) for c in dfa.strongly_connected_components()]

    assert frozenset({'q0', 'q1'}) in sccs
    assert frozenset({'q2'}) in sccs

def test_has_cycle_false():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert not dfa.has_cycle()

def test_has_cycle_true():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q0'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    assert dfa.has_cycle()

def test_has_self_loop():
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

    assert dfa.has_cycle()

def test_has_cycle_from_true():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.has_cycle_from('q0')

def test_has_cycle_from_false():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert not dfa.has_cycle_from('q0')

def test_has_cycle_from_restricted():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q1'},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.has_cycle_from('q0')
    assert dfa.has_cycle_from('q3')

def test_empty_language():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {},
            'q2': {}
            },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.is_empty_language()

def test_non_empty_language():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert not dfa.is_empty_language()

def test_infinite_language():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.is_infinite_language()

def test_finite_language():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert not dfa.is_infinite_language()

def test_cycle_not_useful():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {},
            'q2': {'a': 'q3'},
            'q3': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    assert not dfa.is_infinite_language()

def test_accepts_word():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.accepts_word("ab")

def test_accepts_word():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'b': 'q2'},
            'q2': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.accepts_word("ab")

def test_accepts_empty_word():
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

    assert dfa.accepts_word("")

def test_word_trace():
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

    assert dfa.word_trace("ab") == [
        {'q0'},
        {'q1'},
        {'q2'}
    ]

def test_empty_word_trace():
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

    assert dfa.word_trace("") == [
        {'q0'}
    ]

def test_reachable_states_from():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2', 'q3'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {},
            'q3': {'a': 'q3'}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.reachable_states_from('q1') == {
        'q1',
        'q2'
    }

def test_reachable_states_from_self_loop():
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

    assert dfa.reachable_states_from('q0') == {'q0'}

def test_predecessors():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.predecessors('q2') == {'q1'}

def test_all_predecessors():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q2'},
        allow_partial=True
    )

    assert dfa.all_predecessors('q2') == {
        'q0', 'q1', 'q2'
    }

def test_is_complete_true():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q0', 'b': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    assert dfa.is_complete()

def test_is_complete_false():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q0', 'b': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    assert not dfa.is_complete()

def test_language_inclusion_true(dfa1, dfa_equivalent):

    assert dfa1.is_language_subset_of(
        dfa_equivalent
    )

def test_language_inclusion_false(dfa1, dfa2):
    assert not dfa1.is_language_subset_of(dfa2)

def test_language_equality_true(dfa1, dfa_equivalent):

    assert dfa1.is_language_equal_to(
        dfa_equivalent
    )

def test_language_equality_false(dfa1, dfa2):
    assert not dfa1.is_language_equal_to(dfa2)

def test_isomorphic(dfa1, dfa_equivalent):

    assert dfa1.is_isomorphic_to(
        dfa_equivalent
    )

def test_not_isomorphic(dfa1, dfa2):
    assert not dfa1.is_isomorphic_to(dfa2)

def test_prefix_closed_true():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q0', 'q1', 'q2'},
        allow_partial=True
    )

    assert dfa.is_prefix_closed()

def test_prefix_closed_false():
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q2'},
            'q2': {'a': 'q2'}
        },
        initial_state='q0',
        final_states={'q0', 'q2'},
        allow_partial=True
    )

    assert not dfa.is_prefix_closed()

def test_distinguishable_pairs(dfa):

    pairs = dfa.distinguishable_pairs()

    assert frozenset({"q0", "q1"}) in pairs

def test_myhill_nerode_classes(dfa_non_minimal):

    classes = [
        frozenset(c)
        for c in dfa_non_minimal.myhill_nerode_classes()
    ]

    assert frozenset({"q0", "q1"}) in classes

def test_is_minimal_true(dfa):
    assert dfa.is_minimal()

def test_is_minimal_false(dfa_non_minimal):

    assert not dfa_non_minimal.is_minimal()

def test_is_deterministic_true():
    dfa = ExtendedDFA(
        states={'q0', 'q1'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'}
        },
        initial_state='q0',
        final_states={'q1'},
        allow_partial=True
    )

    assert dfa.is_deterministic()

def test_is_deterministic_false():
    nfa = ExtendedNFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': {'q1', 'q2'}},
            'q1': {},
            'q2': {}
        },
        initial_state='q0',
        final_states={'q1'}
    )

    assert not nfa.is_deterministic()

def test_universal_language():

    dfa = ExtendedDFA(
        states={'q0'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {
                'a': 'q0',
                'b': 'q0'
            }
        },
        initial_state='q0',
        final_states={'q0'},
        allow_partial=True
    )

    assert dfa.is_universal_language()

def test_non_universal_language():

    dfa = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q0'}
        },
        initial_state='q0',
        final_states=set(),
        allow_partial=True
    )

    assert not dfa.is_universal_language()