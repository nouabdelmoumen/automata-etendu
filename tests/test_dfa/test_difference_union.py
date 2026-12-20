import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def first():
    return ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p0"},
        },
        initial_state="p0",
        final_states={"p0"},
    )


@pytest.fixture
def second():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


# Tests de l'union.

def test_union_language(first, second):
    result = first.union(second)

    for n in range(25):
        assert result.accepts_input("a" * n) == (
            n % 2 == 0 or n % 3 == 0
        )


def test_union_commutativity(first, second):
    assert first.union(second) == second.union(first)


def test_union_idempotence(first):
    assert first.union(first) == first


def test_union_with_complement(first):
    result = first.union(first.complement())

    assert result.is_universal()


def test_union_return_type(first, second):
    assert isinstance(
        first.union(second), ExtendedDFA
    )


# Tests de la différence.

def test_difference_language(first, second):
    result = first.difference(second)

    for n in range(25):
        assert result.accepts_input("a" * n) == (
            n % 2 == 0 and n % 3 != 0
        )


def test_difference_not_commutative(first, second):
    assert first.difference(second) != (
        second.difference(first)
    )


def test_difference_same_language(first):
    assert first.difference(first).is_empty()


def test_difference_with_complement(first):
    assert first.difference(
        first.complement()
    ) == first


def test_difference_return_type(first, second):
    assert isinstance(
        first.difference(second), ExtendedDFA
    )


# Propriétés communes.

def test_difference_intersection_identity(first, second):
    assert first.difference(second) == (
        first.intersection(second.complement())
    )


def test_immutability(first, second):
    first.union(second)
    first.difference(second)

    assert first.states == {"p0", "p1"}
    assert second.states == {"q0", "q1", "q2"}

    assert first.final_states == {"p0"}
    assert second.final_states == {"q0"}


def test_incomplete_automata():
    first = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a", "b"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {},
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True,
    )

    second = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"b": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    union = first.union(second)
    difference = first.difference(second)

    assert union.is_complete()
    assert difference.is_complete()

    assert union.accepts_input("a")
    assert union.accepts_input("b")
    assert not union.accepts_input("ab")

    assert difference.accepts_input("a")
    assert not difference.accepts_input("b")