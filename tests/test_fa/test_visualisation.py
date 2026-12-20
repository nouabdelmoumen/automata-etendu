import shutil
import xml.etree.ElementTree as ET

import pytest
from graphviz import Source

from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "0", "b": "2"}
        },
        initial_state="0",
        final_states={"0"}
    )


@pytest.fixture
def nfa():
    return ExtendedNFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"": {"1"}},
            "1": {"a": {"1", "2"}, "b": {"2"}},
            "2": {}
        },
        initial_state="0",
        final_states={"2"}
    )


requires_graphviz = pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Le moteur Graphviz (dot) est absent du PATH"
)


# ============================================================
# 1. Tests de dot()
# ============================================================

def test_dot_return_type(dfa):
    assert isinstance(dfa.dot(), str)


def test_dot_structure(dfa):
    result = dfa.dot()

    assert result.startswith("digraph {")
    assert result.endswith("}")
    assert "rankdir=LR" in result


def test_dot_initial_state(dfa):
    result = dfa.dot()

    assert "__start__ -> s0" in result


def test_dot_final_state(dfa):
    assert 's0 [label="0" shape=doublecircle]' in dfa.dot()


def test_dot_non_final_states(dfa):
    result = dfa.dot()

    assert 's1 [label="1" shape=circle]' in result
    assert 's2 [label="2" shape=circle]' in result


@pytest.mark.parametrize(
    "source,target,symbol",
    [
        ("s0", "s1", "a"),
        ("s1", "s2", "a"),
        ("s2", "s0", "a"),
        ("s0", "s0", "b"),
        ("s1", "s1", "b"),
        ("s2", "s2", "b")
    ]
)
def test_dot_transitions(dfa, source, target, symbol):
    result = dfa.dot()

    assert f'{source} -> {target} [label="{symbol}"]' in result


def test_dot_epsilon_transition(nfa):
    assert 's0 -> s1 [label="ε"]' in nfa.dot()


def test_dot_grouped_transitions(nfa):
    assert 's1 -> s2 [label="a, b"]' in nfa.dot()


def test_dot_nondeterministic_transitions(nfa):
    result = nfa.dot()

    assert 's1 -> s1 [label="a"]' in result
    assert 's1 -> s2 [label="a, b"]' in result


# ============================================================
# 2. Tests de tikz()
# ============================================================

def test_tikz_return_type(dfa):
    assert isinstance(dfa.tikz(), str)


def test_tikz_structure(dfa):
    result = dfa.tikz()

    assert result.startswith(r"\begin{tikzpicture}")
    assert result.endswith(r"\end{tikzpicture}")


def test_tikz_initial_and_final_state(dfa):
    result = dfa.tikz()

    assert r"\node[state, initial, accepting] (s0)" in result


def test_tikz_non_final_states(dfa):
    result = dfa.tikz()

    assert r"\node[state] (s1)" in result
    assert r"\node[state] (s2)" in result


def test_tikz_number_of_states(dfa):
    assert dfa.tikz().count(r"\node[") == len(dfa.states)


def test_tikz_loops(dfa):
    assert dfa.tikz().count("loop above") == 3


def test_tikz_transitions(dfa):
    assert dfa.tikz().count(r"\path[->]") == 6


def test_tikz_epsilon_transition(nfa):
    assert r"$\varepsilon$" in nfa.tikz()


def test_tikz_grouped_transitions(nfa):
    assert "{a, b}" in nfa.tikz()


def test_tikz_bidirectional_transitions():
    d = ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "0"}
        },
        initial_state="0",
        final_states={"1"}
    )

    assert d.tikz().count("bend left") == 2


# ============================================================
# 3. Tests de latex()
# ============================================================

def test_latex_return_type(dfa):
    assert isinstance(dfa.latex(), str)


def test_latex_document_class(dfa):
    assert r"\documentclass" in dfa.latex()


def test_latex_packages(dfa):
    result = dfa.latex()

    assert r"\usepackage{tikz}" in result
    assert r"\usetikzlibrary{automata" in result


def test_latex_document_structure(dfa):
    result = dfa.latex()

    assert r"\begin{document}" in result
    assert result.endswith(r"\end{document}")


def test_latex_contains_tikz(dfa):
    assert dfa.tikz() in dfa.latex()


# ============================================================
# 4. Tests de graph()
# ============================================================

def test_graph_return_type(dfa):
    assert isinstance(dfa.graph(), Source)


def test_graph_source(dfa):
    assert dfa.graph().source.strip() == dfa.dot().strip()


def test_graph_nfa_source(nfa):
    assert nfa.graph().source.strip() == nfa.dot().strip()


