import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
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


def test_complement_final_states(dfa):
    result = dfa.complement()

    assert result.final_states == {"q1"}


def test_complement_language(dfa):
    result = dfa.complement()

    for word in ["", "a", "aa", "aaa", "aaaa"]:
        assert result.accepts_input(word) == (
            not dfa.accepts_input(word)
        )


def test_double_complement(dfa):
    assert dfa.complement().complement() == dfa


def test_complement_immutability(dfa):
    result = dfa.complement()

    assert result is not dfa
    assert dfa.final_states == {"q0"}


def test_complement_return_type(dfa):
    assert isinstance(dfa.complement(), ExtendedDFA)


def test_complement_incomplete():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    result = dfa.complement()

    assert result.is_complete()
    assert result.accepts_input("")
    assert result.accepts_input("b")
    assert result.accepts_input("aa")
    assert not result.accepts_input("a")


def test_universal_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q0", "b": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.is_universal()
    assert dfa.complement().is_empty()


def test_not_universal(dfa):
    assert not dfa.is_universal()


def test_complement_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.complement().is_universal()


def test_universal_incomplete():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    assert not dfa.is_universal()


def test_complement_minify(dfa):
    result = dfa.complement(minify=True)

    assert result.is_minimal()
    assert result.is_complete()
    assert isinstance(result, ExtendedDFA)


def test_complement_retain_names(dfa):
    result = dfa.complement(
        minify=True,
        retain_names=True,
    )

    assert result.states == {"q0", "q1"}
    assert result.initial_state == "q0"
    assert result.final_states == {"q1"}


def test_complement_without_retain_names(dfa):
    result = dfa.complement(
        minify=True,
        retain_names=False,
    )

    assert result.states == {
        frozenset({"q0"}),
        frozenset({"q1"}),
    }

    assert result.final_states == {
        frozenset({"q1"}),
    }


def test_complement_minify_language(dfa):
    first = dfa.complement()
    second = dfa.complement(minify=True)

    assert first.is_equivalent(second)


def test_complement_minify_reduces_states():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    result = dfa.complement(minify=True)

    assert len(result.states) == 2
    assert result.is_minimal()
    assert result.is_equivalent(dfa.complement())

