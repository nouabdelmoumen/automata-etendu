import pytest

from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedNFA

from automata_extensions.regex.ast import (
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
)

from automata_extensions.regex.parser import (
    RegexParseError,
    parse_regex,
)

from automata_extensions.fa.nfa_mixins.thompson import (
    _ThompsonBuilder,
    ThompsonMixin,
)


# ============================================================
# Tests du constructeur de fragments
# ============================================================


def test_thompson_builder_initialization():

    builder = _ThompsonBuilder()

    assert builder.states == set()
    assert builder.transitions == {}
    assert builder.symbols == set()
    assert builder.counter == 0


def test_thompson_new_state():

    builder = _ThompsonBuilder()

    assert builder._new_state() == 0
    assert builder._new_state() == 1

    assert builder.states == {0, 1}
    assert builder.counter == 2

    assert builder.transitions == {
        0: {},
        1: {},
    }


def test_thompson_add_transition():

    builder = _ThompsonBuilder()

    source = builder._new_state()
    target = builder._new_state()

    builder._add_transition(source, "a", target)

    assert builder.transitions[source]["a"] == {target}
    assert builder.symbols == {"a"}


def test_thompson_add_epsilon_transition():

    builder = _ThompsonBuilder()

    source = builder._new_state()
    target = builder._new_state()

    builder._add_transition(source, "", target)

    assert builder.transitions[source][""] == {target}
    assert builder.symbols == set()


def test_thompson_multiple_targets():

    builder = _ThompsonBuilder()

    source = builder._new_state()
    target1 = builder._new_state()
    target2 = builder._new_state()

    builder._add_transition(source, "a", target1)
    builder._add_transition(source, "a", target2)

    assert builder.transitions[source]["a"] == {
        target1,
        target2,
    }


def test_thompson_duplicate_transition():

    builder = _ThompsonBuilder()

    source = builder._new_state()
    target = builder._new_state()

    builder._add_transition(source, "a", target)
    builder._add_transition(source, "a", target)

    assert builder.transitions[source]["a"] == {target}


# ============================================================
# Tests des expressions élémentaires
# ============================================================


def test_thompson_empty():

    automaton = ExtendedNFA.from_regex_ast(Empty())

    assert len(automaton.states) == 2
    assert len(automaton.final_states) == 1
    assert list(automaton.iter_transitions()) == []

    assert automaton.is_empty()


def test_thompson_epsilon():

    automaton = ExtendedNFA.from_regex_ast(Epsilon())

    assert len(automaton.states) == 2
    assert len(automaton.final_states) == 1

    assert automaton.accepts_input("")
    assert automaton.input_symbols == set()


def test_thompson_symbol():

    automaton = ExtendedNFA.from_regex_ast(Symbol("a"))

    assert len(automaton.states) == 2
    assert automaton.input_symbols == {"a"}

    assert automaton.accepts_input("a")
    assert not automaton.accepts_input("")
    assert not automaton.accepts_input("aa")


# ============================================================
# Tests de l'union
# ============================================================


def test_thompson_union_structure():

    expression = Union(Symbol("a"), Symbol("b"))

    automaton = ExtendedNFA.from_regex_ast(expression)

    assert len(automaton.states) == 6
    assert len(automaton.final_states) == 1

    assert len(list(automaton.iter_transitions())) == 6


def test_thompson_union_language():

    automaton = ExtendedNFA.from_regex("a|b")

    assert automaton.accepts_input("a")
    assert automaton.accepts_input("b")

    assert not automaton.accepts_input("")
    assert not automaton.accepts_input("ab")


def test_thompson_union_empty():

    automaton = ExtendedNFA.from_regex("a|∅")

    assert automaton.accepts_input("a")
    assert not automaton.accepts_input("")


def test_thompson_union_epsilon():

    automaton = ExtendedNFA.from_regex("a|()")

    assert automaton.accepts_input("a")
    assert automaton.accepts_input("")


# ============================================================
# Tests de la concaténation
# ============================================================


