import pytest

from automata_extensions.fa import ExtendedNFA

from automata_extensions.regex.ast import Empty


# ============================================================
# Tests de conversion aller-retour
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
@pytest.mark.parametrize(
    "method",
    [
        "to_regex",
        "to_regex_arden",
        "to_regex_optimum",
        "to_regex_arden_optimum",
        "to_regex_native",
    ],
)
def test_regex_roundtrip(expression, method):

    original = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    deterministic = (
        original
        .remove_epsilon_transitions()
        .determinize()
        .minimize()
    )

    obtained_regex = getattr(
        deterministic,
        method,
    )()

    if method == "to_regex_native":

        obtained = ExtendedNFA.from_regex_native(
            obtained_regex,
            input_symbols=original.input_symbols,
        )

    else:

        obtained = ExtendedNFA.from_regex(
            obtained_regex,
            input_symbols=original.input_symbols,
        )

    assert obtained == original


# ============================================================
# Tests des langages particuliers
# ============================================================


@pytest.mark.parametrize(
    "method",
    [
        "to_regex",
        "to_regex_arden",
        "to_regex_optimum",
        "to_regex_arden_optimum",
    ],
)
def test_regex_roundtrip_empty(method):

    original = ExtendedNFA.from_regex_ast(
        Empty(),
        input_symbols={"a", "b"},
    )

    deterministic = original.determinize().minimize()

    obtained_regex = getattr(
        deterministic,
        method,
    )()

    assert obtained_regex is None

    obtained = ExtendedNFA.from_regex_ast(
        Empty(),
        input_symbols=original.input_symbols,
    )

    assert obtained == original


@pytest.mark.parametrize(
    "method",
    [
        "to_regex",
        "to_regex_arden",
        "to_regex_optimum",
        "to_regex_arden_optimum",
    ],
)
def test_regex_roundtrip_epsilon(method):

    original = ExtendedNFA.from_regex(
        "()",
        input_symbols={"a", "b"},
    )

    deterministic = original.determinize().minimize()

    obtained_regex = getattr(
        deterministic,
        method,
    )()

    obtained = ExtendedNFA.from_regex(
        obtained_regex,
        input_symbols=original.input_symbols,
    )

    assert obtained == original