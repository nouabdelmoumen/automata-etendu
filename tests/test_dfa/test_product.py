import pytest

from automata.fa.dfa import DFA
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


def test_product_initial_state(first, second):
    result = first.intersection(second)

    assert result.initial_state == ("p0", "q0")


def test_product_states(first, second):
    result = first.intersection(second)

    assert len(result.states) == 6


def test_product_transitions(first, second):
    result = first.intersection(second)

    assert result.transitions[("p0", "q0")]["a"] == (
        "p1", "q1"
    )


def test_product_final_states(first, second):
    result = first.intersection(second)

    assert result.final_states == {("p0", "q0")}


def test_intersection_language(first, second):
    result = first.intersection(second)

    for n in range(25):
        word = "a" * n

        assert result.accepts_input(word) == (
            n % 6 == 0
        )


def test_product_accessible(first):
    result = first.intersection(first)

    assert len(result.states) == 2
    assert result.is_accessible()


def test_product_complete(first, second):
    result = first.intersection(second)

    assert result.is_complete()


def test_product_return_type(first, second):
    result = first.intersection(second)

    assert isinstance(result, ExtendedDFA)


def test_product_immutability(first, second):
    result = first.intersection(second)

    assert result is not first
    assert result is not second
    assert first.states == {"p0", "p1"}
    assert second.states == {"q0", "q1", "q2"}


def test_product_union_condition(first, second):
    result = first.product(
        second,
        lambda p, q:(
            p in first.final_states
            or q in second.final_states
        ),
    )

    for n in range(25):
        assert result.accepts_input("a" * n) == (
            n % 2 == 0 or n % 3 == 0
        )


def test_different_alphabets(first):
    other = ExtendedDFA(
        states={"q0"},
        input_symbols={"b"},
        transitions={"q0": {"b": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    with pytest.raises(ValueError):
        first.intersection(other)


def test_incomplete_automaton(first):
    other = ExtendedDFA(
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

    result = first.intersection(other)

    assert result.is_complete()
    assert result.is_empty()


def test_native_dfa(first):
    other = DFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    result = first.intersection(other)

    assert result == first


def test_product_custom_condition(first, second):
    result = first.product(
        second,
        lambda p, q: p == "p1" and q == "q2",
    )

    assert result.final_states == {("p1", "q2")}

    for n in range(25):
        assert result.accepts_input("a" * n) == (
            n % 6 == 5
        )


    def test_product_equal_states(first):
        result = first.product(
            first,
            is_final=lambda p, q: p == q,
        )

        assert result.states == {
            ("p0", "p0"),
            ("p1", "p1"),
        }

        assert result.final_states == result.states


def test_product_all_final(first, second):
    result = first.product(
        second,
        lambda p, q: True,
    )

    assert result.final_states == result.states
    assert result.is_universal()


def test_product_no_final(first, second):
    result = first.product(
        second,
        lambda p, q: False,
    )

    assert result.final_states == frozenset()
    assert result.is_empty()