def test_thompson_concat_structure():

    expression = Concat(Symbol("a"), Symbol("b"))

    automaton = ExtendedNFA.from_regex_ast(expression)

    assert len(automaton.states) == 4
    assert len(automaton.final_states) == 1

    assert len(list(automaton.iter_transitions())) == 3


def test_thompson_concat_language():

    automaton = ExtendedNFA.from_regex("ab")

    assert automaton.accepts_input("ab")

    assert not automaton.accepts_input("a")
    assert not automaton.accepts_input("b")
    assert not automaton.accepts_input("ba")


def test_thompson_concat_empty():

    automaton = ExtendedNFA.from_regex("a∅")

    assert automaton.is_empty()


def test_thompson_concat_epsilon():

    automaton = ExtendedNFA.from_regex("a()")

    assert automaton.accepts_input("a")
    assert not automaton.accepts_input("")


# ============================================================
# Tests de l'étoile de Kleene
# ============================================================


def test_thompson_star_structure():

    expression = Star(Symbol("a"))

    automaton = ExtendedNFA.from_regex_ast(expression)

    assert len(automaton.states) == 4
    assert len(automaton.final_states) == 1

    assert len(list(automaton.iter_transitions())) == 5


def test_thompson_star_language():

    automaton = ExtendedNFA.from_regex("a*")

    assert automaton.accepts_input("")
    assert automaton.accepts_input("a")
    assert automaton.accepts_input("aaaa")


def test_thompson_star_empty():

    automaton = ExtendedNFA.from_regex(
        "∅*",
        input_symbols={"a"},
    )

    assert automaton.accepts_input("")
    assert not automaton.accepts_input("a")


def test_thompson_star_epsilon():

    automaton = ExtendedNFA.from_regex(
        "()*",
        input_symbols={"a"},
    )

    assert automaton.accepts_input("")
    assert not automaton.accepts_input("a")


# ============================================================
# Tests de l'alphabet
# ============================================================


def test_thompson_inferred_alphabet():

    automaton = ExtendedNFA.from_regex("(a|b)*c")

    assert automaton.input_symbols == {"a", "b", "c"}


def test_thompson_explicit_alphabet():

    automaton = ExtendedNFA.from_regex(
        "a",
        input_symbols={"a", "b"},
    )

    assert automaton.input_symbols == {"a", "b"}
    assert not automaton.accepts_input("b")


def test_thompson_missing_symbol():

    with pytest.raises(ValueError):

        ExtendedNFA.from_regex(
            "ab",
            input_symbols={"a"},
        )


def test_thompson_invalid_epsilon_alphabet():

    with pytest.raises(ValueError):

        ExtendedNFA.from_regex(
            "a",
            input_symbols={"a", ""},
        )


def test_thompson_empty_alphabet():

    automaton = ExtendedNFA.from_regex(
        "()",
        input_symbols=set(),
    )

    assert automaton.input_symbols == set()
    assert automaton.accepts_input("")


def test_thompson_alphabet_immutability():

    alphabet = {"a", "b"}

    ExtendedNFA.from_regex(
        "a",
        input_symbols=alphabet,
    )

    assert alphabet == {"a", "b"}


# ============================================================
# Tests des erreurs
# ============================================================


@pytest.mark.parametrize(
    "expression",
    ["(", ")", "a+", "a?", "*a", "(ab"],
)
def test_thompson_invalid_regex(expression):

    with pytest.raises(RegexParseError):

        ExtendedNFA.from_regex(expression)


@pytest.mark.parametrize(
    "expression",
    [None, 123, ["a", "b"]],
)
def test_thompson_invalid_regex_type(expression):

    with pytest.raises(TypeError):

        ExtendedNFA.from_regex(expression)


def test_thompson_invalid_ast():

    with pytest.raises(TypeError):

        ExtendedNFA.from_regex_ast("a")


# ============================================================
# Tests du type et de l'immuabilité
# ============================================================


def test_thompson_return_type():

    automaton = ExtendedNFA.from_regex("a")

    assert isinstance(automaton, ExtendedNFA)
    assert isinstance(automaton, NFA)
    assert isinstance(automaton, ThompsonMixin)


