import pytest

from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA

from automata_extensions.fa.fa_mixins.regex_arden import (
    ArdenMixin,
)

from automata_extensions.regex.ast import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
    regex_to_string,
)


# ============================================================
# Fixtures
# ============================================================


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
def nfa():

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


# ============================================================
# Fonctions auxiliaires
# ============================================================


def regex_to_dfa(expression, alphabet):

    if expression is None:

        return ExtendedDFA(
            states={"q0"},
            input_symbols=alphabet,
            transitions={
                "q0": {
                    symbol: "q0"
                    for symbol in alphabet
                }
            },
            initial_state="q0",
            final_states=set(),
        )

    native_nfa = NFA.from_regex(
        expression,
        input_symbols=alphabet,
    )

    extended_nfa = ExtendedNFA(
        **native_nfa.input_parameters
    )

    return extended_nfa.determinize()


def make_automaton(expression, deterministic):

    native_nfa = NFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    automaton = ExtendedNFA(
        **native_nfa.input_parameters
    )

    if deterministic:
        return automaton.determinize()

    return automaton


# ============================================================
# Tests de construction du système
# ============================================================


def test_arden_system_states(dfa):

    states, R, B = dfa._arden_build_system()

    assert states == {"q0", "q1"}


def test_arden_system_loop(dfa):

    states, R, B = dfa._arden_build_system()

    assert R[("q0", "q0")] == Symbol("a")


def test_arden_system_transition(dfa):

    states, R, B = dfa._arden_build_system()

    assert R[("q0", "q1")] == Symbol("b")


def test_arden_system_missing_coefficient(dfa):

    states, R, B = dfa._arden_build_system()

    assert ("q1", "q0") not in R


def test_arden_system_final_constant(dfa):

    states, R, B = dfa._arden_build_system()

    assert isinstance(B["q1"], Epsilon)


def test_arden_system_non_final_constant(dfa):

    states, R, B = dfa._arden_build_system()

    assert isinstance(B["q0"], Empty)


def test_arden_system_epsilon(nfa):

    states, R, B = nfa._arden_build_system()

    assert isinstance(R[("q0", "q1")], Epsilon)


