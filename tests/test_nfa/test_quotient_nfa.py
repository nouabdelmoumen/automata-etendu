import pytest

from itertools import product

from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def nfa():

    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b", "c"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {"b": {"q3"}},
            "q2": {"c": {"q3"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )


@pytest.fixture
def epsilon_nfa():

    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {"": {"q3"}},
            "q3": {"b": {"q4"}},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q4"},
    )


# Tests du quotient à gauche

def test_left_quotient_type(nfa):

    assert isinstance(
        nfa.left_quotient_word("a"),
        ExtendedNFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", False),
        ("b", True),
        ("c", True),
        ("bc", False),
        ("ab", False),
    ]
)
def test_left_quotient(nfa, word, expected):

    result = nfa.left_quotient_word("a")

    assert result.accepts(word) == expected


def test_left_quotient_structure(nfa):

    result = nfa.left_quotient_word("a")

    assert len(result.states) == len(nfa.states) + 1

    assert result.final_states == nfa.final_states

    assert result.transitions[result.initial_state][""] == {
        "q1", "q2"
    }


# Tests du quotient à droite

def test_right_quotient_type(nfa):

    assert isinstance(
        nfa.right_quotient_word("b"),
        ExtendedNFA
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("", False),
        ("a", True),
        ("b", False),
        ("c", False),
        ("ab", False),
    ]
)
def test_right_quotient(nfa, word, expected):

    result = nfa.right_quotient_word("b")

    assert result.accepts(word) == expected


def test_right_quotient_structure(nfa):

    result = nfa.right_quotient_word("b")

    assert result.states == nfa.states
    assert result.initial_state == nfa.initial_state
    assert result.transitions == nfa.transitions
    assert result.final_states == {"q1"}


# Tests des epsilon-transitions

def test_left_quotient_epsilon_transitions(epsilon_nfa):

    result = epsilon_nfa.left_quotient_word("a")

    assert result.transitions[result.initial_state][""] == {
        "q2", "q3"
    }

    assert result.accepts("b")
    assert not result.accepts("ab")


def test_right_quotient_epsilon_transitions(epsilon_nfa):

    result = epsilon_nfa.right_quotient_word("b")

    assert result.final_states == {"q2", "q3"}

    assert result.accepts("a")
    assert not result.accepts("ab")


def test_right_quotient_reverse_epsilon_closure(epsilon_nfa):

    result = epsilon_nfa.right_quotient_word("ab")

    assert result.final_states == {"q0", "q1"}

    assert result.accepts("")


def test_quotient_epsilon_cycle():

    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q0"}, "a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.left_quotient_word("a").accepts("")

    assert nfa.right_quotient_word("a").final_states == {
        "q0", "q1"
    }


# Tests des cas limites

@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_empty_word(nfa, operation):

    result = getattr(nfa, operation)("")

    assert result.determinize().is_equivalent(
        nfa.determinize()
    )

    assert result is not nfa


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_accepted_word(nfa, operation):

    assert getattr(nfa, operation)("ab").accepts("")


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_impossible_word(nfa, operation):

    assert getattr(nfa, operation)("ba").is_empty()


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_unknown_symbol(nfa, operation):

    assert getattr(nfa, operation)("d").is_empty()


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_invalid_word(nfa, operation):

    with pytest.raises(TypeError):

        getattr(nfa, operation)(123)


def test_quotient_initial_collision():

    nfa = ExtendedNFA(
        states={"quotient_initial", "quotient_initial_1"},
        input_symbols={"a"},
        transitions={
            "quotient_initial": {
                "a": {"quotient_initial_1"}
            },
            "quotient_initial_1": {},
        },
        initial_state="quotient_initial",
        final_states={"quotient_initial_1"},
    )

    result = nfa.left_quotient_word("a")

    assert result.initial_state == "quotient_initial_2"
    assert result.accepts("")


# Tests des propriétés mathématiques

@pytest.mark.parametrize("prefix", ["", "a", "ab", "b"])
def test_left_quotient_definition(nfa, prefix):

    result = nfa.left_quotient_word(prefix)

    for length in range(5):

        for letters in product("abc", repeat=length):

            word = "".join(letters)

            assert result.accepts(word) == (
                nfa.accepts(prefix + word)
            )


@pytest.mark.parametrize("suffix", ["", "b", "c", "ab"])
def test_right_quotient_definition(nfa, suffix):

    result = nfa.right_quotient_word(suffix)

    for length in range(5):

        for letters in product("abc", repeat=length):

            word = "".join(letters)

            assert result.accepts(word) == (
                nfa.accepts(word + suffix)
            )


# Tests d'immuabilité

def test_quotient_immutability(nfa):

    before = nfa.input_parameters

    nfa.left_quotient_word("a")
    nfa.right_quotient_word("b")

    assert nfa.input_parameters == before


# Tests de comparaison avec automata-lib

@pytest.mark.parametrize(
    "operation, native_operation, word",
    [
        ("left_quotient_word", "left_quotient", "a"),
        ("right_quotient_word", "right_quotient", "b"),
    ]
)
def test_quotient_native_comparison(
    nfa, operation, native_operation, word
):

    native = NFA(**nfa.input_parameters)

    operand = NFA.from_regex(
        word,
        input_symbols=nfa.input_symbols
    )

    expected = getattr(native, native_operation)(operand)

    result = getattr(nfa, operation)(word)

    expected = ExtendedNFA(**expected.input_parameters)

    assert result.determinize().is_equivalent(
        expected.determinize()
    )


# Tests d'intégration locale

@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_determinization(nfa, operation):

    first = getattr(nfa, operation)("a").determinize()

    second = getattr(
        nfa.determinize(), operation
    )("a")

    assert first.is_equivalent(second)


@pytest.mark.parametrize(
    "operation",
    ["left_quotient_word", "right_quotient_word"]
)
def test_quotient_epsilon_elimination(epsilon_nfa, operation):

    first = getattr(
        epsilon_nfa, operation
    )("a").determinize()

    without_epsilon = (
        epsilon_nfa.remove_epsilon_transitions()
    )

    second = getattr(
        without_epsilon, operation
    )("a").determinize()

    assert first.is_equivalent(second)