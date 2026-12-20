import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4", "q5"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2", "b": "q3"},
            "q2": {"a": "q0"},
            "q3": {"a": "q4"},
            "q4": {"a": "q3", "b": "q5"},
            "q5": {},
        },
        initial_state="q0",
        final_states={"q5"},
        allow_partial=True,
    )


def test_strongly_connected_components(dfa):
    expected = frozenset({
        frozenset({"q0", "q1", "q2"}),
        frozenset({"q3", "q4"}),
        frozenset({"q5"}),
    })

    assert dfa.strongly_connected_components() == expected


def test_not_strongly_connected(dfa):
    assert not dfa.is_strongly_connected()


def test_strongly_connected():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert dfa.is_strongly_connected()


def test_single_state():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    assert dfa.is_strongly_connected()

    assert dfa.strongly_connected_components() == {
        frozenset({"q0"})
    }


def test_acyclic_automaton():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )

    assert len(dfa.strongly_connected_components()) == 3


def test_unreachable_component():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
            "q1": {"a": "q2"},
            "q2": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.strongly_connected_components() == {
        frozenset({"q0"}),
        frozenset({"q1", "q2"}),
    }


def test_immutable_result(dfa):
    components = dfa.strongly_connected_components()

    assert isinstance(components, frozenset)

    for component in components:
        assert isinstance(component, frozenset)


def test_partition(dfa):
    components = dfa.strongly_connected_components()

    assert frozenset().union(*components) == dfa.states

    assert sum(
        len(component) for component in components
    ) == len(dfa.states)


def test_nfa_epsilon_component():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q0"}, "a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.strongly_connected_components() == {
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
    }