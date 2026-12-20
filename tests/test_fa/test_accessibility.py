import pytest

from automata_extensions.fa import ExtendedDFA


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


def test_reachable_states(dfa):
    assert dfa.reachable_states("q1") == {"q1", "q2"}


def test_accessible_states(dfa):
    assert dfa.accessible_states() == {
        "q0", "q1", "q2", "q3"
    }


def test_is_accessible(dfa):
    assert not dfa.is_accessible()


def test_coaccessible_states(dfa):
    assert dfa.coaccessible_states() == {
        "q0", "q1", "q2", "q4"
    }


def test_is_coaccessible(dfa):
    assert not dfa.is_coaccessible()


def test_useful_states(dfa):
    assert dfa.useful_states() == {"q0", "q1", "q2"}


def test_is_trim(dfa):
    assert not dfa.is_trim()


def test_trim_automaton():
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

    assert dfa.is_accessible()
    assert dfa.is_coaccessible()
    assert dfa.is_trim()


def test_no_final_states(dfa):
    automaton = ExtendedDFA(
        states=dfa.states,
        input_symbols=dfa.input_symbols,
        transitions=dfa.transitions,
        initial_state=dfa.initial_state,
        final_states=set(),
        allow_partial=True,
    )

    assert automaton.coaccessible_states() == frozenset()
    assert automaton.useful_states() == frozenset()
    assert not automaton.is_trim()


def test_is_accessible_state(dfa):
    assert dfa.is_accessible("q1")


def test_is_accessible_unreachable_state(dfa):
    assert not dfa.is_accessible("q4")


def test_is_accessible_unknown_state(dfa):
    with pytest.raises(ValueError):
        dfa.is_accessible("q99")


def test_is_coaccessible_state(dfa):
    assert dfa.is_coaccessible("q4")


def test_is_coaccessible_dead_state(dfa):
    assert not dfa.is_coaccessible("q3")


def test_is_coaccessible_unknown_state(dfa):
    with pytest.raises(ValueError):
        dfa.is_coaccessible("q99")