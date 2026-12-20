import pytest

from itertools import product

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)


@pytest.fixture
def dfa():
    # Langage : ab*
    return ExtendedDFA(
        states={"q0", "q1", "trap"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "trap"},
            "q1": {"a": "trap", "b": "q1"},
            "trap": {"a": "trap", "b": "trap"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


@pytest.fixture
def nfa():
    # Langage : ab*
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {"b": {"q2"}},
        },
        initial_state="q0",
        final_states={"q2"},
    )


# Tests des DFA.


def test_accepts_dfa_accepted_words(dfa):
    for word in ["a", "ab", "abb", "abbb"]:
        assert dfa.accepts(word)


def test_accepts_dfa_rejected_words(dfa):
    for word in ["", "b", "aa", "ba", "aba"]:
        assert not dfa.accepts(word)


def test_accepts_dfa_unknown_symbol(dfa):
    assert not dfa.accepts("ac")


def test_accepts_dfa_return_type(dfa):
    assert isinstance(dfa.accepts("a"), bool)


def test_accepts_dfa_empty_word():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.accepts("")


def test_accepts_partial_dfa():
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

    assert dfa.accepts("a")
    assert not dfa.accepts("ab")
    assert not dfa.accepts("b")


# Tests des NFA.


def test_accepts_nfa_accepted_words(nfa):
    for word in ["a", "ab", "abb", "abbb"]:
        assert nfa.accepts(word)


def test_accepts_nfa_rejected_words(nfa):
    for word in ["", "b", "aa", "ba", "aba"]:
        assert not nfa.accepts(word)


def test_accepts_nfa_unknown_symbol(nfa):
    assert not nfa.accepts("ac")


def test_accepts_nfa_return_type(nfa):
    assert isinstance(nfa.accepts("a"), bool)


def test_accepts_nfa_multiple_paths():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.accepts("a")
    assert not nfa.accepts("aa")


def test_accepts_nfa_empty_word():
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

    assert nfa.accepts("")
    assert not nfa.accepts("a")


def test_accepts_nfa_epsilon_cycle():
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

    assert nfa.accepts("")
    assert nfa.accepts("a")
    assert nfa.accepts("aaaa")


# Tests des cas particuliers.


def test_accepts_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert not dfa.accepts("")
    assert not dfa.accepts("a")
    assert not dfa.accepts("aaa")


def test_accepts_empty_alphabet():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.accepts("")
    assert not dfa.accepts("a")


def test_accepts_gnfa_unsupported(dfa):
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(NotImplementedError):
        gnfa.accepts("a")


# Tests d'intégration.


def test_accepts_native_dfa(dfa):
    for word in ["", "a", "ab", "abb", "ba", "c"]:
        assert dfa.accepts(word) == dfa.accepts_input(word)


def test_accepts_native_nfa(nfa):
    for word in ["", "a", "ab", "abb", "ba", "c"]:
        assert nfa.accepts(word) == nfa.accepts_input(word)


def test_accepts_determinization(nfa):
    dfa = nfa.determinize()

    for length in range(6):
        for letters in product(
            nfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert nfa.accepts(word) == dfa.accepts(word)


def test_accepts_elimination(nfa):
    result = nfa.remove_epsilon_transitions()

    for length in range(6):
        for letters in product(
            nfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert nfa.accepts(word) == result.accepts(word)


def test_accepts_minimization(dfa):
    result = dfa.minimize()

    for length in range(6):
        for letters in product(
            dfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert dfa.accepts(word) == result.accepts(word)


def test_accepts_immutability(nfa):
    nfa.accepts("abb")
    nfa.accepts("ba")

    assert nfa.states == {"q0", "q1", "q2"}
    assert nfa.initial_state == "q0"
    assert nfa.final_states == {"q2"}

    assert nfa.transitions == {
        "q0": {"": {"q1"}},
        "q1": {"a": {"q2"}},
        "q2": {"b": {"q2"}},
    }