import pytest
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.regex.mixins.libs import Libs


@pytest.fixture
def regex_ab():
    return Libs("ab")


@pytest.fixture
def regex_a_star():
    return Libs("a*")


@pytest.fixture
def dfa1():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"}
        },
        initial_state="q0",
        final_states={"q0"}
    )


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


def test_derivative(regex_a_star):
    derivative = regex_a_star.derivative("a")

    assert derivative.nullable()


def test_derivative_word(regex_ab):
    derivative = regex_ab.derivative_word("ab")

    assert derivative.nullable()


def test_derivative_word_rejected(regex_ab):
    derivative = regex_ab.derivative_word("aa")

    assert not derivative.nullable()

def test_brzozowski_minimize(dfa1):
    result = dfa1.brzozowski_minimize()

    assert result.is_minimal()

    for word in ["", "a", "aa", "ab", "aba", "bba"]:
        assert (
            result.accepts_input(word)
            == dfa1.accepts_input(word)
        )

def test_regex_to_nfa(regex_ab):
    nfa = regex_ab.to_nfa()

    assert nfa.accepts_input("ab")

    assert not nfa.accepts_input("")
    assert not nfa.accepts_input("a")
    assert not nfa.accepts_input("ba")

def test_nfa_to_dfa(nfa):
    dfa = nfa.determinize()

    assert dfa.is_deterministic()

    for word in ["", "a", "aa", "b"]:
        assert (
            dfa.accepts_input(word)
            == nfa.accepts_input(word)
        )

def test_dfa_to_regex():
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

    regex = dfa.to_regex()

    assert isinstance(regex, str)
    assert "a" in regex

def test_dfa_to_regex_arden():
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

    regex = dfa.to_regex_arden()

    assert isinstance(regex, str)
    assert "a" in regex




def test_to_regular_grammar():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {}
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

    grammar = dfa.to_regular_grammar()

    assert grammar["start"] == "q0"

    assert grammar["non_terminals"] == {
        "q0", "q1"
    }

    assert "ε" in grammar["productions"]["q1"]
    assert "aq1" in grammar["productions"]["q0"]

def test_from_regular_grammar():
    grammar = {
        "start": "S",
        "non_terminals": {"S", "A"},
        "terminals": {"a", "b"},
        "productions": {
            "S": {"aA"},
            "A": {"b"}
        }
    }

    automaton = ExtendedNFA.from_regular_grammar(
        grammar
    )

    assert automaton.accepts_input("ab")

    assert not automaton.accepts_input("")
    assert not automaton.accepts_input("a")

def test_derivation_tree(grammar):
    tree = grammar.derivation_tree("ab")

    assert tree == (
        "S",
        [
            ("a", []),
            (
                "A",
                [
                    ("b", [])
                ]
            )
        ]
    )


def test_arden():
    result = Libs.arden("a", "b")

    assert result == "(a)*b"


def test_arden_without_loop():
    result = Libs.arden(None, "b")

    assert result == "b"


def test_arden_empty_language():
    result = Libs.arden("a", None)

    assert result == "∅"


def test_arden_invalid():
    with pytest.raises(ValueError):
        Libs.arden("ε", "b")


def test_rational_equations():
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

    equations = dfa.rational_equations()

    assert equations["q0"]["vars"]["q1"] == "a"
    assert equations["q1"]["const"] == "ε"


def test_solve_rational_equations():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"}
        },
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True
    )

    equations = dfa.rational_equations()

    regex = dfa.solve_rational_equations(
        equations
    )

    assert isinstance(regex, str)
    assert "a" in regex
    assert "*" in regex