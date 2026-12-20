import pytest

from itertools import product

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)


@pytest.fixture
def first():

    return ExtendedNFA.from_regex(
        "a", input_symbols={"a", "b"}
    )


@pytest.fixture
def second():

    return ExtendedNFA.from_regex(
        "b", input_symbols={"a", "b"}
    )


@pytest.fixture
def empty():

    return ExtendedNFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states=set(),
    )


@pytest.fixture
def epsilon():

    return ExtendedNFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
    )


@pytest.fixture
def reference_dfa():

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

def equivalent(first, second):

    return first.determinize().is_equivalent(
        second.determinize()
    )

# Tests de l'union

def test_language_union_type(first, second):

    assert isinstance(
        first.union(second), ExtendedNFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", True),
        ("b", True),
        ("ab", False),
        ("ba", False),
        ("aa", False),
    ]
)
def test_language_union(first, second, word, expected):

    assert first.union(second).accepts(word) == expected


def test_language_union_structure(first, second):

    result = first.union(second)

    assert len(result.states) == (
        len(first.states) + len(second.states) + 1
    )

    assert result.transitions[result.initial_state][""] == {
        (0, first.initial_state),
        (1, second.initial_state),
    }


def test_language_union_empty(first, empty):

    assert equivalent(first.union(empty), first)


def test_language_union_idempotence(first):

    assert equivalent(first.union(first), first)


def test_language_union_commutativity(first, second):

    assert equivalent(
        first.union(second),
        second.union(first)
    )


def test_language_union_epsilon(first, epsilon):

    result = first.union(epsilon)

    assert result.accepts("")
    assert result.accepts("a")
    assert not result.accepts("aa")

# Tests de la concaténation

def test_concatenation_type(first, second):

    assert isinstance(
        first.concatenation(second), ExtendedNFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", False),
        ("b", False),
        ("ab", True),
        ("ba", False),
        ("abab", False),
    ]
)
def test_concatenation(first, second, word, expected):

    result = first.concatenation(second)

    assert result.accepts(word) == expected


def test_concatenation_structure(first, second):

    result = first.concatenation(second)

    assert len(result.states) == (
        len(first.states) + len(second.states)
    )

    assert result.initial_state == (
        0, first.initial_state
    )

    assert result.final_states == {
        (1, state) for state in second.final_states
    }


def test_concatenation_not_commutative(first, second):

    assert first.concatenation(second).accepts("ab")
    assert not second.concatenation(first).accepts("ab")


def test_concatenation_associativity(first, second):

    left = first.concatenation(second).concatenation(first)

    right = first.concatenation(
        second.concatenation(first)
    )

    assert equivalent(left, right)


@pytest.mark.parametrize("left", [True, False])
def test_concatenation_epsilon(first, epsilon, left):

    result = (
        epsilon.concatenation(first)
        if left else first.concatenation(epsilon)
    )

    assert equivalent(result, first)


@pytest.mark.parametrize("left", [True, False])
def test_concatenation_empty(first, empty, left):

    result = (
        empty.concatenation(first)
        if left else first.concatenation(empty)
    )

    assert result.is_empty()

# Tests de l'étoile de Kleene

def test_kleene_star_type(first):

    assert isinstance(
        first.kleene_star(), ExtendedNFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", True),
        ("ab", True),
        ("abab", True),
        ("ababab", True),
        ("a", False),
        ("ba", False),
        ("aba", False),
    ]
)
def test_kleene_star(first, second, word, expected):

    result = first.concatenation(second).kleene_star()

    assert result.accepts(word) == expected


def test_kleene_star_structure(first):

    result = first.kleene_star()

    assert len(result.states) == len(first.states) + 1

    assert result.initial_state in result.final_states

    assert result.transitions[result.initial_state][""] == {
        (0, first.initial_state)
    }


def test_kleene_star_empty(empty, epsilon):

    assert equivalent(empty.kleene_star(), epsilon)


def test_kleene_star_epsilon(epsilon):

    assert equivalent(epsilon.kleene_star(), epsilon)


def test_kleene_star_idempotence(first):

    star = first.kleene_star()

    assert equivalent(star.kleene_star(), star)

# Conservation des ε-transitions existantes
'''
Ce test vérifie spécifiquement que nous n'écrasons pas
les anciennes ε-transitions
'''
@pytest.fixture
def epsilon_branch():

    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q0", "q2"},
    )


def test_concatenation_preserves_epsilon(
    epsilon_branch, second
):

    result = epsilon_branch.concatenation(second)

    assert result.transitions[(0, "q0")][""] == {
        (0, "q1"),
        (1, second.initial_state),
    }

    assert result.accepts("b")
    assert result.accepts("ab")


def test_kleene_star_preserves_epsilon(epsilon_branch):

    result = epsilon_branch.kleene_star()

    assert result.transitions[(0, "q0")][""] == {
        (0, "q0"),
        (0, "q1"),
    }

    assert result.accepts("")
    assert result.accepts("aaa")

