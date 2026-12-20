import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q2", "b": "q1"},
            "q2": {"a": "q0", "b": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_successors_graph(dfa):
    assert dfa.successors_graph("q0") == {"q0", "q1"}
    assert dfa.successors_graph("q1") == {"q1", "q2"}
    assert dfa.successors_graph("q2") == {"q0", "q2"}


def test_predecessors_graph(dfa):
    assert dfa.predecessors_graph("q0") == {"q0", "q2"}
    assert dfa.predecessors_graph("q1") == {"q0", "q1"}
    assert dfa.predecessors_graph("q2") == {"q1", "q2"}


def test_immutable_result(dfa):
    assert isinstance(
        dfa.successors_graph("q0"), frozenset
    )
    assert isinstance(
        dfa.predecessors_graph("q0"), frozenset
    )