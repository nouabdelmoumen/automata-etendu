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

from automata_extensions.regex.parser import (
    RegexParser,
    RegexParseError,
    parse_regex,
)


# ============================================================
# Tests des mécanismes de lecture
# ============================================================


def test_parser_initialization():

    parser = RegexParser("abc")

    assert parser.expression == "abc"
    assert parser.position == 0


def test_parser_peek():

    parser = RegexParser("abc")

    assert parser._peek() == "a"
    assert parser.position == 0


def test_parser_consume():

    parser = RegexParser("ab")

    assert parser._consume() == "a"
    assert parser.position == 1

    assert parser._consume() == "b"
    assert parser.position == 2


def test_parser_peek_end():

    parser = RegexParser("")

    assert parser._peek() is None


def test_parser_consume_end():

    parser = RegexParser("")

    with pytest.raises(RegexParseError):

        parser._consume()


# ============================================================
# Tests des expressions élémentaires
# ============================================================


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("", Epsilon()),
        ("()", Epsilon()),
        ("∅", Empty()),
        ("a", Symbol("a")),
        ("b", Symbol("b")),
        ("1", Symbol("1")),
    ],
)
def test_parser_elementary(expression, expected):

    assert parse_regex(expression) == expected


# ============================================================
# Tests de l'union
# ============================================================


def test_parser_union():

    assert parse_regex("a|b") == Union(
        Symbol("a"),
        Symbol("b"),
    )


def test_parser_multiple_unions():

    assert parse_regex("a|b|c") == Union(
        Union(Symbol("a"), Symbol("b")),
        Symbol("c"),
    )


def test_parser_union_epsilon():

    assert parse_regex("a|()") == Union(
        Symbol("a"),
        Epsilon(),
    )


def test_parser_union_empty():

    assert parse_regex("a|∅") == Union(
        Symbol("a"),
        Empty(),
    )


# ============================================================
# Tests de la concaténation
# ============================================================


def test_parser_concat():

    assert parse_regex("ab") == Concat(
        Symbol("a"),
        Symbol("b"),
    )


def test_parser_multiple_concat():

    assert parse_regex("abc") == Concat(
        Concat(Symbol("a"), Symbol("b")),
        Symbol("c"),
    )


def test_parser_concat_epsilon():

    assert parse_regex("a()") == Concat(
        Symbol("a"),
        Epsilon(),
    )


def test_parser_concat_empty():

    assert parse_regex("a∅") == Concat(
        Symbol("a"),
        Empty(),
    )


# ============================================================
# Tests de l'étoile
# ============================================================


def test_parser_star():

    assert parse_regex("a*") == Star(
        Symbol("a")
    )


def test_parser_multiple_stars():

    assert parse_regex("a**") == Star(
        Star(Symbol("a"))
    )


def test_parser_star_epsilon():

    assert parse_regex("()*") == Star(
        Epsilon()
    )


def test_parser_star_empty():

    assert parse_regex("∅*") == Star(
        Empty()
    )


# ============================================================
# Tests des priorités
# ============================================================


def test_parser_union_concat_priority():

    assert parse_regex("a|bc") == Union(
        Symbol("a"),
        Concat(Symbol("b"), Symbol("c")),
    )


def test_parser_concat_union_priority():

    assert parse_regex("ab|c") == Union(
        Concat(Symbol("a"), Symbol("b")),
        Symbol("c"),
    )


def test_parser_star_concat_priority():

    assert parse_regex("ab*") == Concat(
        Symbol("a"),
        Star(Symbol("b")),
    )


def test_parser_star_union_priority():

    assert parse_regex("a|b*") == Union(
        Symbol("a"),
        Star(Symbol("b")),
    )


def test_parser_combined_priorities():

    assert parse_regex("ab*|c") == Union(
        Concat(
            Symbol("a"),
            Star(Symbol("b")),
        ),
        Symbol("c"),
    )


# ============================================================
# Tests des parenthèses
# ============================================================


def test_parser_parentheses():

    assert parse_regex("(a)") == Symbol("a")


def test_parser_nested_parentheses():

    assert parse_regex("(((a)))") == Symbol("a")


def test_parser_parenthesized_union():

    assert parse_regex("(a|b)c") == Concat(
        Union(Symbol("a"), Symbol("b")),
        Symbol("c"),
    )


def test_parser_parenthesized_concat():

    assert parse_regex("(ab)*") == Star(
        Concat(Symbol("a"), Symbol("b"))
    )


def test_parser_complex_expression():

    assert parse_regex("(a|b)*c") == Concat(
        Star(
            Union(Symbol("a"), Symbol("b"))
        ),
        Symbol("c"),
    )


# ============================================================
# Tests des alternatives vides
# ============================================================


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("a|", Union(Symbol("a"), Epsilon())),
        ("|a", Union(Epsilon(), Symbol("a"))),
        ("|", Union(Epsilon(), Epsilon())),
    ],
)
def test_parser_empty_alternatives(expression, expected):

    assert parse_regex(expression) == expected


# ============================================================
# Tests des erreurs syntaxiques
# ============================================================


@pytest.mark.parametrize(
    "expression",
    [
        "(",
        ")",
        "(ab",
        "ab)",
        "((a)",
        "*",
        "*a",
        "a|*b",
        "a+",
        "a?",
        "[ab]",
        "a{2}",
        "a b",
        ".",
        "a&b",
    ],
)
def test_parser_invalid_expression(expression):

    with pytest.raises(RegexParseError):

        parse_regex(expression)


@pytest.mark.parametrize(
    "expression",
    [
        None,
        123,
        ["a", "b"],
    ],
)
def test_parser_invalid_type(expression):

    with pytest.raises(TypeError):

        parse_regex(expression)


def test_parser_error_inheritance():

    assert issubclass(
        RegexParseError,
        ValueError,
    )


# ============================================================
# Tests d'intégration avec la sérialisation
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
def test_parser_serialization_equivalence(expression):

    ast = parse_regex(expression)

    serialized = regex_to_string(ast)

    original = NFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    obtained = NFA.from_regex(
        serialized,
        input_symbols={"a", "b"},
    )

    assert original == obtained


# ============================================================
# Tests d'intégration avec la simplification
# ============================================================


def test_parser_simplification():

    from automata_extensions.regex.simplify import simplify

    assert simplify(
        parse_regex("a|a")
    ) == Symbol("a")


def test_parser_star_simplification():

    from automata_extensions.regex.simplify import simplify

    assert simplify(
        parse_regex("a**")
    ) == Star(Symbol("a"))