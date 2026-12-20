import pytest

from itertools import product

from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa import ExtendedNFA
from automata_extensions.fa import ExtendedGNFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b", "c"},
        transitions={
            "q0": {
                "a": "q0",
                "b": "q1",
                "c": "q2",
            },
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
        allow_partial=True,
    )


# Tests de la structure.


def test_reverse_return_type(dfa):
    assert isinstance(
        dfa.reverse(),
        ExtendedNFA,
    )


def test_reverse_states(dfa):
    result = dfa.reverse()

    assert result.states == (
        dfa.states | {result.initial_state}
    )

    assert len(result.states) == len(dfa.states) + 1


def test_reverse_initial_state(dfa):
    result = dfa.reverse()

    assert result.initial_state not in dfa.states


def test_reverse_final_states(dfa):
    result = dfa.reverse()

    assert result.final_states == {"q0"}


def test_reverse_epsilon_transitions(dfa):
    result = dfa.reverse()

    assert result.transitions[
        result.initial_state
    ][""] == {"q1", "q2"}


def test_reverse_inverted_transitions(dfa):
    result = dfa.reverse()

    assert result.transitions["q1"]["b"] == {"q0"}
    assert result.transitions["q2"]["c"] == {"q0"}
    assert result.transitions["q0"]["a"] == {"q0"}


def test_reverse_alphabet(dfa):
    assert (
        dfa.reverse().input_symbols
        == dfa.input_symbols
    )


def test_reverse_transition_count(dfa):
    result = dfa.reverse()

    assert len(list(result.iter_transitions())) == (
        len(list(dfa.iter_transitions()))
        + len(dfa.final_states)
    )


# Tests de conservation du langage miroir.


def test_reverse_accepted_words(dfa):
    result = dfa.reverse()

    for word in ["b", "c", "ba", "ca", "baaa"]:
        assert result.accepts_input(word)


def test_reverse_rejected_words(dfa):
    result = dfa.reverse()

    for word in ["", "a", "ab", "ac", "bc"]:
        assert not result.accepts_input(word)


def test_reverse_language(dfa):
    result = dfa.reverse()

    for length in range(5):
        for letters in product(
            dfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert (
                dfa.accepts_input(word)
                == result.accepts_input(word[::-1])
            )


def test_double_reverse(dfa):
    result = dfa.reverse().reverse()

    assert result.determinize().is_equivalent(dfa)


# Tests des cas particuliers.


def test_reverse_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.reverse().is_empty()


def test_reverse_universal_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": "q0",
                "b": "q0",
            },
        },
        initial_state="q0",
        final_states={"q0"},
    )

    result = dfa.reverse().determinize()

    assert result.is_universal()


def test_reverse_epsilon_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    result = dfa.reverse()

    assert result.accepts_input("")
    assert not result.accepts_input("a")


def test_reverse_nfa():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {"b": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    result = nfa.reverse()

    assert result.accepts_input("ba")
    assert not result.accepts_input("ab")


def test_reverse_existing_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    result = nfa.reverse()

    assert result.transitions["q1"][""] == {"q0"}
    assert result.accepts_input("a")
    assert not result.accepts_input("")


def test_reverse_multiple_predecessors():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q2"},
            "q1": {"a": "q2"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    result = dfa.reverse()

    assert result.transitions["q2"]["a"] == {
        "q0", "q1", "q2"
    }


def test_reverse_initial_name_collision():
    dfa = ExtendedDFA(
        states={
            "reverse_initial",
            "reverse_initial_1",
        },
        input_symbols={"a"},
        transitions={
            "reverse_initial": {
                "a": "reverse_initial_1",
            },
            "reverse_initial_1": {
                "a": "reverse_initial_1",
            },
        },
        initial_state="reverse_initial",
        final_states={"reverse_initial_1"},
    )

    result = dfa.reverse()

    assert result.initial_state == "reverse_initial_2"


def test_reverse_unsupported_gnfa(dfa):
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(NotImplementedError):
        gnfa.reverse()


# Tests du wrapper natif.


def test_reverse_native_return_type(dfa):
    assert isinstance(
        dfa.reverse_native(),
        ExtendedNFA,
    )


def test_reverse_native_equivalence(dfa):
    first = dfa.reverse().determinize()
    second = dfa.reverse_native().determinize()

    assert first.is_equivalent(second)


def test_reverse_native_nfa(dfa):
    nfa = dfa.reverse()

    first = nfa.reverse().determinize()
    second = nfa.reverse_native().determinize()

    assert first.is_equivalent(second)


# Tests d'intégration et d'immuabilité.


def test_reverse_and_determinize(dfa):
    result = dfa.reverse().determinize()

    assert result.is_deterministic()
    assert result.is_complete()
    assert result.is_accessible()


def test_reverse_and_minimize(dfa):
    result = dfa.reverse().determinize().minimize()

    assert result.is_minimal()
    assert result.accepts_input("baaa")
    assert not result.accepts_input("aaab")


def test_reverse_immutability(dfa):
    dfa.reverse()
    dfa.reverse_native()

    assert dfa.states == {"q0", "q1", "q2"}
    assert dfa.initial_state == "q0"
    assert dfa.final_states == {"q1", "q2"}

    assert dfa.transitions["q0"]["b"] == "q1"
    assert dfa.transitions["q0"]["c"] == "q2"