def test_thompson_ast_immutability():

    expression = parse_regex("(a|b)*")

    ExtendedNFA.from_regex_ast(expression)

    assert expression == Star(
        Union(Symbol("a"), Symbol("b"))
    )


def test_thompson_independent_constructions():

    first = ExtendedNFA.from_regex("a")
    second = ExtendedNFA.from_regex("b")

    assert first.states == second.states

    assert first.accepts_input("a")
    assert not first.accepts_input("b")

    assert second.accepts_input("b")
    assert not second.accepts_input("a")


def test_thompson_shared_ast():

    symbol = Symbol("a")

    expression = Concat(symbol, symbol)

    automaton = ExtendedNFA.from_regex_ast(expression)

    assert len(automaton.states) == 4

    assert automaton.accepts_input("aa")
    assert not automaton.accepts_input("a")


# ============================================================
# Tests de la méthode native
# ============================================================


def test_thompson_native_return_type():

    automaton = ExtendedNFA.from_regex_native("a")

    assert isinstance(automaton, ExtendedNFA)


def test_thompson_native_plus():

    automaton = ExtendedNFA.from_regex_native("a+")

    assert automaton.accepts_input("a")
    assert automaton.accepts_input("aaa")
    assert not automaton.accepts_input("")


def test_thompson_native_optional():

    automaton = ExtendedNFA.from_regex_native("a?")

    assert automaton.accepts_input("")
    assert automaton.accepts_input("a")
    assert not automaton.accepts_input("aa")


# ============================================================
# Tests d'équivalence avec automata-lib
# ============================================================


@pytest.mark.parametrize(
    "expression",
    [
        "a",
        "ab",
        "a|b",
        "a*",
        "b*",
        "(a|b)*",
        "(a|b)*abb",
        "(ab|ba)*",
        "a*b*",
        "(a|())b",
        "(ab)*|ba",
        "a(a|b)*",
        "(a|b)*a",
        "a(b|a*)",
        "(a*b*)*",
        "()",
        "",
    ],
)
def test_thompson_native_equivalence(expression):

    automaton = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    native = NFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    assert automaton == native


# ============================================================
# Tests de l'exemple du professeur
# ============================================================


def test_thompson_reference_example():

    automaton = ExtendedNFA.from_regex(
        "(a|b)*a",
        input_symbols={"a", "b"},
    )

    assert automaton.accepts_input("aba")


# ============================================================
# Tests d'intégration locale
# ============================================================


def test_thompson_determinization():

    automaton = ExtendedNFA.from_regex("(a|b)*abb")

    deterministic = automaton.determinize()

    assert deterministic.accepts_input("aabb")
    assert not deterministic.accepts_input("aba")


def test_thompson_epsilon_elimination():

    automaton = ExtendedNFA.from_regex("(a|b)*abb")

    obtained = automaton.remove_epsilon_transitions()

    assert obtained == automaton

    assert all(
        symbol != ""
        for _, _, symbol in obtained.iter_transitions()
    )


def test_thompson_minimization():

    automaton = ExtendedNFA.from_regex("(a|b)*abb")

    minimized = automaton.determinize().minimize()

    assert len(minimized.states) == 4
    assert minimized.accepts_input("abb")
    assert not minimized.accepts_input("aba")


def test_thompson_shortest_words():

    automaton = ExtendedNFA.from_regex(
        "(a|b)*(ab|ba)(a|b)*"
    )

    assert automaton.shortest_words() == ["ab", "ba"]


def test_thompson_union_operation():

    first = ExtendedNFA.from_regex("a")
    second = ExtendedNFA.from_regex("b")

    obtained = first.union(second)

    expected = ExtendedNFA.from_regex("a|b")

    assert obtained == expected


def test_thompson_concatenation_operation():

    first = ExtendedNFA.from_regex("a")
    second = ExtendedNFA.from_regex("b")

    obtained = first.concatenation(second)

    expected = ExtendedNFA.from_regex("ab")

    assert obtained == expected


def test_thompson_star_operation():

    automaton = ExtendedNFA.from_regex("ab")

    obtained = automaton.kleene_star()

    expected = ExtendedNFA.from_regex("(ab)*")

    assert obtained == expected