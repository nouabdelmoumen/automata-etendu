import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q3"},
            "q1": {"a": "q2"},
            "q2": {},
            "q3": {},
            "q4": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def test_induced_subautomaton(dfa):
    subautomaton = dfa.induced_subautomaton(
        frozenset({"q0", "q1", "q2"})
    )

    assert subautomaton.states == {"q0", "q1", "q2"}
    assert subautomaton.initial_state == "q0"
    assert subautomaton.final_states == {"q2"}

    assert subautomaton.transitions == {
        "q0": {"a": "q1"},
        "q1": {"a": "q2"},
        "q2": {},
    }


def test_induced_subautomaton_type(dfa):
    subautomaton = dfa.induced_subautomaton(dfa.states)

    assert isinstance(subautomaton, ExtendedDFA)


def test_invalid_states(dfa):
    with pytest.raises(ValueError):
        dfa.induced_subautomaton(
            frozenset({"q0", "q9"})
        )


def test_missing_initial_state(dfa):
    with pytest.raises(ValueError):
        dfa.induced_subautomaton(
            frozenset({"q1", "q2"})
        )


def test_trim(dfa):
    trimmed = dfa.trim()

    assert trimmed.states == {"q0", "q1", "q2"}
    assert trimmed.is_trim()


def test_trim_language(dfa):
    trimmed = dfa.trim()

    assert trimmed == dfa


def test_immutability(dfa):
    trimmed = dfa.trim()

    assert trimmed is not dfa
    assert dfa.states == {"q0", "q1", "q2", "q3", "q4"}
    assert dfa.transitions["q0"]["b"] == "q3"


def test_trim_empty_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states=set(),
    )

    trimmed = dfa.trim()

    assert trimmed.states == {"q0"}
    assert trimmed.final_states == frozenset()
    assert trimmed.isempty()


def test_trim_nfa():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    trimmed = nfa.trim()

    assert isinstance(trimmed, ExtendedNFA)
    assert trimmed.states == {"q0", "q1"}
    assert trimmed.is_trim()
    assert trimmed.accepts_input("a")
    assert not trimmed.accepts_input("")