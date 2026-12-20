import pytest

from automata.fa.nfa import NFA

from automata_extensions.regex.ast import (
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
    regex_to_string,
)

from automata_extensions.regex.simplify import (
    simplify,
    ast_size,
)


# ============================================================
# Tests de la taille de l'AST
# ============================================================


@pytest.mark.parametrize(
    "expression, expected",
    [
        (Empty(), 1),
        (Epsilon(), 1),
        (Symbol("a"), 1),
        (Union(Symbol("a"), Symbol("b")), 3),
        (Concat(Symbol("a"), Symbol("b")), 3),
        (Star(Symbol("a")), 2),
        (
            Star(Union(Symbol("a"), Symbol("b"))),
            4,
        ),
    ],
)
def test_ast_size(expression, expected):

    assert ast_size(expression) == expected


# ============================================================
# Tests de simplification de l'union
# ============================================================


def test_simplify_union_idempotence():

    expression = Union(Symbol("a"), Symbol("a"))

    assert simplify(expression) == Symbol("a")


def test_simplify_union_left_factorization():

    expression = Union(
        Concat(Symbol("a"), Symbol("b")),
        Concat(Symbol("a"), Symbol("c")),
    )

    expected = Concat(
        Symbol("a"),
        Union(Symbol("b"), Symbol("c")),
    )

    assert simplify(expression) == expected


def test_simplify_union_right_factorization():

    expression = Union(
        Concat(Symbol("b"), Symbol("a")),
        Concat(Symbol("c"), Symbol("a")),
    )

    expected = Concat(
        Union(Symbol("b"), Symbol("c")),
        Symbol("a"),
    )

    assert simplify(expression) == expected


@pytest.mark.parametrize(
    "expression",
    [
        Union(Symbol("a"), Star(Symbol("a"))),
        Union(Star(Symbol("a")), Symbol("a")),
        Union(Epsilon(), Star(Symbol("a"))),
        Union(Star(Symbol("a")), Epsilon()),
    ],
)
def test_simplify_union_star(expression):

    assert simplify(expression) == Star(Symbol("a"))


# ============================================================
# Tests de simplification de la concaténation
# ============================================================


def test_simplify_concat_identical_stars():

    expression = Concat(
        Star(Symbol("a")),
        Star(Symbol("a")),
    )

    assert simplify(expression) == Star(Symbol("a"))


def test_simplify_concat_distinct_stars():

    expression = Concat(
        Star(Symbol("a")),
        Star(Symbol("b")),
    )

    assert simplify(expression) == expression


# ============================================================
# Tests de simplification de l'étoile
# ============================================================


@pytest.mark.parametrize(
    "expression",
    [
        Star(Union(Epsilon(), Symbol("a"))),
        Star(Union(Symbol("a"), Epsilon())),
        Star(Star(Symbol("a"))),
    ],
)
def test_simplify_star(expression):

    assert simplify(expression) == Star(Symbol("a"))


# ============================================================
# Tests des simplifications élémentaires
# ============================================================


@pytest.mark.parametrize(
    "expression, expected",
    [
        (Union(Empty(), Symbol("a")), Symbol("a")),
        (Union(Symbol("a"), Empty()), Symbol("a")),
        (Concat(Epsilon(), Symbol("a")), Symbol("a")),
        (Concat(Symbol("a"), Epsilon()), Symbol("a")),
        (Concat(Empty(), Symbol("a")), Empty()),
        (Concat(Symbol("a"), Empty()), Empty()),
        (Star(Empty()), Epsilon()),
        (Star(Epsilon()), Epsilon()),
    ],
)
def test_simplify_elementary(expression, expected):

    assert simplify(expression) == expected


# ============================================================
# Tests de stabilisation et d'immuabilité
# ============================================================


def test_simplify_recursive():

    expression = Union(
        Star(Symbol("a")),
        Concat(
            Star(Symbol("a")),
            Star(Symbol("a")),
        ),
    )

    assert simplify(expression) == Star(Symbol("a"))


def test_simplify_fixed_point():

    expression = Star(
        Union(
            Epsilon(),
            Star(Symbol("a")),
        )
    )

    result = simplify(expression)

    assert simplify(result) == result


def test_simplify_immutability():

    expression = Union(
        Symbol("a"),
        Symbol("a"),
    )

    simplify(expression)

    assert expression == Union(
        Symbol("a"),
        Symbol("a"),
    )


def test_simplify_size_reduction():

    expression = Union(
        Concat(Symbol("a"), Symbol("b")),
        Concat(Symbol("a"), Symbol("c")),
    )

    assert ast_size(simplify(expression)) < ast_size(
        expression
    )


# ============================================================
# Tests d'équivalence des langages
# ============================================================


@pytest.mark.parametrize(
    "expression",
    [
        Union(Symbol("a"), Symbol("a")),

        Union(
            Concat(Symbol("a"), Symbol("b")),
            Concat(Symbol("a"), Symbol("c")),
        ),

        Union(
            Concat(Symbol("b"), Symbol("a")),
            Concat(Symbol("c"), Symbol("a")),
        ),

        Concat(
            Star(Symbol("a")),
            Star(Symbol("a")),
        ),

        Star(
            Union(Epsilon(), Symbol("a"))
        ),

        Union(
            Symbol("a"),
            Star(Symbol("a")),
        ),
    ],
)
def test_simplify_language_equivalence(expression):

    before = NFA.from_regex(
        regex_to_string(expression),
        input_symbols={"a", "b", "c"},
    )

    after = NFA.from_regex(
        regex_to_string(simplify(expression)),
        input_symbols={"a", "b", "c"},
    )

    assert before == after