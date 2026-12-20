import pytest

from math import factorial

from automata.fa.nfa import NFA

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
)

from automata_extensions.fa.fa_mixins.regex_optimum import (
    RegexOptimumMixin,
)

from automata_extensions.regex.ast import (
    Empty,
    Epsilon,
    Symbol,
    Union,
    Star,
    regex_to_string,
)


# ============================================================
# Fixtures
# ============================================================


@pytest.fixture
def dfa():

    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "0", "b": "2"},
        },
        initial_state="0",
        final_states={"0"},
    )


@pytest.fixture
def large_dfa():

    return ExtendedDFA(
        states=set(range(7)),
        input_symbols={"a"},
        transitions={
            state: {"a": (state + 1) % 7}
            for state in range(7)
        },
        initial_state=0,
        final_states={0},
    )


# ============================================================
# Fonctions auxiliaires
# ============================================================


def make_automaton(expression, deterministic):

    native = NFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    automaton = ExtendedNFA(
        **native.input_parameters
    )

    if deterministic:

        return automaton.determinize()

    return automaton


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

    native = NFA.from_regex(
        expression,
        input_symbols=alphabet,
    )

    return ExtendedNFA(
        **native.input_parameters
    ).determinize()


# ============================================================
# Tests du coût heuristique
# ============================================================


def test_optimum_state_cost():

    R = {
        ("0", "1"): Symbol("a"),
        ("2", "1"): Symbol("a"),
        ("1", "3"): Symbol("b"),
        ("1", "4"): Symbol("b"),
    }

    assert RegexOptimumMixin._regex_optimum_state_cost(
        "1", R
    ) == 4


def test_optimum_state_cost_ignores_loop():

    R = {
        ("0", "1"): Symbol("a"),
        ("1", "1"): Symbol("b"),
        ("1", "2"): Symbol("a"),
    }

    assert RegexOptimumMixin._regex_optimum_state_cost(
        "1", R
    ) == 1


def test_optimum_state_cost_without_transition():

    assert RegexOptimumMixin._regex_optimum_state_cost(
        "0", {}
    ) == 0


# ============================================================
# Tests de génération des ordres
# ============================================================


def test_optimum_exhaustive_orders(dfa):

    orders = list(dfa._regex_optimum_orders())

    assert len(orders) == factorial(3)
    assert len(set(orders)) == factorial(3)


def test_optimum_arden_exhaustive_orders(dfa):

    orders = list(
        dfa._regex_optimum_orders(arden=True)
    )

    assert len(orders) == factorial(2)


def test_optimum_orders_validity(dfa):

    for order in dfa._regex_optimum_orders():

        assert set(order) == dfa.states
        assert len(order) == len(dfa.states)


def test_optimum_arden_orders_validity(dfa):

    for order in dfa._regex_optimum_orders(arden=True):

        assert set(order) == (
            dfa.states - {dfa.initial_state}
        )

        assert len(order) == len(dfa.states) - 1


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_greedy_order(large_dfa, arden):

    order = large_dfa._regex_optimum_greedy_order(
        arden
    )

    expected = set(large_dfa.states)

    if arden:

        expected.remove(large_dfa.initial_state)

    assert set(order) == expected
    assert len(order) == len(expected)


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_heuristic_orders(large_dfa, arden):

    orders = list(
        large_dfa._regex_optimum_orders(arden)
    )

    assert 1 <= len(orders) <= 4
    assert len(orders) == len(set(orders))


def test_optimum_single_state_arden_order():

    automaton = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {"a": "0"}},
        initial_state="0",
        final_states={"0"},
    )

    assert list(
        automaton._regex_optimum_orders(arden=True)
    ) == [()]


# ============================================================
# Tests de la fonction de score
# ============================================================


def test_optimum_score_empty():

    assert RegexOptimumMixin._regex_optimum_score(
        Empty()
    ) == (0, 1, "")


def test_optimum_score_epsilon():

    assert RegexOptimumMixin._regex_optimum_score(
        Epsilon()
    ) == (2, 1, "()")


def test_optimum_score_symbol():

    assert RegexOptimumMixin._regex_optimum_score(
        Symbol("a")
    ) == (1, 1, "a")


