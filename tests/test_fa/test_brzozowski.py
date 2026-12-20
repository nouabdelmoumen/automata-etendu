import pytest

from itertools import product

from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa import ExtendedNFA
from automata_extensions.fa import ExtendedGNFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": "q1",
                "b": "q2",
            },
            "q1": {
                "a": "q3",
                "b": "q1",
            },
            "q2": {
                "a": "q3",
                "b": "q2",
            },
            "q3": {
                "a": "q3",
                "b": "q3",
            },
        },
        initial_state="q0",
        final_states={"q3"},
    )


@pytest.fixture
def nfa():
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q1", "q2"}},
            "q2": {"b": {"q2"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )


# Tests des propriétés du résultat.


def test_brzozowski_return_type(dfa):
    assert isinstance(
        dfa.brzozowski_minimize(),
        ExtendedDFA,
    )


def test_brzozowski_number_of_states(dfa):
    result = dfa.brzozowski_minimize()

    assert len(result.states) == 3


def test_brzozowski_deterministic(dfa):
    assert (
        dfa.brzozowski_minimize()
        .is_deterministic()
    )


def test_brzozowski_complete(dfa):
    assert (
        dfa.brzozowski_minimize()
        .is_complete()
    )


def test_brzozowski_accessible(dfa):
    assert (
        dfa.brzozowski_minimize()
        .is_accessible()
    )


def test_brzozowski_minimal(dfa):
    assert (
        dfa.brzozowski_minimize()
        .is_minimal()
    )


def test_brzozowski_alphabet(dfa):
    result = dfa.brzozowski_minimize()

    assert result.input_symbols == dfa.input_symbols


# Tests de conservation du langage.


def test_brzozowski_equivalence(dfa):
    result = dfa.brzozowski_minimize()

    assert result.is_equivalent(dfa)


def test_brzozowski_language(dfa):
    result = dfa.brzozowski_minimize()

    for length in range(6):
        for letters in product(
            dfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert (
                result.accepts_input(word)
                == dfa.accepts_input(word)
            )


# Comparaison des algorithmes de minimisation.


def test_compare_with_minimize(dfa):
    first = dfa.minimize()
    second = dfa.brzozowski_minimize()

    assert first.is_isomorphic_to(second)


def test_compare_with_native_minify(dfa):
    first = dfa.minify().to_complete()
    second = dfa.brzozowski_minimize()

    assert first == second
    assert len(first.states) == len(second.states)


def test_brzozowski_idempotence(dfa):
    first = dfa.brzozowski_minimize()
    second = first.brzozowski_minimize()

    assert first.is_isomorphic_to(second)


# Tests sur les NFA.


def test_brzozowski_nfa_return_type(nfa):
    assert isinstance(
        nfa.brzozowski_minimize(),
        ExtendedDFA,
    )


def test_brzozowski_nfa_minimal(nfa):
    assert (
        nfa.brzozowski_minimize()
        .is_minimal()
    )


def test_brzozowski_nfa_equivalence(nfa):
    first = nfa.determinize()
    second = nfa.brzozowski_minimize()

    assert first.is_equivalent(second)


def test_brzozowski_nfa_comparison(nfa):
    first = nfa.determinize().minimize()
    second = nfa.brzozowski_minimize()

    assert first.is_isomorphic_to(second)


def test_brzozowski_nfa_language(nfa):
    result = nfa.brzozowski_minimize()

    for length in range(6):
        for letters in product(
            nfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert (
                nfa.accepts_input(word)
                == result.accepts_input(word)
            )


# Tests des cas particuliers.


def test_brzozowski_empty_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    result = dfa.brzozowski_minimize()

    assert result.is_empty()
    assert result.is_minimal()
    assert len(result.states) == 1


def test_brzozowski_universal_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
    )

    result = dfa.brzozowski_minimize()

    assert result.is_universal()
    assert result.is_minimal()
    assert len(result.states) == 1


def test_brzozowski_single_state():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    result = dfa.brzozowski_minimize()

    assert len(result.states) == 1
    assert result.is_minimal()
    assert result.is_universal()


def test_brzozowski_incomplete():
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

    result = dfa.brzozowski_minimize()

    assert result.is_complete()
    assert result.is_minimal()
    assert result.is_equivalent(dfa)
    assert len(result.states) == 3


def test_brzozowski_unreachable_states():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q0", "q2"},
    )

    result = dfa.brzozowski_minimize()

    assert len(result.states) == 2
    assert result.is_minimal()
    assert result.is_equivalent(dfa)


def test_brzozowski_epsilon_language():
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

    result = nfa.brzozowski_minimize()

    assert result.accepts_input("")
    assert not result.accepts_input("a")
    assert result.is_minimal()
    assert len(result.states) == 2


def test_brzozowski_epsilon_cycle():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {
                "": {"q0"},
                "a": {"q1"},
            },
        },
        initial_state="q0",
        final_states={"q1"},
    )

    result = nfa.brzozowski_minimize()

    assert result.is_universal()
    assert result.is_minimal()
    assert len(result.states) == 1


def test_brzozowski_empty_alphabet():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    result = dfa.brzozowski_minimize()

    assert result.accepts_input("")
    assert result.is_minimal()
    assert len(result.states) == 1


def test_brzozowski_unsupported_gnfa(dfa):
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(NotImplementedError):
        gnfa.brzozowski_minimize()


# Tests d'immuabilité.


def test_brzozowski_dfa_immutability(dfa):
    dfa.brzozowski_minimize()

    assert dfa.states == {
        "q0", "q1", "q2", "q3"
    }

    assert dfa.initial_state == "q0"
    assert dfa.final_states == {"q3"}
    assert dfa.transitions["q0"]["a"] == "q1"
    assert dfa.transitions["q0"]["b"] == "q2"


def test_brzozowski_nfa_immutability(nfa):
    nfa.brzozowski_minimize()

    assert nfa.states == {"q0", "q1", "q2"}
    assert nfa.initial_state == "q0"
    assert nfa.final_states == {"q2"}
    assert nfa.transitions["q0"][""] == {"q1"}
    assert nfa.transitions["q1"]["a"] == {
        "q1", "q2"
    }