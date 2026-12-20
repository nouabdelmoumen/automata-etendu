import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4", "q5"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3"},
            "q2": {"a": "q4"},
            "q3": {},
            "q4": {},
            "q5": {},
        },
        initial_state="q0",
        final_states={"q3", "q4"},
        allow_partial=True,
    )


def test_bfs(dfa):
    assert dfa.bfs() == [
        "q0", "q1", "q2", "q3", "q4"
    ]


def test_dfs_iterative(dfa):
    assert dfa.dfs() == [
        "q0", "q1", "q3", "q2", "q4"
    ]


def test_dfs_recursive(dfa):
    assert dfa.dfs(recursive=True) == [
        "q0", "q1", "q3", "q2", "q4"
    ]


def test_bfs_from_state(dfa):
    assert dfa.bfs("q1") == ["q1", "q3"]


def test_dfs_from_state(dfa):
    assert dfa.dfs("q2") == ["q2", "q4"]


def test_unreachable_state(dfa):
    assert "q5" not in dfa.bfs()
    assert "q5" not in dfa.dfs()


def test_single_state(dfa):
    assert dfa.bfs("q5") == ["q5"]
    assert dfa.dfs("q5") == ["q5"]