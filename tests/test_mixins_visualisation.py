import pytest
import shutil

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": "q1",
                "b": "q1"
            },
            "q1": {
                "a": "q1",
                "b": "q0"
            }
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True
    )

def test_to_dot(dfa):
    dot = dfa.to_dot()

    assert isinstance(dot, str)

    assert "digraph" in dot
    assert "q0" in dot
    assert "q1" in dot

    assert "doublecircle" in dot


def test_to_dot_grouped_labels(dfa):
    dot = dfa.to_dot()

    assert 'label="a, b"' in dot

def test_to_svg(dfa):
    pytest.importorskip("graphviz")

    if shutil.which("dot") is None:
        pytest.skip("Graphviz n'est pas installé")

    svg = dfa.to_svg()

    assert isinstance(svg, str)
    assert "<svg" in svg
    assert "</svg>" in svg

def test_to_pdf(dfa, tmp_path):
    pytest.importorskip("graphviz")

    if shutil.which("dot") is None:
        pytest.skip("Graphviz n'est pas installé")

    filename = tmp_path / "automate"

    dfa.to_pdf(str(filename))

    assert (tmp_path / "automate.pdf").exists()

def test_to_tikz(dfa):
    tikz = dfa.to_tikz()

    assert isinstance(tikz, str)

    assert r"\begin{tikzpicture}" in tikz
    assert r"\end{tikzpicture}" in tikz

    assert "q0" in tikz
    assert "q1" in tikz