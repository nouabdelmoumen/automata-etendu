import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


def test_is_incomplete(dfa):
    assert not dfa.is_complete()


def test_complete(dfa):
    completed = dfa.complete()

    assert completed.is_complete()
    assert completed.states == {"q0", "q1", "trap"}


def test_trap_transitions(dfa):
    completed = dfa.complete()

    assert completed.transitions["q0"]["b"] == "trap"
    assert completed.transitions["q1"]["b"] == "trap"
    assert completed.transitions["trap"]["a"] == "trap"
    assert completed.transitions["trap"]["b"] == "trap"


def test_language_preservation(dfa):
    completed = dfa.complete()

    assert completed == dfa


def test_immutability(dfa):
    completed = dfa.complete()

    assert completed is not dfa
    assert not dfa.is_complete()
    assert dfa.states == {"q0", "q1"}


def test_custom_trap_state(dfa):
    completed = dfa.complete("sink")

    assert "sink" in completed.states
    assert "sink" not in completed.final_states


def test_invalid_trap_state(dfa):
    with pytest.raises(ValueError):
        dfa.complete("q0")


def test_already_complete(dfa):
    completed = dfa.complete()
    result = completed.complete()

    assert result.is_complete()
    assert result.states == completed.states
    assert result == completed


def test_trap_name_collision():
    dfa = ExtendedDFA(
        states={"trap", "trap_1"},
        input_symbols={"a"},
        transitions={
            "trap": {},
            "trap_1": {},
        },
        initial_state="trap",
        final_states={"trap_1"},
        allow_partial=True,
    )

    completed = dfa.complete()

    assert "trap_2" in completed.states
    assert completed.is_complete()


def test_return_type(dfa):
    completed = dfa.complete()

    assert isinstance(completed, ExtendedDFA)