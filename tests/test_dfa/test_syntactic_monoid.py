from itertools import product

import pytest

from automata_extensions.fa.dfa import ExtendedDFA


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
            "2": {"a": "0", "b": "2"}
        },
        initial_state="0",
        final_states={"0"}
    )


@pytest.fixture
def partial_dfa():
    return ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1"},
            "1": {}
        },
        initial_state="0",
        final_states={"1"},
        allow_partial=True
    )


@pytest.fixture
def nonminimal_dfa():
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "2"},
            "1": {"a": "1", "b": "1"},
            "2": {"a": "2", "b": "2"}
        },
        initial_state="0",
        final_states={"1", "2"}
    )


@pytest.fixture
def full_transformation_dfa():
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b", "c"},
        transitions={
            "0": {"a": "1", "b": "1", "c": "0"},
            "1": {"a": "2", "b": "0", "c": "1"},
            "2": {"a": "0", "b": "2", "c": "1"}
        },
        initial_state="0",
        final_states={"0"}
    )


# ============================================================
# Fonctions auxiliaires
# ============================================================

def compose(f, g):
    return tuple(g[f[i]] for i in range(len(f)))


def word_transformation(automaton, word):
    result = []

    for i in range(len(automaton.states)):

        current = f"q{i}"

        for symbol in word:
            current = automaton.transitions[current][symbol]

        result.append(int(current[1:]))

    return tuple(result)


# ============================================================
# 1. Structure du monoïde syntaxique
# ============================================================

def test_monoid_return_type(dfa):
    assert isinstance(dfa.syntactic_monoid(), frozenset)


def test_monoid_transformation_type(dfa):
    monoid = dfa.syntactic_monoid()

    assert all(isinstance(f, tuple) for f in monoid)


def test_monoid_value_type(dfa):
    monoid = dfa.syntactic_monoid()

    assert all(
        isinstance(value, int)
        for f in monoid
        for value in f
    )


def test_monoid_cardinality(dfa):
    assert len(dfa.syntactic_monoid()) == 3


def test_monoid_exact_result(dfa):
    assert dfa.syntactic_monoid() == frozenset({
        (0, 1, 2),
        (1, 2, 0),
        (2, 0, 1)
    })


def test_monoid_transformation_length(dfa):
    monoid = dfa.syntactic_monoid()

    assert all(len(f) == 3 for f in monoid)


def test_monoid_valid_indices(dfa):
    monoid = dfa.syntactic_monoid()

    assert all(
        0 <= value < 3
        for f in monoid
        for value in f
    )


def test_monoid_identity(dfa):
    assert (0, 1, 2) in dfa.syntactic_monoid()


def test_monoid_generators(dfa):
    monoid = dfa.syntactic_monoid()

    assert (1, 2, 0) in monoid
    assert (0, 1, 2) in monoid


# ============================================================
# 2. Propriétés algébriques
# ============================================================

def test_monoid_closure(dfa):
    monoid = dfa.syntactic_monoid()

    for f in monoid:
        for g in monoid:
            assert compose(f, g) in monoid


def test_monoid_associativity(dfa):
    monoid = dfa.syntactic_monoid()

    for f in monoid:
        for g in monoid:
            for h in monoid:

                assert compose(
                    compose(f, g), h
                ) == compose(
                    f, compose(g, h)
                )


def test_monoid_left_identity(dfa):
    monoid = dfa.syntactic_monoid()
    identity = (0, 1, 2)

    for f in monoid:
        assert compose(identity, f) == f


def test_monoid_right_identity(dfa):
    monoid = dfa.syntactic_monoid()
    identity = (0, 1, 2)

    for f in monoid:
        assert compose(f, identity) == f


def test_monoid_cardinality_bound(dfa):
    residual = dfa.residual_automaton()
    n = len(residual.states)

    assert 1 <= len(dfa.syntactic_monoid()) <= n ** n