# Compatibilité DFA/NFA et alphabets différents

@pytest.mark.parametrize("left_dfa", [True, False])
@pytest.mark.parametrize("right_dfa", [True, False])
def test_language_operations_types(
    first, second, left_dfa, right_dfa
):

    left = first.determinize() if left_dfa else first

    right = second.determinize() if right_dfa else second

    union = left.union_nfa(right)
    concat = left.concatenation(right)
    star = left.kleene_star()

    assert isinstance(union, ExtendedNFA)
    assert isinstance(concat, ExtendedNFA)
    assert isinstance(star, ExtendedNFA)

    assert union.accepts("a")
    assert union.accepts("b")
    assert concat.accepts("ab")
    assert star.accepts("aaa")


def test_language_operations_different_alphabets():

    first = ExtendedNFA.from_regex(
        "a", input_symbols={"a"}
    )

    second = ExtendedNFA.from_regex(
        "b", input_symbols={"b"}
    )

    union = first.union(second)
    concat = first.concatenation(second)

    assert union.input_symbols == {"a", "b"}
    assert concat.input_symbols == {"a", "b"}

    assert union.accepts("a")
    assert union.accepts("b")
    assert concat.accepts("ab")


def test_language_operations_native_dfa(first, second):

    native = DFA(**second.determinize().input_parameters)

    assert first.union(native).accepts("b")
    assert first.concatenation(native).accepts("ab")


def test_language_operations_native_nfa(first, second):

    native = NFA(**second.input_parameters)

    assert first.union(native).accepts("b")
    assert first.concatenation(native).accepts("ab")

# Collisions et immuabilité

def test_language_operations_state_collisions(first):

    result = first.concatenation(first)

    assert len(result.states) == 2 * len(first.states)

    assert result.accepts("aa")
    assert not result.accepts("a")


def test_language_operations_initial_collision():

    nfa = ExtendedNFA(
        states={"union_initial", "star_initial"},
        input_symbols={"a"},
        transitions={
            "union_initial": {"a": {"star_initial"}},
            "star_initial": {},
        },
        initial_state="union_initial",
        final_states={"star_initial"},
    )

    assert len(nfa.union(nfa).states) == 5
    assert len(nfa.kleene_star().states) == 3

    assert nfa.union(nfa).accepts("a")
    assert nfa.kleene_star().accepts("aaa")


def test_language_operations_immutability(first, second):

    before_first = first.input_parameters
    before_second = second.input_parameters

    first.union(second)
    first.concatenation(second)
    first.kleene_star()

    assert first.input_parameters == before_first
    assert second.input_parameters == before_second


@pytest.mark.parametrize(
    "operation",
    ["union_nfa", "concatenation"]
)
def test_language_operations_invalid_operand(first, operation):

    with pytest.raises(TypeError):
        getattr(first, operation)("invalid")


def test_language_operations_gnfa(first):

    gnfa = ExtendedGNFA.from_dfa(first.determinize())

    with pytest.raises(TypeError):
        gnfa.kleene_star()

# Comparaison avec automata-lib

@pytest.mark.parametrize(
    "operation, native_operation",
    [
        ("union_nfa", "union_nfa_native"),
        ("concatenation", "concatenation_native"),
    ]
)
def test_language_operations_native_comparison(
    first, second, operation, native_operation
):

    result = getattr(first, operation)(second)

    expected = getattr(first, native_operation)(second)

    assert isinstance(expected, ExtendedNFA)

    assert equivalent(result, expected)


def test_kleene_star_native_comparison(first):

    result = first.kleene_star()
    expected = first.kleene_star_native()

    assert isinstance(expected, ExtendedNFA)

    assert equivalent(result, expected)


def test_language_operations_native_wrappers_dfa(
    first, second
):

    dfa = first.determinize()

    assert dfa.union_nfa_native(second).accepts("b")

    assert dfa.concatenation_native(second).accepts("ab")

    assert dfa.kleene_star_native().accepts("aaa")

# Exemples

def test_language_operations_reference(reference_dfa):

    d = reference_dfa

    u = d.union(d)
    c = d.concatenation(d)
    k = d.kleene_star()

    assert (
        u.accepts_input("a"),
        c.accepts_input("aaaaaa"),
        k.accepts_input(""),
    ) == (False, True, True)

def test_concatenation_reference(first, second):

    assert first.concatenation(second).accepts_input("ab")


def test_kleene_star_reference():

    nfa = ExtendedNFA.from_regex(
        "ab", input_symbols={"a", "b"}
    )

    assert nfa.kleene_star().accepts_input("abab")

# Coexistence des deux unions

def test_language_operations_union_coexistence(reference_dfa):

    d = reference_dfa

    deterministic = d.union(d)

    nondeterministic = d.union_nfa(d)

    assert isinstance(deterministic, ExtendedDFA)

    assert isinstance(nondeterministic, ExtendedNFA)

    assert deterministic.accepts_input("aaa")

    assert deterministic.is_equivalent(
        nondeterministic.determinize()
    )

