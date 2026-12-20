import pytest

from automata.fa.nfa import NFA

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)

from automata_extensions.regex import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    regex_to_string,
)


# Fixtures

@pytest.fixture
def dfa():

    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q0", "b": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


@pytest.fixture
def epsilon_nfa():

    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q1"}, "b": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )


# Fonctions auxiliaires

def regex_to_dfa(expression, alphabet):

    if expression is None:

        return ExtendedDFA(
            states={"empty"},
            input_symbols=alphabet,
            transitions={
                "empty": {
                    symbol: "empty"
                    for symbol in alphabet
                }
            },
            initial_state="empty",
            final_states=set(),
        )

    native = NFA.from_regex(
        expression,
        input_symbols=alphabet
    )

    return ExtendedNFA(
        **native.input_parameters
    ).determinize()


def as_dfa(automaton):

    if isinstance(automaton, ExtendedDFA):

        return automaton

    return automaton.determinize()


# Tests de normalisation

def test_regex_normalization_states(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    assert len(states) == len(dfa.states) + 2
    assert initial != final
    assert initial not in dfa.states
    assert final not in dfa.states


def test_regex_normalization_initial(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    assert transitions[
        (initial, dfa.initial_state)
    ] == Epsilon()

    assert all(
        target != initial
        for source, target in transitions
    )


def test_regex_normalization_final(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    for state in dfa.final_states:

        assert transitions[(state, final)] == Epsilon()

    assert all(
        source != final
        for source, target in transitions
    )


def test_regex_normalization_symbols(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    assert transitions[("q0", "q0")] == Symbol("a")
    assert transitions[("q0", "q1")] == Symbol("b")


def test_regex_normalization_epsilon(epsilon_nfa):

    states, transitions, initial, final = (
        epsilon_nfa._regex_normalize()
    )

    assert transitions[("q0", "q1")] == Epsilon()


def test_regex_normalization_parallel_transitions():

    nfa = ExtendedNFA.from_regex(
        "a|b",
        input_symbols={"a", "b"}
    )

    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": {"q1"},
                "b": {"q1"},
            },
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    states, transitions, initial, final = (
        nfa._regex_normalize()
    )

    expression = regex_to_string(
        transitions[("q0", "q1")]
    )

    assert expression in {"a|b", "b|a"}


def test_regex_normalization_name_collision():

    nfa = ExtendedNFA(
        states={"regex_initial", "regex_final"},
        input_symbols={"a"},
        transitions={
            "regex_initial": {"a": {"regex_final"}},
            "regex_final": {},
        },
        initial_state="regex_initial",
        final_states={"regex_final"},
    )

    states, transitions, initial, final = (
        nfa._regex_normalize()
    )

    assert initial not in nfa.states
    assert final not in nfa.states
    assert len(states) == 4


# Tests d'elimination d'un etat

def test_regex_elimination_state_removal(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    dfa._regex_eliminate_state(
        states, transitions, "q0"
    )

    assert "q0" not in states

    assert all(
        "q0" not in key
        for key in transitions
    )


def test_regex_elimination_indirect_path(dfa):

    states, transitions, initial, final = (
        dfa._regex_normalize()
    )

    dfa._regex_eliminate_state(
        states, transitions, "q0"
    )

    assert regex_to_string(
        transitions[(initial, "q1")]
    ) == "a*b"


def test_regex_elimination_direct_and_indirect(dfa):

    states = {"p", "r", "q"}

    transitions = {
        ("p", "q"): Symbol("d"),
        ("p", "r"): Symbol("a"),
        ("r", "r"): Symbol("b"),
        ("r", "q"): Symbol("c"),
    }

    dfa._regex_eliminate_state(
        states, transitions, "r"
    )

    assert regex_to_string(
        transitions[("p", "q")]
    ) == "d|ab*c"


def test_regex_elimination_creates_loop(dfa):

    states = {"p", "r"}

    transitions = {
        ("p", "r"): Symbol("a"),
        ("r", "p"): Symbol("b"),
    }

    dfa._regex_eliminate_state(
        states, transitions, "r"
    )

    assert regex_to_string(
        transitions[("p", "p")]
    ) == "ab"


def test_regex_elimination_without_path(dfa):

    states = {"p", "r", "q"}

    transitions = {
        ("p", "r"): Symbol("a"),
    }

    dfa._regex_eliminate_state(
        states, transitions, "r"
    )

    assert ("p", "q") not in transitions


# Tests de conversion DFA et NFA

def test_regex_dfa_ast_type(dfa):

    assert isinstance(
        dfa._regex_elimination_ast(),
        Regex
    )


def test_regex_nfa_ast_type(epsilon_nfa):

    assert isinstance(
        epsilon_nfa._regex_elimination_ast(),
        Regex
    )


def test_regex_dfa_expression(dfa):

    assert dfa.to_regex() == "a*b"


def test_regex_nfa_expression(epsilon_nfa):

    assert epsilon_nfa.to_regex() == "a*b"


@pytest.mark.parametrize(
    "expression",
    [
        "a",
        "ab",
        "a|b",
        "a*",
        "(a|b)*",
        "(a|b)*abb",
        "(ab|ba)*",
        "a*b*",
        "(a|())b",
        "(ab)*|ba",
    ]
)
def test_regex_nfa_language_equivalence(expression):

    nfa = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"}
    )

    result = regex_to_dfa(
        nfa.to_regex(),
        nfa.input_symbols
    )

    assert result.is_equivalent(nfa.determinize())


@pytest.mark.parametrize(
    "expression",
    [
        "a",
        "ab",
        "a|b",
        "a*",
        "(a|b)*",
        "(a|b)*abb",
        "(ab|ba)*",
        "a*b*",
        "(a|())b",
        "(ab)*|ba",
    ]
)
def test_regex_dfa_language_equivalence(expression):

    dfa = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"}
    ).determinize()

    result = regex_to_dfa(
        dfa.to_regex(),
        dfa.input_symbols
    )

    assert result.is_equivalent(dfa)


# Tests des cas limites

@pytest.mark.parametrize("deterministic", [True, False])
def test_regex_empty_language(deterministic):

    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states=set(),
    )

    automaton = (
        nfa.determinize() if deterministic else nfa
    )

    assert automaton.to_regex() is None

    assert isinstance(
        automaton._regex_elimination_ast(),
        Empty
    )


@pytest.mark.parametrize("deterministic", [True, False])
def test_regex_epsilon_language(deterministic):

    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    automaton = (
        nfa.determinize() if deterministic else nfa
    )

    assert automaton.to_regex() == "()"


def test_regex_empty_alphabet():

    nfa = ExtendedNFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert nfa.to_regex() == "()"


def test_regex_multiple_final_states():

    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
    )

    result = regex_to_dfa(
        nfa.to_regex(),
        nfa.input_symbols
    )

    assert result.is_equivalent(nfa.determinize())


