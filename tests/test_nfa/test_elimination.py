import pytest

from itertools import product

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def nfa():
    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {"": {"q3"}},
            "q3": {"b": {"q3"}},
        },
        initial_state="q0",
        final_states={"q3"},
    )


# Tests des propriétés structurelles.


def test_elimination_return_type(nfa):
    assert isinstance(
        nfa.remove_epsilon_transitions(),
        ExtendedNFA,
    )


def test_elimination_no_epsilon(nfa):
    result = nfa.remove_epsilon_transitions()

    for state in result.states:
        assert "" not in result.transitions[state]


def test_elimination_states(nfa):
    result = nfa.remove_epsilon_transitions()

    assert result.states == nfa.states


def test_elimination_alphabet(nfa):
    result = nfa.remove_epsilon_transitions()

    assert result.input_symbols == nfa.input_symbols


def test_elimination_initial_state(nfa):
    result = nfa.remove_epsilon_transitions()

    assert result.initial_state == nfa.initial_state


def test_elimination_final_states(nfa):
    result = nfa.remove_epsilon_transitions()

    assert result.final_states == {"q2", "q3"}


def test_elimination_final_states_extension(nfa):
    result = nfa.remove_epsilon_transitions()

    assert nfa.final_states.issubset(result.final_states)


def test_elimination_transitions(nfa):
    result = nfa.remove_epsilon_transitions()

    assert result.transitions == {
        "q0": {"a": {"q2", "q3"}},
        "q1": {"a": {"q2", "q3"}},
        "q2": {"b": {"q3"}},
        "q3": {"b": {"q3"}},
    }


def test_elimination_no_empty_transitions(nfa):
    result = nfa.remove_epsilon_transitions()

    for source, target, symbol in result.iter_transitions():
        assert symbol in result.input_symbols

    for state in result.states:
        for targets in result.transitions[state].values():
            assert targets


# Tests de conservation du langage.


def test_elimination_accepted_words(nfa):
    result = nfa.remove_epsilon_transitions()

    for word in ["a", "ab", "abb", "abbb"]:
        assert result.accepts_input(word)


def test_elimination_rejected_words(nfa):
    result = nfa.remove_epsilon_transitions()

    for word in ["", "b", "ba", "aa", "aba"]:
        assert not result.accepts_input(word)


def test_elimination_language(nfa):
    result = nfa.remove_epsilon_transitions()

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


def test_elimination_equivalence(nfa):
    first = nfa.determinize()

    second = (
        nfa.remove_epsilon_transitions()
        .determinize()
    )

    assert first.is_equivalent(second)


# Tests des cas particuliers.


def test_elimination_epsilon_language():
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

    result = nfa.remove_epsilon_transitions()

    assert result.accepts_input("")
    assert not result.accepts_input("a")
    assert result.final_states == {"q0", "q1"}


def test_elimination_empty_language():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q1"}},
        },
        initial_state="q0",
        final_states=set(),
    )

    result = nfa.remove_epsilon_transitions()

    assert result.is_empty()
    assert result.final_states == set()


def test_elimination_epsilon_cycle():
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

    result = nfa.remove_epsilon_transitions()

    assert result.final_states == {"q0", "q1"}

    assert result.transitions["q0"]["a"] == {
        "q0", "q1"
    }

    assert result.transitions["q1"]["a"] == {
        "q0", "q1"
    }

    assert result.determinize().is_universal()


def test_elimination_epsilon_self_loop():
    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {
                "": {"q0"},
                "a": {"q0"},
            },
        },
        initial_state="q0",
        final_states={"q0"},
    )

    result = nfa.remove_epsilon_transitions()

    assert result.transitions == {
        "q0": {"a": {"q0"}},
    }

    assert result.accepts_input("")
    assert result.accepts_input("aaa")


def test_elimination_without_epsilon():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    result = nfa.remove_epsilon_transitions()

    assert result.states == nfa.states
    assert result.transitions == nfa.transitions
    assert result.final_states == nfa.final_states


def test_elimination_multiple_epsilon_targets():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1", "q2"}},
            "q1": {"a": {"q3"}},
            "q2": {"b": {"q3"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    result = nfa.remove_epsilon_transitions()

    assert result.transitions["q0"]["a"] == {"q3"}
    assert result.transitions["q0"]["b"] == {"q3"}

    assert result.accepts_input("a")
    assert result.accepts_input("b")


def test_elimination_preserves_nondeterminism(nfa):
    result = nfa.remove_epsilon_transitions()

    assert not result.is_deterministic()


def test_elimination_empty_alphabet():
    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols=set(),
        transitions={
            "q0": {"": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    result = nfa.remove_epsilon_transitions()

    assert result.accepts_input("")
    assert result.transitions == {
        "q0": {},
        "q1": {},
    }


# Tests du wrapper natif.


def test_elimination_native_type(nfa):
    result = nfa.remove_epsilon_transitions_native()

    assert isinstance(result, ExtendedNFA)


def test_elimination_native_no_epsilon(nfa):
    result = nfa.remove_epsilon_transitions_native()

    for state in result.states:
        assert "" not in result.transitions[state]


def test_elimination_native_equivalence(nfa):
    first = (
        nfa.remove_epsilon_transitions()
        .determinize()
    )

    second = (
        nfa.remove_epsilon_transitions_native()
        .determinize()
    )

    assert first.is_equivalent(second)


# Tests de la surcharge eliminate_lambda.


def test_eliminate_lambda_return_type(nfa):
    assert isinstance(
        nfa.eliminate_lambda(),
        ExtendedNFA,
    )


def test_eliminate_lambda_no_epsilon(nfa):
    result = nfa.eliminate_lambda()

    for state in result.states:
        assert "" not in result.transitions[state]


def test_eliminate_lambda_exact_structure(nfa):
    first = nfa.remove_epsilon_transitions()
    second = nfa.eliminate_lambda()

    assert first.states == second.states
    assert first.input_symbols == second.input_symbols
    assert first.transitions == second.transitions
    assert first.initial_state == second.initial_state
    assert first.final_states == second.final_states


def test_eliminate_lambda_equivalence(nfa):
    first = nfa.determinize()
    second = nfa.eliminate_lambda().determinize()

    assert first.is_equivalent(second)


# Tests d'intégration.


def test_elimination_idempotence(nfa):
    first = nfa.remove_epsilon_transitions()
    second = first.remove_epsilon_transitions()

    assert first.states == second.states
    assert first.transitions == second.transitions
    assert first.final_states == second.final_states
    assert first.initial_state == second.initial_state


def test_elimination_and_trim(nfa):
    result = nfa.remove_epsilon_transitions().trim()

    assert result.is_trim()
    assert result.states == {"q0", "q2", "q3"}

    assert result.determinize().is_equivalent(
        nfa.determinize()
    )


def test_elimination_and_brzozowski(nfa):
    first = nfa.brzozowski_minimize()

    second = (
        nfa.remove_epsilon_transitions()
        .brzozowski_minimize()
    )

    assert first.is_isomorphic_to(second)


def test_elimination_immutability(nfa):
    nfa.remove_epsilon_transitions()
    nfa.remove_epsilon_transitions_native()
    nfa.eliminate_lambda()

    assert nfa.states == {"q0", "q1", "q2", "q3"}
    assert nfa.initial_state == "q0"
    assert nfa.final_states == {"q3"}

    assert nfa.transitions["q0"][""] == {"q1"}
    assert nfa.transitions["q1"]["a"] == {"q2"}
    assert nfa.transitions["q2"][""] == {"q3"}
    assert nfa.transitions["q3"]["b"] == {"q3"}