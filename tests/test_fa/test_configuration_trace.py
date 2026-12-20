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
def partial_dfa():
    # Langage : ab*
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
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


def test_configuration_trace__dfa_accepted(dfa):
    assert dfa.configuration_trace("abb") == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
    ]


def test_configuration_trace__dfa_rejected(dfa):
    assert dfa.configuration_trace("aba") == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
        frozenset({"trap"}),
    ]


def test_configuration_trace__dfa_empty_word(dfa):
    assert dfa.configuration_trace("") == [
        frozenset({"q0"}),
    ]


def test_configuration_trace__dfa_unknown_symbol(dfa):
    assert dfa.configuration_trace("acb") == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset(),
        frozenset(),
    ]


def test_configuration_trace__dfa_length(dfa):
    for word in ["", "a", "abb", "ba", "abc"]:
        assert len(dfa.configuration_trace(word)) == len(word) + 1


def test_configuration_trace__dfa_return_type(dfa):
    trace = dfa.configuration_trace("abb")

    assert isinstance(trace, list)

    for configuration in trace:
        assert isinstance(configuration, frozenset)


# Tests des DFA partiels.


def test_configuration_trace__partial_dfa_accepted(partial_dfa):
    assert partial_dfa.configuration_trace("abb") == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
    ]


def test_configuration_trace__partial_dfa_blocked(partial_dfa):
    assert partial_dfa.configuration_trace("abab") == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q1"}),
        frozenset(),
        frozenset(),
    ]


def test_configuration_trace__partial_dfa_initial_block(partial_dfa):
    assert partial_dfa.configuration_trace("baa") == [
        frozenset({"q0"}),
        frozenset(),
        frozenset(),
        frozenset(),
    ]


# Tests des NFA.


def test_configuration_trace__nfa_accepted(nfa):
    assert nfa.configuration_trace("abb") == [
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
        frozenset({"q2"}),
        frozenset({"q2"}),
    ]


def test_configuration_trace__nfa_rejected(nfa):
    assert nfa.configuration_trace("abab") == [
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
        frozenset({"q2"}),
        frozenset(),
        frozenset(),
    ]


def test_configuration_trace__nfa_empty_word(nfa):
    assert nfa.configuration_trace("") == [
        frozenset({"q0", "q1"}),
    ]


def test_configuration_trace__nfa_unknown_symbol(nfa):
    assert nfa.configuration_trace("acb") == [
        frozenset({"q0", "q1"}),
        frozenset({"q2"}),
        frozenset(),
        frozenset(),
    ]


def test_configuration_trace__nfa_return_type(nfa):
    trace = nfa.configuration_trace("abb")

    assert isinstance(trace, list)

    for configuration in trace:
        assert isinstance(configuration, frozenset)


def test_configuration_trace__nfa_length(nfa):
    for word in ["", "a", "abb", "ba", "abc"]:
        assert len(nfa.configuration_trace(word)) == len(word) + 1


def test_configuration_trace__nfa_multiple_paths():
    nfa = ExtendedNFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {"b": {"q3"}},
            "q2": {"b": {"q4"}},
            "q3": {},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    assert nfa.configuration_trace("ab") == [
        frozenset({"q0"}),
        frozenset({"q1", "q2"}),
        frozenset({"q3", "q4"}),
    ]


def test_configuration_trace__nfa_epsilon_after_symbol():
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

    assert nfa.configuration_trace("a") == [
        frozenset({"q0"}),
        frozenset({"q1", "q2"}),
    ]


def test_configuration_trace__nfa_epsilon_cycle():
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

    assert nfa.configuration_trace("aa") == [
        frozenset({"q0", "q1"}),
        frozenset({"q0", "q1"}),
        frozenset({"q0", "q1"}),
    ]


# Tests des cas particuliers.


def test_configuration_trace_empty_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.configuration_trace("aa") == [
        frozenset({"q0"}),
        frozenset({"q0"}),
        frozenset({"q0"}),
    ]


def test_configuration_trace_empty_alphabet():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.configuration_trace("") == [
        frozenset({"q0"}),
    ]

    assert dfa.configuration_trace("a") == [
        frozenset({"q0"}),
        frozenset(),
    ]


def test_configuration_trace_integer_states():
    dfa = ExtendedDFA(
        states={0, 1},
        input_symbols={"a"},
        transitions={
            0: {"a": 1},
            1: {"a": 1},
        },
        initial_state=0,
        final_states={1},
    )

    assert dfa.configuration_trace("a") == [
        frozenset({0}),
        frozenset({1}),
    ]


def test_configuration_trace_frozenset_states():
    q0 = frozenset({0, 1})
    q1 = frozenset({2})

    dfa = ExtendedDFA(
        states={q0, q1},
        input_symbols={"a"},
        transitions={
            q0: {"a": q1},
            q1: {"a": q1},
        },
        initial_state=q0,
        final_states={q1},
    )

    assert dfa.configuration_trace("a") == [
        frozenset({q0}),
        frozenset({q1}),
    ]


def test_configuration_trace_gnfa_unsupported(dfa):
    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(NotImplementedError):
        gnfa.configuration_trace("a")


# Tests d'intégration.


def test_configuration_trace_acceptance_consistency_dfa(dfa):
    for length in range(6):
        for letters in product(
            dfa.input_symbols, repeat=length
        ):
            word = "".join(letters)
            trace = dfa.configuration_trace(word)

            assert dfa.accepts(word) == bool(
                trace[-1] & dfa.final_states
            )


def test_configuration_trace_acceptance_consistency_nfa(nfa):
    for length in range(6):
        for letters in product(
            nfa.input_symbols, repeat=length
        ):
            word = "".join(letters)
            trace = nfa.configuration_trace(word)

            assert nfa.accepts(word) == bool(
                trace[-1] & nfa.final_states
            )


def test_configuration_trace_acceptance_consistency_partial(partial_dfa):
    for length in range(6):
        for letters in product(
            partial_dfa.input_symbols, repeat=length
        ):
            word = "".join(letters)
            trace = partial_dfa.configuration_trace(word)

            assert partial_dfa.accepts(word) == bool(
                trace[-1] & partial_dfa.final_states
            )


def test_configuration_trace_determinization(nfa):
    dfa = nfa.determinize()

    for word in ["", "a", "abb", "abab", "ba"]:
        nfa_trace = nfa.configuration_trace(word)
        dfa_trace = dfa.configuration_trace(word)

        expected = [
            frozenset({configuration})
            for configuration in nfa_trace
        ]

        assert dfa_trace == expected


def test_configuration_trace_states_subset(nfa):
    for word in ["", "a", "abb", "abab"]:
        for configuration in nfa.configuration_trace(word):
            assert configuration.issubset(nfa.states)


def test_configuration_trace_immutability(nfa):
    nfa.configuration_trace("abb")
    nfa.configuration_trace("abab")

    assert nfa.states == {"q0", "q1", "q2"}
    assert nfa.initial_state == "q0"
    assert nfa.final_states == {"q2"}

    assert nfa.transitions == {
        "q0": {"": {"q1"}},
        "q1": {"a": {"q2"}},
        "q2": {"b": {"q2"}},
    }


def test_configuration_trace_independent_traces(nfa):
    first = nfa.configuration_trace("abb")
    second = nfa.configuration_trace("abb")

    first.clear()

    assert len(second) == 4