def test_arden_system_parallel_transitions():

    automaton = ExtendedNFA(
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

    states, R, B = automaton._arden_build_system()

    expression = R[("q0", "q1")]

    assert isinstance(expression, Union)

    assert {expression.left, expression.right} == {
        Symbol("a"),
        Symbol("b"),
    }


# ============================================================
# Tests d'élimination d'une inconnue
# ============================================================


def test_arden_eliminate_variable_removal(dfa):

    states, R, B = dfa._arden_build_system()

    dfa._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert states == {"q0"}
    assert "q1" not in B

    assert all(
        "q1" not in key
        for key in R
    )


def test_arden_eliminate_variable_constant(dfa):

    states, R, B = dfa._arden_build_system()

    dfa._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert B["q0"] == Symbol("b")


def test_arden_eliminate_variable_loop():

    states = {"q0", "q1"}

    R = {
        ("q0", "q1"): Symbol("a"),
        ("q1", "q1"): Symbol("b"),
    }

    B = {
        "q0": Empty(),
        "q1": Epsilon(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert B["q0"] == Concat(
        Symbol("a"),
        Star(Symbol("b")),
    )


def test_arden_eliminate_variable_indirect_path():

    states = {"q0", "q1", "q2"}

    R = {
        ("q0", "q1"): Symbol("a"),
        ("q1", "q2"): Symbol("b"),
    }

    B = {
        "q0": Empty(),
        "q1": Empty(),
        "q2": Epsilon(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert R[("q0", "q2")] == Concat(
        Symbol("a"),
        Symbol("b"),
    )


def test_arden_eliminate_variable_direct_and_indirect():

    states = {"q0", "q1", "q2"}

    R = {
        ("q0", "q1"): Symbol("a"),
        ("q1", "q2"): Symbol("b"),
        ("q0", "q2"): Symbol("c"),
    }

    B = {
        "q0": Empty(),
        "q1": Empty(),
        "q2": Epsilon(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert R[("q0", "q2")] == Union(
        Symbol("c"),
        Concat(Symbol("a"), Symbol("b")),
    )


def test_arden_eliminate_variable_creates_loop():

    states = {"q0", "q1"}

    R = {
        ("q0", "q1"): Symbol("a"),
        ("q1", "q0"): Symbol("b"),
    }

    B = {
        "q0": Epsilon(),
        "q1": Empty(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert R[("q0", "q0")] == Concat(
        Symbol("a"),
        Symbol("b"),
    )


def test_arden_eliminate_variable_without_path():

    states = {"q0", "q1"}

    R = {}

    B = {
        "q0": Empty(),
        "q1": Epsilon(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert R == {}
    assert isinstance(B["q0"], Empty)


def test_arden_eliminate_variable_constant_union():

    states = {"q0", "q1"}

    R = {
        ("q0", "q1"): Symbol("a"),
    }

    B = {
        "q0": Epsilon(),
        "q1": Epsilon(),
    }

    ArdenMixin._arden_eliminate_variable(
        states, R, B, "q1"
    )

    assert B["q0"] == Union(
        Epsilon(),
        Symbol("a"),
    )


# ============================================================
# Tests de résolution du système
# ============================================================


def test_arden_dfa_ast_type(dfa):

    assert isinstance(dfa._arden_ast(), Regex)


def test_arden_nfa_ast_type(nfa):

    assert isinstance(nfa._arden_ast(), Regex)


def test_arden_dfa_expression(dfa):

    assert dfa.to_regex_arden() == "a*b"


def test_arden_nfa_expression(nfa):

    assert nfa.to_regex_arden() == "a*b"


# ============================================================
# Tests d'équivalence des langages
# ============================================================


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
    ],
)
@pytest.mark.parametrize("deterministic", [True, False])
def test_arden_language_equivalence(
    expression,
    deterministic,
):

    automaton = make_automaton(
        expression,
        deterministic,
    )

    result = automaton.to_regex_arden()

    obtained = regex_to_dfa(
        result,
        automaton.input_symbols,
    )

    expected = regex_to_dfa(
        expression,
        automaton.input_symbols,
    )

    assert obtained == expected


# ============================================================
# Tests des cas limites
# ============================================================


@pytest.mark.parametrize("deterministic", [True, False])
def test_arden_empty_language(deterministic):

    automaton = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q0"}},
        },
        initial_state="q0",
        final_states=set(),
    )

    if deterministic:
        automaton = automaton.determinize()

    assert automaton.to_regex_arden() is None


@pytest.mark.parametrize("deterministic", [True, False])
def test_arden_epsilon_language(deterministic):

    automaton = ExtendedNFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    if deterministic:
        automaton = automaton.determinize()

    assert automaton.to_regex_arden() == "()"


def test_arden_empty_alphabet():

    automaton = ExtendedDFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert automaton.to_regex_arden() == "()"


def test_arden_multiple_final_states():

    automaton = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": {"q1"},
                "b": {"q2"},
            },
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    obtained = regex_to_dfa(
        automaton.to_regex_arden(),
        automaton.input_symbols,
    )

    expected = regex_to_dfa(
        "a|b",
        automaton.input_symbols,
    )

    assert obtained == expected


def test_arden_epsilon_cycle():

    automaton = ExtendedNFA(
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

    assert automaton.to_regex_arden() == "a"


def test_arden_initial_state_final():

    automaton = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert automaton.to_regex_arden() == "a*"


def test_arden_unreachable_final_state():

    automaton = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert automaton.to_regex_arden() is None


# ============================================================
# Tests d'immuabilité
# ============================================================


def test_arden_dfa_immutability(dfa):

    original = dfa.copy()

    dfa.to_regex_arden()

    assert dfa.input_parameters == original.input_parameters


def test_arden_nfa_immutability(nfa):

    original = nfa.copy()

    nfa.to_regex_arden()

    assert nfa.input_parameters == original.input_parameters


# ============================================================
# Comparaison avec RegexMixin
# ============================================================


@pytest.mark.parametrize(
    "expression",
    [
        "a",
        "a*b",
        "(a|b)*",
        "(a|b)*abb",
        "(ab|ba)*",
    ],
)
@pytest.mark.parametrize("deterministic", [True, False])
def test_arden_state_elimination_comparison(
    expression,
    deterministic,
):

    automaton = make_automaton(
        expression,
        deterministic,
    )

    arden = regex_to_dfa(
        automaton.to_regex_arden(),
        automaton.input_symbols,
    )

    elimination = regex_to_dfa(
        automaton.to_regex(),
        automaton.input_symbols,
    )

    assert arden == elimination


# ============================================================
# Tests d'intégration locale
# ============================================================


def test_arden_minimization(dfa):

    minimized = dfa.minimize()

    obtained = regex_to_dfa(
        minimized.to_regex_arden(),
        dfa.input_symbols,
    )

    assert obtained == dfa


def test_arden_determinization(nfa):

    deterministic = nfa.determinize()

    obtained = regex_to_dfa(
        nfa.to_regex_arden(),
        nfa.input_symbols,
    )

    assert obtained == deterministic


def test_arden_epsilon_elimination(nfa):

    without_epsilon = nfa.remove_epsilon_transitions()

    obtained = regex_to_dfa(
        without_epsilon.to_regex_arden(),
        nfa.input_symbols,
    )

    assert obtained == nfa.determinize()


def test_arden_language_operations(dfa):

    automaton = dfa.kleene_star()

    obtained = regex_to_dfa(
        automaton.to_regex_arden(),
        automaton.input_symbols,
    )

    assert obtained == automaton.determinize()