def test_regex_epsilon_cycle():

    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q0"}, "a": {"q1"}},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    result = regex_to_dfa(
        nfa.to_regex(),
        nfa.input_symbols
    )

    assert result.is_equivalent(nfa.determinize())


# Tests d'immuabilite

def test_regex_dfa_immutability(dfa):

    before = dfa.input_parameters

    dfa.to_regex()

    assert dfa.input_parameters == before


def test_regex_nfa_immutability(epsilon_nfa):

    before = epsilon_nfa.input_parameters

    epsilon_nfa.to_regex()

    assert epsilon_nfa.input_parameters == before


# Tests de comparaison avec automata-lib

@pytest.mark.parametrize(
    "expression",
    [
        "a",
        "a*b",
        "(a|b)*",
        "(a|b)*abb",
        "(ab|ba)*",
    ]
)
@pytest.mark.parametrize("deterministic", [True, False])
def test_regex_native_comparison(
    expression, deterministic
):

    nfa = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"}
    )

    automaton = (
        nfa.determinize() if deterministic else nfa
    )

    first = regex_to_dfa(
        automaton.to_regex(),
        automaton.input_symbols
    )

    second = regex_to_dfa(
        automaton.to_regex_native(),
        automaton.input_symbols
    )

    assert first.is_equivalent(second)

    assert first.is_equivalent(as_dfa(automaton))


# Tests de preservation de l'architecture

def test_regex_gnfa_native_method(dfa):

    gnfa = ExtendedGNFA.from_dfa(dfa)

    result = regex_to_dfa(
        gnfa.to_regex(),
        dfa.input_symbols
    )

    assert result.is_equivalent(dfa)


# Tests d'integration locale

def test_regex_minimization(dfa):

    first = regex_to_dfa(
        dfa.to_regex(),
        dfa.input_symbols
    )

    second = regex_to_dfa(
        dfa.minimize().to_regex(),
        dfa.input_symbols
    )

    assert first.is_equivalent(second)


def test_regex_determinization(epsilon_nfa):

    first = regex_to_dfa(
        epsilon_nfa.to_regex(),
        epsilon_nfa.input_symbols
    )

    second = regex_to_dfa(
        epsilon_nfa.determinize().to_regex(),
        epsilon_nfa.input_symbols
    )

    assert first.is_equivalent(second)


def test_regex_epsilon_elimination(epsilon_nfa):

    first = regex_to_dfa(
        epsilon_nfa.to_regex(),
        epsilon_nfa.input_symbols
    )

    second = regex_to_dfa(
        epsilon_nfa.remove_epsilon_transitions().to_regex(),
        epsilon_nfa.input_symbols
    )

    assert first.is_equivalent(second)


def test_regex_language_operations(dfa):

    nfa = dfa.kleene_star()

    result = regex_to_dfa(
        nfa.to_regex(),
        nfa.input_symbols
    )

    assert result.is_equivalent(nfa.determinize())

