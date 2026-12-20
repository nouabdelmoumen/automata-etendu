import pytest

from automata.fa.dfa import DFA
from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def even():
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
def multiple_four():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q3"},
            "q3": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


@pytest.fixture
def universal():
    return ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


# Tests de l'inclusion.

def test_inclusion(multiple_four, even):
    assert multiple_four.is_included_in(even)


def test_false_inclusion(even, multiple_four):
    assert not even.is_included_in(multiple_four)


def test_inclusion_reflexivity(even):
    assert even.is_included_in(even)


def test_inclusion_transitivity(
    multiple_four, even, universal
):
    assert multiple_four.is_included_in(even)
    assert even.is_included_in(universal)
    assert multiple_four.is_included_in(universal)


def test_inclusion_empty_language(even):
    empty = even.difference(even)

    assert empty.is_included_in(even)


def test_inclusion_universal_language(even, universal):
    assert even.is_included_in(universal)
    assert not universal.is_included_in(even)


# Tests de l'équivalence.

def test_equivalence_reflexivity(even):
    assert even.is_equivalent(even)


def test_not_equivalent(even, multiple_four):
    assert not even.is_equivalent(multiple_four)
    assert not multiple_four.is_equivalent(even)


def test_equivalence_different_structures(universal):
    other = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p0"},
        },
        initial_state="p0",
        final_states={"p0", "p1"},
    )

    assert universal.is_equivalent(other)
    assert other.is_equivalent(universal)
    assert len(universal.states) != len(other.states)


def test_equivalence_double_complement(even):
    assert even.is_equivalent(
        even.complement().complement()
    )


def test_equivalence_native_dfa(universal):
    other = DFA(
        states={"p0"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p0"},
        },
        initial_state="p0",
        final_states={"p0"},
    )

    assert universal.is_equivalent(other)


def test_equivalence_incomplete():
    dfa = ExtendedDFA(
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

    assert dfa.is_equivalent(dfa.complete())


def test_different_alphabets(even):
    other = ExtendedDFA(
        states={"q0"},
        input_symbols={"b"},
        transitions={
            "q0": {"b": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    with pytest.raises(ValueError):
        even.is_included_in(other)

    with pytest.raises(ValueError):
        even.is_equivalent(other)


def test_immutability(even, multiple_four):
    even.is_included_in(multiple_four)
    even.is_equivalent(multiple_four)

    assert even.states == {"q0", "q1"}
    assert multiple_four.states == {
        "q0", "q1", "q2", "q3"
    }

    assert even.final_states == {"q0"}
    assert multiple_four.final_states == {"q0"}