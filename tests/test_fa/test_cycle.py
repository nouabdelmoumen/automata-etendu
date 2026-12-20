import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {},
            "q3": {"b": "q3"},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def test_has_cycle(dfa):
    assert dfa.has_cycle()


def test_has_cycle_from(dfa):
    assert dfa.has_cycle_from("q3")
    assert not dfa.has_cycle_from("q0")


def test_no_cycle(dfa):
    automaton = dfa.trim()

    assert not automaton.has_cycle()


def test_non_empty_language(dfa):
    assert not dfa.is_empty()


def test_finite_language(dfa):
    assert dfa.is_finite()


def test_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.is_empty()
    assert dfa.is_finite()
    assert dfa.has_cycle()


def test_infinite_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert not dfa.is_finite()


def test_epsilon_cycle():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q0"}, "a": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.has_cycle()
    assert nfa.is_finite()


def test_productive_epsilon_cycle():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {"": {"q0"}},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.has_cycle()
    assert not nfa.is_finite()


def test_accessible_non_useful_cycle():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {},
            "q2": {"b": "q2"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    assert dfa.has_cycle_from("q0")
    assert dfa.is_finite()