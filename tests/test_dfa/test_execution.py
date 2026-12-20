import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "trap"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "trap"},
            "q1": {"a": "trap", "b": "q1"},
            "trap": {"a": "trap", "b": "trap"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


@pytest.fixture
def partial_dfa():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


# Tests de la trace d'exécution.


def test_execution_trace_accepted(dfa):
    assert dfa.execution_trace("abb") == [
        ("q0", "a", "q1"),
        ("q1", "b", "q1"),
        ("q1", "b", "q1"),
    ]


def test_execution_trace_rejected(dfa):
    assert dfa.execution_trace("aba") == [
        ("q0", "a", "q1"),
        ("q1", "b", "q1"),
        ("q1", "a", "trap"),
    ]


def test_execution_trace_empty_word(dfa):
    assert dfa.execution_trace("") == []


def test_execution_trace_unknown_symbol(dfa):
    assert dfa.execution_trace("acb") == [
        ("q0", "a", "q1"),
    ]


def test_execution_trace_return_type(dfa):
    trace = dfa.execution_trace("abb")

    assert isinstance(trace, list)

    for transition in trace:
        assert isinstance(transition, tuple)
        assert len(transition) == 3


def test_execution_trace_length(dfa):
    for word in ["", "a", "abb", "ba"]:
        assert len(dfa.execution_trace(word)) == len(word)


# Tests des DFA partiels.


def test_execution_trace_partial_accepted(partial_dfa):
    assert partial_dfa.execution_trace("abb") == [
        ("q0", "a", "q1"),
        ("q1", "b", "q1"),
        ("q1", "b", "q1"),
    ]


def test_execution_trace_partial_blocked(partial_dfa):
    assert partial_dfa.execution_trace("abab") == [
        ("q0", "a", "q1"),
        ("q1", "b", "q1"),
    ]


def test_execution_trace_initial_block(partial_dfa):
    assert partial_dfa.execution_trace("baa") == []


# Tests des cas particuliers.


def test_execution_trace_integer_states():
    dfa = ExtendedDFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 1},
        },
        initial_state=0,
        final_states={1},
    )

    assert dfa.execution_trace("aa") == [
        (0, "a", 1),
        (1, "a", 1),
    ]


def test_execution_trace_frozenset_states():
    q0 = frozenset({0, 1})
    q1 = frozenset({2})

    dfa = ExtendedDFA(
        states={q0, q1},
        input_symbols={"a"},
        transitions={
            q0: {"a": q1},
            q1: {"a": q1},
        },
        initial_state=q0,
        final_states={q1},
    )

    assert dfa.execution_trace("a") == [
        (q0, "a", q1),
    ]


# Tests d'intégration.


def test_execution_trace_configuration_consistency(dfa):
    word = "abb"

    configurations = dfa.configuration_trace(word)
    transitions = dfa.execution_trace(word)

    for i, (source, symbol, target) in enumerate(transitions):
        assert configurations[i] == frozenset({source})
        assert configurations[i + 1] == frozenset({target})
        assert symbol == word[i]


def test_execution_trace_immutability(dfa):
    dfa.execution_trace("abb")
    dfa.execution_trace("aba")

    assert dfa.states == {"q0", "q1", "trap"}
    assert dfa.initial_state == "q0"
    assert dfa.final_states == {"q1"}

    assert dfa.transitions == {
        "q0": {"a": "q1", "b": "trap"},
        "q1": {"a": "trap", "b": "q1"},
        "trap": {"a": "trap", "b": "trap"},
    }


def test_execution_trace_independent_results(dfa):
    first = dfa.execution_trace("abb")
    second = dfa.execution_trace("abb")

    first.clear()

    assert len(second) == 3