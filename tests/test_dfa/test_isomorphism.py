import pytest

from automata.fa.dfa import DFA
from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def first():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


@pytest.fixture
def second():
    return ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {"a": "x"},
        },
        initial_state="x",
        final_states={"x"},
    )


def test_isomorphic(first, second):
    assert first.is_isomorphic_to(second)


def test_reflexivity(first):
    assert first.is_isomorphic_to(first)


def test_symmetry(first, second):
    assert first.is_isomorphic_to(second)
    assert second.is_isomorphic_to(first)


def test_different_number_of_states(first):
    other = ExtendedDFA(
        states={"x"},
        input_symbols={"a"},
        transitions={"x": {"a": "x"}},
        initial_state="x",
        final_states={"x"},
    )

    assert not first.is_isomorphic_to(other)


def test_different_alphabets(first):
    other = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"b"},
        transitions={
            "x": {"b": "y"},
            "y": {"b": "x"},
        },
        initial_state="x",
        final_states={"x"},
    )

    assert not first.is_isomorphic_to(other)


def test_different_final_states(first):
    other = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {"a": "x"},
        },
        initial_state="x",
        final_states={"y"},
    )

    assert not first.is_isomorphic_to(other)


def test_different_transitions(first):
    other = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {"a": "y"},
        },
        initial_state="x",
        final_states={"x"},
    )

    assert not first.is_isomorphic_to(other)


def test_isomorphism_implies_equivalence(first, second):
    assert first.is_isomorphic_to(second)
    assert first.is_equivalent(second)


def test_equivalent_not_isomorphic():
    first = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    second = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {"a": "x"},
        },
        initial_state="x",
        final_states={"x", "y"},
    )

    assert first.is_equivalent(second)
    assert not first.is_isomorphic_to(second)


def test_incomplete_automata():
    first = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    second = ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {},
        },
        initial_state="x",
        final_states={"y"},
        allow_partial=True,
    )

    assert first.is_isomorphic_to(second)


def test_native_dfa(first):
    other = DFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "y"},
            "y": {"a": "x"},
        },
        initial_state="x",
        final_states={"x"},
    )

    assert first.is_isomorphic_to(other)


def test_unreachable_states():
    first = ExtendedDFA(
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

    second = ExtendedDFA(
        states={"x", "y", "z"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "x"},
            "y": {"a": "z"},
            "z": {"a": "y"},
        },
        initial_state="x",
        final_states={"x"},
    )

    assert first.is_isomorphic_to(second)


def test_different_unreachable_structures():
    first = ExtendedDFA(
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

    second = ExtendedDFA(
        states={"x", "y", "z"},
        input_symbols={"a"},
        transitions={
            "x": {"a": "x"},
            "y": {"a": "y"},
            "z": {"a": "z"},
        },
        initial_state="x",
        final_states={"x"},
    )

    assert first.is_equivalent(second)
    assert not first.is_isomorphic_to(second)


def test_immutability(first, second):
    first.is_isomorphic_to(second)

    assert first.states == {"q0", "q1"}
    assert second.states == {"x", "y"}
    assert first.final_states == {"q0"}
    assert second.final_states == {"x"}