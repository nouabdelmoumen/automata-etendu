import pytest

from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa import ExtendedNFA
from automata_extensions.fa import ExtendedGNFA


def test_dfa_deterministic():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.is_deterministic()


def test_incomplete_dfa_deterministic():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    assert dfa.is_deterministic()


def test_deterministic_nfa():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {"a": {"q1"}},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.is_deterministic()


def test_nondeterministic_nfa():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0", "q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert not nfa.is_deterministic()


def test_epsilon_transition():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert not nfa.is_deterministic()


def test_epsilon_loop():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q0"}},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert not nfa.is_deterministic()


def test_different_symbols():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": {"q1"},
                "b": {"q2"},
            },
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    assert nfa.is_deterministic()


def test_no_transitions():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert nfa.is_deterministic()


def test_empty_targets():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {
                "a": set(),
                "": set(),
            },
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert nfa.is_deterministic()


def test_unreachable_nondeterministic_state():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0"}},
            "q1": {"a": {"q1", "q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert not nfa.is_deterministic()


def test_unsupported_gnfa():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(NotImplementedError):
        gnfa.is_deterministic()


def test_immutability():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0", "q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    nfa.is_deterministic()

    assert nfa.states == {"q0", "q1"}
    assert nfa.final_states == {"q1"}
    assert nfa.transitions["q0"]["a"] == {
        "q0", "q1"
    }