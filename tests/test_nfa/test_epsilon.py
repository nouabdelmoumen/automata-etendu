import pytest

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def nfa():
    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q2"}},
            "q2": {
                "": {"q1"},
                "a": {"q3"},
            },
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )


# Tests de l'epsilon-fermeture d'un état.

def test_epsilon_closure_initial(nfa):
    assert nfa.epsilon_closure("q0") == {
        "q0", "q1", "q2"
    }


def test_epsilon_closure_intermediate(nfa):
    assert nfa.epsilon_closure("q1") == {
        "q1", "q2"
    }


def test_epsilon_cycle(nfa):
    assert nfa.epsilon_closure("q2") == {
        "q1", "q2"
    }


def test_epsilon_closure_isolated(nfa):
    assert nfa.epsilon_closure("q3") == {"q3"}


def test_ignore_non_epsilon_transitions(nfa):
    assert "q3" not in nfa.epsilon_closure("q0")


def test_state_belongs_to_own_closure(nfa):
    for state in nfa.states:
        assert state in nfa.epsilon_closure(state)


def test_invalid_state(nfa):
    with pytest.raises(ValueError):
        nfa.epsilon_closure("q9")


# Tests de l'epsilon-fermeture d'un ensemble.

def test_epsilon_closure_of_set(nfa):
    result = nfa.epsilon_closure_of_set(
        frozenset({"q1", "q3"})
    )

    assert result == {"q1", "q2", "q3"}


def test_empty_set(nfa):
    assert nfa.epsilon_closure_of_set(
        frozenset()
    ) == frozenset()


def test_all_states(nfa):
    assert nfa.epsilon_closure_of_set(
        nfa.states
    ) == nfa.states


def test_invalid_set(nfa):
    with pytest.raises(ValueError):
        nfa.epsilon_closure_of_set(
            frozenset({"q0", "q9"})
        )


# Tests des propriétés mathématiques.

def test_extensivity(nfa):
    states = frozenset({"q0", "q3"})

    result = nfa.epsilon_closure_of_set(states)

    assert states.issubset(result)


def test_monotonicity(nfa):
    first = frozenset({"q1"})
    second = frozenset({"q0", "q1"})

    assert first.issubset(second)

    assert nfa.epsilon_closure_of_set(
        first
    ).issubset(
        nfa.epsilon_closure_of_set(second)
    )


def test_idempotence(nfa):
    first = nfa.epsilon_closure("q0")
    second = nfa.epsilon_closure_of_set(first)

    assert first == second


def test_union_property(nfa):
    first = frozenset({"q0"})
    second = frozenset({"q3"})

    assert nfa.epsilon_closure_of_set(
        first | second
    ) == (
        nfa.epsilon_closure_of_set(first)
        | nfa.epsilon_closure_of_set(second)
    )


# Tests des cas particuliers.

def test_without_epsilon_transitions():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert nfa.epsilon_closure("q0") == {"q0"}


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

    assert nfa.epsilon_closure("q0") == {"q0"}


def test_multiple_epsilon_targets():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1", "q2"}},
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.epsilon_closure("q0") == {
        "q0", "q1", "q2"
    }


def test_immutable_result(nfa):
    assert isinstance(
        nfa.epsilon_closure("q0"),
        frozenset,
    )

    assert isinstance(
        nfa.epsilon_closure_of_set(nfa.states),
        frozenset,
    )


def test_immutability(nfa):
    nfa.epsilon_closure("q0")
    nfa.epsilon_closure_of_set(nfa.states)

    assert nfa.states == {
        "q0", "q1", "q2", "q3"
    }

    assert nfa.transitions["q0"][""] == {"q1"}
    assert nfa.transitions["q2"]["a"] == {"q3"}
    assert nfa.final_states == {"q3"}