def test_monoid_cyclic_composition(dfa):
    monoid = dfa.syntactic_monoid()

    a = (1, 2, 0)

    aa = compose(a, a)
    aaa = compose(aa, a)

    assert aa == (2, 0, 1)
    assert aaa == (0, 1, 2)
    assert aa in monoid
    assert aaa in monoid


# ============================================================
# 3. Transformations induites par les mots
# ============================================================

@pytest.mark.parametrize(
    "word,expected",
    [
        ("", (0, 1, 2)),
        ("a", (1, 2, 0)),
        ("aa", (2, 0, 1)),
        ("aaa", (0, 1, 2)),
        ("aaaa", (1, 2, 0)),
        ("b", (0, 1, 2)),
        ("bbb", (0, 1, 2)),
        ("ab", (1, 2, 0)),
        ("ba", (1, 2, 0)),
        ("aba", (2, 0, 1)),
        ("ababa", (0, 1, 2))
    ]
)
def test_monoid_word_transformation(dfa, word, expected):
    residual = dfa.residual_automaton()
    monoid = dfa.syntactic_monoid()

    transformation = word_transformation(residual, word)

    assert transformation == expected
    assert transformation in monoid


@pytest.mark.parametrize("length", range(6))
def test_monoid_contains_word_transformations(dfa, length):
    residual = dfa.residual_automaton()
    monoid = dfa.syntactic_monoid()

    for symbols in product("ab", repeat=length):

        word = "".join(symbols)

        transformation = word_transformation(residual, word)

        assert transformation in monoid


def test_monoid_all_elements_reachable(dfa):
    residual = dfa.residual_automaton()

    obtained = set()

    for length in range(3):
        for symbols in product("ab", repeat=length):

            word = "".join(symbols)

            obtained.add(
                word_transformation(residual, word)
            )

    assert obtained == dfa.syntactic_monoid()


# ============================================================
# 4. Invariance par rapport au langage
# ============================================================

def test_monoid_minimization_invariance(dfa):
    assert (
        dfa.syntactic_monoid()
        == dfa.minimize().syntactic_monoid()
    )


def test_monoid_residual_invariance(dfa):
    assert (
        dfa.syntactic_monoid()
        == dfa.residual_automaton().syntactic_monoid()
    )


def test_monoid_nonminimal_automaton(nonminimal_dfa):
    assert nonminimal_dfa.syntactic_monoid() == frozenset({
        (0, 1),
        (1, 1)
    })


def test_monoid_nonminimal_invariance(nonminimal_dfa):
    assert (
        nonminimal_dfa.syntactic_monoid()
        == nonminimal_dfa.minimize().syntactic_monoid()
    )


def test_monoid_renamed_states(dfa):
    renamed = ExtendedDFA(
        states={"X", "Y", "Z"},
        input_symbols={"a", "b"},
        transitions={
            "X": {"a": "Y", "b": "X"},
            "Y": {"a": "Z", "b": "Y"},
            "Z": {"a": "X", "b": "Z"}
        },
        initial_state="X",
        final_states={"X"}
    )

    assert (
        dfa.syntactic_monoid()
        == renamed.syntactic_monoid()
    )


def test_monoid_inaccessible_states():
    automaton = ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "0"},
            "2": {"a": "2"}
        },
        initial_state="0",
        final_states={"0"}
    )

    assert automaton.syntactic_monoid() == frozenset({
        (0, 1),
        (1, 0)
    })


def test_monoid_complement_invariance(dfa):
    assert (
        dfa.syntactic_monoid()
        == dfa.complement().syntactic_monoid()
    )


# ============================================================
# 5. Automates partiels
# ============================================================

def test_monoid_partial_completion_invariance(partial_dfa):
    assert (
        partial_dfa.syntactic_monoid()
        == partial_dfa.complete().syntactic_monoid()
    )


def test_monoid_partial_cardinality(partial_dfa):
    assert len(partial_dfa.syntactic_monoid()) == 3


def test_monoid_partial_exact_result(partial_dfa):
    assert partial_dfa.syntactic_monoid() == frozenset({
        (0, 1, 2),
        (1, 2, 2),
        (2, 2, 2)
    })


