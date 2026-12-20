import pytest

from dataclasses import FrozenInstanceError

from automata_extensions.regex import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
    union,
    concat,
    star,
    regex_to_string,
)


# Tests de construction des noeuds

@pytest.mark.parametrize(
    "expression",
    [
        Empty(),
        Epsilon(),
        Symbol("a"),
        Union(Symbol("a"), Symbol("b")),
        Concat(Symbol("a"), Symbol("b")),
        Star(Symbol("a")),
    ]
)
def test_regex_inheritance(expression):

    assert isinstance(expression, Regex)


def test_symbol_value():

    assert Symbol("a").value == "a"


def test_union_structure():

    expression = Union(Symbol("a"), Symbol("b"))

    assert expression.left == Symbol("a")
    assert expression.right == Symbol("b")


def test_concat_structure():

    expression = Concat(Symbol("a"), Symbol("b"))

    assert expression.left == Symbol("a")
    assert expression.right == Symbol("b")


def test_star_structure():

    expression = Star(Symbol("a"))

    assert expression.operand == Symbol("a")


# Tests de validation des symboles

@pytest.mark.parametrize("value", ["", "ab", "abc"])
def test_symbol_invalid_length(value):

    with pytest.raises(ValueError):

        Symbol(value)


@pytest.mark.parametrize("value", [123, None, ["a"]])
def test_symbol_invalid_type(value):

    with pytest.raises(TypeError):

        Symbol(value)


# Tests de l'egalite structurelle

def test_regex_structural_equality():

    first = Concat(Symbol("a"), Symbol("b"))
    second = Concat(Symbol("a"), Symbol("b"))

    assert first == second
    assert first is not second


def test_regex_structural_inequality():

    assert Union(Symbol("a"), Symbol("b")) != Union(
        Symbol("b"), Symbol("a")
    )


def test_empty_epsilon_difference():

    assert Empty() != Epsilon()


def test_regex_hash():

    first = Concat(Symbol("a"), Symbol("b"))
    second = Concat(Symbol("a"), Symbol("b"))

    assert len({first, second}) == 1


# Tests d'immuabilite

@pytest.mark.parametrize(
    "expression, attribute, value",
    [
        (Symbol("a"), "value", "b"),
        (
            Union(Symbol("a"), Symbol("b")),
            "left",
            Symbol("c")
        ),
        (
            Concat(Symbol("a"), Symbol("b")),
            "right",
            Symbol("c")
        ),
        (
            Star(Symbol("a")),
            "operand",
            Symbol("b")
        ),
    ]
)
def test_regex_immutability(expression, attribute, value):

    with pytest.raises(FrozenInstanceError):

        setattr(expression, attribute, value)


# Tests de l'union

def test_union_empty_left():

    expression = Symbol("a")

    assert union(Empty(), expression) is expression


def test_union_empty_right():

    expression = Symbol("a")

    assert union(expression, Empty()) is expression


def test_union_empty_both():

    assert union(Empty(), Empty()) == Empty()


def test_union_idempotence():

    expression = Symbol("a")

    assert union(expression, expression) is expression


def test_union_construction():

    assert union(Symbol("a"), Symbol("b")) == Union(
        Symbol("a"), Symbol("b")
    )


# Tests de la concatenation

def test_concat_empty_left():

    assert concat(Empty(), Symbol("a")) == Empty()


def test_concat_empty_right():

    assert concat(Symbol("a"), Empty()) == Empty()


def test_concat_epsilon_left():

    expression = Symbol("a")

    assert concat(Epsilon(), expression) is expression


def test_concat_epsilon_right():

    expression = Symbol("a")

    assert concat(expression, Epsilon()) is expression


def test_concat_epsilon_both():

    assert concat(Epsilon(), Epsilon()) == Epsilon()


def test_concat_empty_epsilon():

    assert concat(Empty(), Epsilon()) == Empty()


def test_concat_construction():

    assert concat(Symbol("a"), Symbol("b")) == Concat(
        Symbol("a"), Symbol("b")
    )


# Tests de l'etoile de Kleene

def test_star_empty():

    assert star(Empty()) == Epsilon()


def test_star_epsilon():

    assert star(Epsilon()) == Epsilon()


def test_star_idempotence():

    expression = Star(Symbol("a"))

    assert star(expression) is expression


def test_star_construction():

    assert star(Symbol("a")) == Star(Symbol("a"))


# Tests de conversion des expressions elementaires

@pytest.mark.parametrize(
    "expression, expected",
    [
        (Empty(), None),
        (Epsilon(), "()"),
        (Symbol("a"), "a"),
        (Union(Symbol("a"), Symbol("b")), "a|b"),
        (Concat(Symbol("a"), Symbol("b")), "ab"),
        (Star(Symbol("a")), "a*"),
    ]
)
def test_regex_to_string(expression, expected):

    assert regex_to_string(expression) == expected


# Tests de priorite et de parentheses

@pytest.mark.parametrize(
    "expression, expected",
    [
        (
            Concat(
                Union(Symbol("a"), Symbol("b")),
                Symbol("c")
            ),
            "(a|b)c"
        ),
        (
            Concat(
                Symbol("a"),
                Union(Symbol("b"), Symbol("c"))
            ),
            "a(b|c)"
        ),
        (
            Union(
                Symbol("a"),
                Concat(Symbol("b"), Symbol("c"))
            ),
            "a|bc"
        ),
        (
            Star(Union(Symbol("a"), Symbol("b"))),
            "(a|b)*"
        ),
        (
            Star(Concat(Symbol("a"), Symbol("b"))),
            "(ab)*"
        ),
        (
            Concat(Star(Symbol("a")), Symbol("b")),
            "a*b"
        ),
        (
            Star(Star(Symbol("a"))),
            "(a*)*"
        ),
        (
            Concat(
                Concat(Symbol("a"), Symbol("b")),
                Symbol("c")
            ),
            "abc"
        ),
        (
            Union(
                Union(Symbol("a"), Symbol("b")),
                Symbol("c")
            ),
            "a|b|c"
        ),
        (
            Concat(
                Star(
                    Union(Symbol("a"), Symbol("b"))
                ),
                Symbol("c")
            ),
            "(a|b)*c"
        ),
    ]
)
def test_regex_precedence(expression, expected):

    assert regex_to_string(expression) == expected


# Tests de composition des operations

def test_regex_operations_composition():

    expression = concat(
        star(union(Symbol("a"), Symbol("b"))),
        Symbol("c")
    )

    assert regex_to_string(expression) == "(a|b)*c"


def test_regex_simplification_composition():

    expression = concat(
        star(Empty()),
        union(Empty(), Symbol("a"))
    )

    assert expression == Symbol("a")
    assert regex_to_string(expression) == "a"


def test_regex_subexpression_sharing():

    expression = Union(Symbol("a"), Symbol("b"))

    result = concat(expression, expression)

    assert result.left is expression
    assert result.right is expression