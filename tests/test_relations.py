import pytest

from automata_extensions.fa.dfa import ExtendedDFA


def test_myhill_nerode_quotient():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2"}
        },
        initial_state="q0",
        final_states={"q1", "q2"},
        allow_partial=True
    )

    quotient = dfa.myhill_nerode_quotient()

    assert len(quotient.states) == 2

    for word in ["", "a", "aa", "aaa"]:
        assert (
            quotient.accepts_input(word)
            == dfa.accepts_input(word)
        )

def test_residual_automaton():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

    residual = dfa.residual_automaton()

    assert len(residual.states) == 2

    for word in ["", "a", "aa", "aaa"]:
        assert (
            residual.accepts_input(word)
            == dfa.accepts_input(word)
        )

def test_is_homomorphism():
    dfa1 = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

    dfa2 = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p1"}
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True
    )

    mapping = {
        "q0": "p0",
        "q1": "p1"
    }

    assert dfa1.is_homomorphism(
        dfa2,
        mapping
    )

def test_is_homomorphism_false():
    dfa1 = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

    dfa2 = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p1"}
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True
    )

    mapping = {
        "q0": "p1",
        "q1": "p0"
    }

    assert not dfa1.is_homomorphism(
        dfa2,
        mapping
    )

def test_apply_morphism():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

    mapping = {
        "q0": "p0",
        "q1": "p1"
    }

    result = dfa.apply_morphism(mapping)

    assert set(result.states) == {"p0", "p1"}

    assert result.initial_state == "p0"
    assert set(result.final_states) == {"p1"}
    assert result.transitions["p0"]["a"] == "p1"

def test_transition_monoid():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"}
        },
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True
    )

    monoid = dfa.transition_monoid()

    assert len(monoid) == 2

def test_syntactic_monoid():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"}
        },
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True
    )

    monoid = dfa.syntactic_monoid()

    assert len(monoid) == 2

def test_syntactic_monoid_size():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"}
        },
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True
    )

    assert dfa.syntactic_monoid_size() == 2