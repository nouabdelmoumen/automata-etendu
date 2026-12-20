import pytest

from itertools import product

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def dfa():

    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


# Tests du quotient à gauche

def test_left_quotient_type(dfa):

    assert isinstance(
        dfa.left_quotient_word("a"),
        ExtendedDFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", False),
        ("b", True),
        ("ab", False),
        ("bb", False),
    ]
)
def test_left_quotient(dfa, word, expected):

    result = dfa.left_quotient_word("a")

    assert result.accepts(word) == expected


def test_left_quotient_structure(dfa):

    result = dfa.left_quotient_word("a")

    assert result.initial_state == "q1"
    assert result.states == dfa.states
    assert result.transitions == dfa.transitions
    assert result.final_states == dfa.final_states
    assert result.allow_partial == dfa.allow_partial


# Tests du quotient à droite

def test_right_quotient_type(dfa):

    assert isinstance(
        dfa.right_quotient_word("b"),
        ExtendedDFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", True),
        ("b", False),
        ("ab", False),
        ("aa", False),
    ]
)
def test_right_quotient(dfa, word, expected):

    result = dfa.right_quotient_word("b")

    assert result.accepts(word) == expected


def test_right_quotient_structure(dfa):

    result = dfa.right_quotient_word("b")

    assert result.initial_state == dfa.initial_state
    assert result.states == dfa.states
    assert result.transitions == dfa.transitions
    assert result.final_states == {"q1"}
    assert result.allow_partial == dfa.allow_partial


# Tests des cas limites

@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_empty_word(dfa, operation):

    result = getattr(dfa, operation)("")

    assert result.is_equivalent(dfa)
    assert result is not dfa


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_accepted_word(dfa, operation):

    result = getattr(dfa, operation)("ab")

    assert result.accepts("")


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_impossible_word(dfa, operation):

    result = getattr(dfa, operation)("ba")

    assert result.is_empty()


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_unknown_symbol(dfa, operation):

    result = getattr(dfa, operation)("c")

    assert result.is_empty()


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_invalid_word(dfa, operation):

    with pytest.raises(TypeError):

        getattr(dfa, operation)(123)


# Tests des propriétés mathématiques

@pytest.mark.parametrize("prefix", ["", "a", "ab", "b"])
def test_left_quotient_definition(dfa, prefix):

    result = dfa.left_quotient_word(prefix)

    for length in range(5):

        for letters in product("ab", repeat=length):

            word = "".join(letters)

            assert result.accepts(word) == (
                dfa.accepts(prefix + word)
            )


@pytest.mark.parametrize("suffix", ["", "b", "ab", "a"])
def test_right_quotient_definition(dfa, suffix):

    result = dfa.right_quotient_word(suffix)

    for length in range(5):

        for letters in product("ab", repeat=length):

            word = "".join(letters)

            assert result.accepts(word) == (
                dfa.accepts(word + suffix)
            )


# Tests sur les DFA complets

def test_quotient_complete_dfa(dfa):

    complete = dfa.complete()

    assert complete.left_quotient_word("a").is_complete()

    assert complete.right_quotient_word("b").is_complete()


# Tests d'immuabilité

def test_quotient_immutability(dfa):

    before = dfa.input_parameters

    dfa.left_quotient_word("a")
    dfa.right_quotient_word("b")

    assert dfa.input_parameters == before


# Tests d'intégration locale

def test_quotient_minimization(dfa):

    result = dfa.left_quotient_word("a")

    minimal = result.minimize()

    assert minimal.is_equivalent(result)


def test_quotient_language_operations(dfa):

    left = dfa.left_quotient_word("a")
    right = dfa.right_quotient_word("b")

    result = left.concatenation(right)

    assert isinstance(result, ExtendedNFA)
    assert result.accepts("ba")
    assert not result.accepts("ab")