# ============================================================
# 5. Tests de svg(), png() et pdf()
# ============================================================

@requires_graphviz
@pytest.mark.parametrize("method", ["svg", "png", "pdf"])
def test_render_return_type(dfa, method):
    result = getattr(dfa, method)()

    assert isinstance(result, bytes)
    assert len(result) > 0


@requires_graphviz
def test_svg_content(dfa):
    result = dfa.svg()
    root = ET.fromstring(result)

    assert root.tag == "{http://www.w3.org/2000/svg}svg"


@requires_graphviz
def test_png_signature(dfa):
    result = dfa.png()

    assert result.startswith(b"\x89PNG\r\n\x1a\n")


@requires_graphviz
def test_pdf_signature(dfa):
    result = dfa.pdf()

    assert result.startswith(b"%PDF-")


@requires_graphviz
@pytest.mark.parametrize("method", ["svg", "png", "pdf"])
def test_render_file_creation(dfa, tmp_path, method):
    filename = tmp_path / f"automate.{method}"

    result = getattr(dfa, method)(filename)

    assert filename.is_file()
    assert filename.stat().st_size > 0
    assert filename.read_bytes() == result


@requires_graphviz
@pytest.mark.parametrize("method", ["svg", "png", "pdf"])
def test_render_string_filename(dfa, tmp_path, method):
    filename = tmp_path / f"automate.{method}"

    result = getattr(dfa, method)(str(filename))

    assert filename.read_bytes() == result


@requires_graphviz
@pytest.mark.parametrize("method", ["svg", "png", "pdf"])
def test_render_nfa(nfa, method):
    result = getattr(nfa, method)()

    assert isinstance(result, bytes)
    assert len(result) > 0


# ============================================================
# 6. Cas particuliers
# ============================================================

def test_visualisation_empty_language():
    d = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {"a": "0"}},
        initial_state="0",
        final_states=set()
    )

    assert "doublecircle" not in d.dot()
    assert "accepting" not in d.tikz()


def test_visualisation_epsilon_language():
    d = ExtendedDFA(
        states={"0"},
        input_symbols=set(),
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"}
    )

    assert 's0 [label="0" shape=doublecircle]' in d.dot()
    assert "initial, accepting" in d.tikz()


def test_visualisation_isolated_state():
    n = ExtendedNFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {}, "1": {}},
        initial_state="0",
        final_states={"1"}
    )

    assert 's1 [label="1" shape=doublecircle]' in n.dot()
    assert r"\node[state, accepting] (s1)" in n.tikz()


def test_dot_escape_quotes():
    assert ExtendedDFA._dot_quote('q"0') == r'"q\"0"'


def test_dot_escape_backslash():
    assert ExtendedDFA._dot_quote("q\\0") == r'"q\\0"'


def test_dot_escape_newline():
    assert ExtendedDFA._dot_quote("q\n0") == r'"q\n0"'


@pytest.mark.parametrize(
    "character,expected",
    [
        ("_", r"\_"),
        ("%", r"\%"),
        ("&", r"\&"),
        ("#", r"\#"),
        ("$", r"\$"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("\\", r"\textbackslash{}"),
        ("^", r"\textasciicircum{}"),
        ("~", r"\textasciitilde{}")
    ]
)
def test_latex_escape(character, expected):
    assert ExtendedDFA._latex_escape(character) == expected


def test_visualisation_distinct_state_identifiers():
    d = ExtendedDFA(
        states={1, "1"},
        input_symbols={"a"},
        transitions={
            1: {"a": "1"},
            "1": {"a": 1}
        },
        initial_state=1,
        final_states={"1"}
    )

    identifiers = d._visualisation_state_ids()

    assert len(identifiers) == 2
    assert len(set(identifiers.values())) == 2


# ============================================================
# 7. Immutabilité et reproductibilité
# ============================================================

@pytest.mark.parametrize(
    "method",
    ["dot", "tikz", "latex", "graph"]
)
def test_visualisation_immutability(dfa, method):
    original = dfa.input_parameters

    getattr(dfa, method)()

    assert dfa.input_parameters == original


@requires_graphviz
@pytest.mark.parametrize("method", ["svg", "png", "pdf"])
def test_render_immutability(dfa, method):
    original = dfa.input_parameters

    getattr(dfa, method)()

    assert dfa.input_parameters == original


@pytest.mark.parametrize("method", ["dot", "tikz", "latex"])
def test_visualisation_reproducibility(dfa, method):
    first = getattr(dfa, method)()
    second = getattr(dfa, method)()

    assert first == second