def test_monoid_partial_closure(partial_dfa):
    monoid = partial_dfa.syntactic_monoid()

    for f in monoid:
        for g in monoid:
            assert compose(f, g) in monoid


# ============================================================
# 6. Langages particuliers
# ============================================================

def test_monoid_empty_language(dfa):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = set()

    automaton = ExtendedDFA(**parameters)

    assert automaton.syntactic_monoid() == frozenset({
        (0,)
    })


def test_monoid_universal_language(dfa):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = dfa.states

    automaton = ExtendedDFA(**parameters)

    assert automaton.syntactic_monoid() == frozenset({
        (0,)
    })


def test_monoid_epsilon_language():
    automaton = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"},
        allow_partial=True
    )

    assert automaton.syntactic_monoid() == frozenset({
        (0, 1),
        (1, 1)
    })


@pytest.mark.parametrize("accepts_epsilon", [True, False])
def test_monoid_empty_alphabet(accepts_epsilon):
    automaton = ExtendedDFA(
        states={"0"},
        input_symbols=set(),
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"} if accepts_epsilon else set()
    )

    assert automaton.syntactic_monoid() == frozenset({
        (0,)
    })


def test_monoid_even_number_of_letters():
    automaton = ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "0"}
        },
        initial_state="0",
        final_states={"0"}
    )

    assert automaton.syntactic_monoid() == frozenset({
        (0, 1),
        (1, 0)
    })


# ============================================================
# 7. Monoïde complet des transformations
# ============================================================

def test_monoid_full_transformation_minimal(
    full_transformation_dfa
):
    residual = full_transformation_dfa.residual_automaton()

    assert len(residual.states) == 3


def test_monoid_full_transformation_cardinality(
    full_transformation_dfa
):
    monoid = full_transformation_dfa.syntactic_monoid()

    assert len(monoid) == 27


def test_monoid_full_transformation_exact_result(
    full_transformation_dfa
):
    monoid = full_transformation_dfa.syntactic_monoid()

    expected = frozenset(product(range(3), repeat=3))

    assert monoid == expected


def test_monoid_full_transformation_closure(
    full_transformation_dfa
):
    monoid = full_transformation_dfa.syntactic_monoid()

    for f in monoid:
        for g in monoid:
            assert compose(f, g) in monoid


def test_monoid_full_transformation_constant_functions(
    full_transformation_dfa
):
    monoid = full_transformation_dfa.syntactic_monoid()

    assert (0, 0, 0) in monoid
    assert (1, 1, 1) in monoid
    assert (2, 2, 2) in monoid


def test_monoid_not_necessarily_commutative(
    full_transformation_dfa
):
    monoid = full_transformation_dfa.syntactic_monoid()

    assert any(
        compose(f, g) != compose(g, f)
        for f in monoid
        for g in monoid
    )


# ============================================================
# 8. Numérotation des états
# ============================================================

def test_monoid_more_than_ten_states():
    n = 12

    automaton = ExtendedDFA(
        states=set(range(n)),
        input_symbols={"a"},
        transitions={
            i: {"a": (i + 1) % n}
            for i in range(n)
        },
        initial_state=0,
        final_states={0}
    )

    expected = frozenset(
        tuple((i + shift) % n for i in range(n))
        for shift in range(n)
    )

    assert automaton.syntactic_monoid() == expected


# ============================================================
# 9. Immutabilité et reproductibilité
# ============================================================

def test_monoid_immutability(dfa):
    original = dfa.input_parameters

    dfa.syntactic_monoid()

    assert dfa.input_parameters == original


def test_monoid_partial_immutability(partial_dfa):
    original = partial_dfa.input_parameters

    partial_dfa.syntactic_monoid()

    assert partial_dfa.input_parameters == original


def test_monoid_reproducibility(dfa):
    first = dfa.syntactic_monoid()
    second = dfa.syntactic_monoid()

    assert first == second