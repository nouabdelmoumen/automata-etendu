import pytest

from itertools import product

from automata_extensions.fa import ExtendedDFA
from automata_extensions.fa import ExtendedNFA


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


# Tests de la structure du DFA.


def test_determinize_return_type(nfa):
    assert isinstance(
        nfa.determinize(),
        ExtendedDFA,
    )


def test_determinize_initial_state(nfa):
    dfa = nfa.determinize()

    assert dfa.initial_state == frozenset({
        "q0", "q1"
    })


def test_determinize_exact_states(nfa):
    dfa = nfa.determinize()

    assert dfa.states == {
        frozenset({"q0", "q1"}),
        frozenset({"q1", "q2"}),
        frozenset({"q2"}),
        frozenset(),
    }


def test_determinize_final_states(nfa):
    dfa = nfa.determinize()

    assert dfa.final_states == {
        frozenset({"q1", "q2"}),
        frozenset({"q2"}),
    }


def test_determinize_transitions(nfa):
    dfa = nfa.determinize()

    s0 = frozenset({"q0", "q1"})
    s1 = frozenset({"q1", "q2"})
    s2 = frozenset({"q2"})
    trap = frozenset()

    assert dfa.transitions[s0]["a"] == s1
    assert dfa.transitions[s0]["b"] == trap

    assert dfa.transitions[s1]["a"] == s1
    assert dfa.transitions[s1]["b"] == s2

    assert dfa.transitions[s2]["a"] == trap
    assert dfa.transitions[s2]["b"] == s2


def test_determinize_trap_state(nfa):
    dfa = nfa.determinize()

    trap = frozenset()

    assert trap in dfa.states
    assert trap not in dfa.final_states

    for symbol in dfa.input_symbols:
        assert dfa.transitions[trap][symbol] == trap


def test_determinize_is_deterministic(nfa):
    assert nfa.determinize().is_deterministic()


def test_determinize_is_complete(nfa):
    assert nfa.determinize().is_complete()


def test_determinize_is_accessible(nfa):
    assert nfa.determinize().is_accessible()


def test_determinize_alphabet(nfa):
    assert (
        nfa.determinize().input_symbols
        == nfa.input_symbols
    )


# Tests de conservation du langage.


def test_accepted_words(nfa):
    dfa = nfa.determinize()

    for word in ["a", "aa", "ab", "aabb", "aaabbb"]:
        assert dfa.accepts_input(word)


def test_rejected_words(nfa):
    dfa = nfa.determinize()

    for word in ["", "b", "ba", "aba", "abba"]:
        assert not dfa.accepts_input(word)


def test_language_preservation(nfa):
    dfa = nfa.determinize()

    for length in range(6):
        for letters in product(
            nfa.input_symbols,
            repeat=length,
        ):
            word = "".join(letters)

            assert (
                nfa.accepts_input(word)
                == dfa.accepts_input(word)
            )


# Tests des cas particuliers.


def test_determinize_accepts_epsilon():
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

    dfa = nfa.determinize()

    assert dfa.initial_state in dfa.final_states
    assert dfa.accepts_input("")
    assert not dfa.accepts_input("a")


def test_determinize_epsilon_cycle():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {
                "": {"q0"},
                "a": {"q2"},
            },
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    dfa = nfa.determinize()

    assert dfa.initial_state == {"q0", "q1"}
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("")


def test_epsilon_after_symbol():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {"": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    dfa = nfa.determinize()

    assert dfa.transitions[
        dfa.initial_state
    ]["a"] == {"q1", "q2"}

    assert dfa.accepts_input("a")


def test_determinize_without_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0", "q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    dfa = nfa.determinize()

    assert dfa.accepts_input("a")
    assert dfa.accepts_input("aaaa")
    assert not dfa.accepts_input("")


def test_determinize_empty_language():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states=set(),
    )

    dfa = nfa.determinize()

    assert dfa.is_empty()
    assert dfa.is_complete()


def test_determinize_universal_language():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": {"q0"},
                "b": {"q0"},
            },
        },
        initial_state="q0",
        final_states={"q0"},
    )

    dfa = nfa.determinize()

    assert dfa.is_universal()
    assert len(dfa.states) == 1


def test_determinize_unreachable_states():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0"}},
            "q1": {"a": {"q1"}},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    dfa = nfa.determinize()

    assert dfa.states == {
        frozenset({"q0"})
    }


# Tests du wrapper natif.


def test_determinize_native_return_type(nfa):
    assert isinstance(
        nfa.determinize_native(),
        ExtendedDFA,
    )


def test_determinize_native_equivalence(nfa):
    first = nfa.determinize()
    second = nfa.determinize_native()

    assert first.is_equivalent(second)


def test_determinize_native_complete(nfa):
    assert nfa.determinize_native().is_complete()


def test_determinize_native_minify(nfa):
    result = nfa.determinize_native(minify=True)

    assert result.is_minimal()
    assert result.is_equivalent(
        nfa.determinize()
    )


# Tests d'intégration.


def test_determinize_and_minimize(nfa):
    dfa = nfa.determinize()
    minimal = dfa.minimize()

    assert minimal.is_minimal()
    assert minimal.is_equivalent(dfa)


def test_determinize_and_complement(nfa):
    dfa = nfa.determinize()
    complement = dfa.complement()

    for word in ["", "a", "ab", "ba", "aabb"]:
        assert (
            complement.accepts_input(word)
            != nfa.accepts_input(word)
        )


def test_determinize_immutability(nfa):
    nfa.determinize()
    nfa.to_dfa()
    nfa.determinize_native()


    assert nfa.states == {"q0", "q1", "q2"}
    assert nfa.initial_state == "q0"
    assert nfa.final_states == {"q2"}

    assert nfa.transitions["q0"][""] == {"q1"}
    assert nfa.transitions["q1"]["a"] == {
        "q1", "q2"
    }


# Tests de l'alias to_dfa.


def test_to_dfa_alias(nfa):
    assert type(nfa).to_dfa is type(nfa).determinize


def test_to_dfa_return_type(nfa):
    assert isinstance(
        nfa.to_dfa(),
        ExtendedDFA,
    )


def test_to_dfa_exact_structure(nfa):
    first = nfa.determinize()
    second = nfa.to_dfa()

    assert first.states == second.states
    assert first.initial_state == second.initial_state
    assert first.final_states == second.final_states
    assert first.transitions == second.transitions


def test_to_dfa_complete(nfa):
    assert nfa.to_dfa().is_complete()


