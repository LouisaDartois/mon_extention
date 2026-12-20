import pytest

from automata_extensions.fa.dfa import ExtendedDFA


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



def test_accessible_states():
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
    assert dfa.accessible_states() == {'q0', 'q1', 'q2'}

def test_union(dfa1, dfa2):
    result = dfa1.union(dfa2)

    assert result.accepts_input("a")
    assert result.accepts_input("aa")
    assert result.accepts_input("ab")

    assert not result.accepts_input("")
    assert not result.accepts_input("bb")

def test_intersection(dfa1, dfa2):
    result = dfa1.intersection(dfa2)

    assert result.accepts_input("a")
    assert result.accepts_input("ba")
    assert result.accepts_input("aaa")

    assert not result.accepts_input("aba")
    assert not result.accepts_input("a*")
    assert not result.accepts_input("ab")

def test_difference(dfa1, dfa2):
    result = dfa1.difference(dfa2)

    assert result.accepts_input("ab")
    assert result.accepts_input("abb")

    assert not result.accepts_input("a")
    assert not result.accepts_input("aa")

def test_concatenate(dfa1, dfa2):
    result = dfa1.concatenate(dfa2)

    assert result.accepts_input("aa")
    assert result.accepts_input("aba")

    assert not result.accepts_input("")
    assert not result.accepts_input("b")


def test_kleene_star():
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

    result = dfa.kleene_star()

    assert result.accepts_input("")
    assert result.accepts_input("ab")
    assert result.accepts_input("abab")
    assert result.accepts_input("ababab")

    assert not result.accepts_input("a")
    assert not result.accepts_input("aba")

def test_left_quotient():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {"b": "q3"},
            "q3": {}
        },
        initial_state="q0",
        final_states={"q2", "q3"},
        allow_partial=True
    )

    result = dfa.left_quotient("a")

    assert result.accepts_input("b")
    assert result.accepts_input("bb")

    assert not result.accepts_input("")
    assert not result.accepts_input("a")

def test_right_quotient():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2", "b": "q3"},
            "q2": {"b": "q3"},
            "q3": {}
        },
        initial_state="q0",
        final_states={"q3"},
        allow_partial=True
    )

    result = dfa.right_quotient("b")

    assert result.accepts_input("a")
    assert result.accepts_input("aa")

    assert not result.accepts_input("")
    assert not result.accepts_input("b")