def test_optimum_score_union():

    expression = Union(Symbol("a"), Symbol("b"))

    assert RegexOptimumMixin._regex_optimum_score(
        expression
    ) == (3, 3, "a|b")


def test_optimum_score_comparison():

    small = Star(Symbol("a"))

    large = Union(
        Star(Symbol("a")),
        Symbol("a"),
    )

    assert RegexOptimumMixin._regex_optimum_score(
        small
    ) < RegexOptimumMixin._regex_optimum_score(
        large
    )


# ============================================================
# Tests des ordres personnalisés
# ============================================================


def test_optimum_custom_elimination_order(dfa):

    expression = dfa._regex_elimination_ast(
        ("1", "2", "0")
    )

    result = regex_to_string(expression)

    assert result in {
        "(b|ab*ab*a)*",
        "(ab*ab*a|b)*",
    }


def test_optimum_custom_arden_order(dfa):

    expression = dfa._arden_ast(
        ("2", "1")
    )

    result = regex_to_string(expression)

    assert result in {
        "(b|ab*ab*a)*",
        "(ab*ab*a|b)*",
    }


# ============================================================
# Tests de l'exemple du professeur
# ============================================================


def test_optimum_reference_example(dfa):

    result = dfa.to_regex_optimum()

    assert result in {
        "(b|ab*ab*a)*",
        "(ab*ab*a|b)*",
    }


def test_optimum_arden_reference_example(dfa):

    result = dfa.to_regex_arden_optimum()

    assert result in {
        "(b|ab*ab*a)*",
        "(ab*ab*a|b)*",
    }


def test_optimum_reference_improvement(dfa):

    assert len(dfa.to_regex_optimum()) < len(
        dfa.to_regex()
    )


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
@pytest.mark.parametrize("arden", [True, False])
def test_optimum_language_equivalence(
    expression,
    deterministic,
    arden,
):

    automaton = make_automaton(
        expression,
        deterministic,
    )

    if arden:

        result = automaton.to_regex_arden_optimum()

    else:

        result = automaton.to_regex_optimum()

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
# Tests de non-dégradation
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
@pytest.mark.parametrize("arden", [True, False])
def test_optimum_never_longer(expression, arden):

    automaton = make_automaton(
        expression,
        deterministic=True,
    )

    if arden:

        original = automaton.to_regex_arden()
        optimized = automaton.to_regex_arden_optimum()

    else:

        original = automaton.to_regex()
        optimized = automaton.to_regex_optimum()

    assert len(optimized) <= len(original)


# ============================================================
# Tests des cas limites
# ============================================================


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_empty_language(arden):

    automaton = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {"a": "0"}},
        initial_state="0",
        final_states=set(),
    )

    if arden:

        assert automaton.to_regex_arden_optimum() is None

    else:

        assert automaton.to_regex_optimum() is None


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_epsilon_language(arden):

    automaton = ExtendedDFA(
        states={"0"},
        input_symbols=set(),
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"},
    )

    if arden:

        assert automaton.to_regex_arden_optimum() == "()"

    else:

        assert automaton.to_regex_optimum() == "()"


# ============================================================
# Tests d'immuabilité
# ============================================================


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_immutability(dfa, arden):

    original = dfa.copy()

    if arden:

        dfa.to_regex_arden_optimum()

    else:

        dfa.to_regex_optimum()

    assert dfa.input_parameters == original.input_parameters


# ============================================================
# Tests d'intégration locale
# ============================================================


@pytest.mark.parametrize("arden", [True, False])
def test_optimum_large_automaton(large_dfa, arden):

    if arden:

        result = large_dfa.to_regex_arden_optimum()

    else:

        result = large_dfa.to_regex_optimum()

    obtained = regex_to_dfa(
        result,
        large_dfa.input_symbols,
    )

    assert obtained == large_dfa


def test_optimum_minimization(dfa):

    minimized = dfa.minimize()

    result = minimized.to_regex_optimum()

    obtained = regex_to_dfa(
        result,
        dfa.input_symbols,
    )

    assert obtained == dfa


def test_optimum_arden_determinization():

    automaton = make_automaton(
        "(ab|ba)*",
        deterministic=False,
    )

    deterministic = automaton.determinize()

    result = deterministic.to_regex_arden_optimum()

    obtained = regex_to_dfa(
        result,
        automaton.input_symbols,
    )

    assert obtained == deterministic