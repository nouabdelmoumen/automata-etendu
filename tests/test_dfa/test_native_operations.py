import pytest

from automata.fa.dfa import DFA
from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def first():
    return ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p0"},
        },
        initial_state="p0",
        final_states={"p0"},
    )


@pytest.fixture
def second():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


@pytest.mark.parametrize("minify", [True, False])
def test_complement_native(first, minify):
    result = first.complement_native(minify=minify)

    assert isinstance(result, ExtendedDFA)
    assert result.is_equivalent(first.complement())


@pytest.mark.parametrize(
    "operation",
    ["intersection", "union", "difference"]
)
@pytest.mark.parametrize("minify", [True, False])
def test_binary_native(first, second, operation, minify):

    native_method = getattr(
        first, operation + "_native"
    )

    custom_method = getattr(first, operation)

    native_result = native_method(
        second, minify=minify
    )

    custom_result = custom_method(
        second, minify=minify
    )

    assert isinstance(native_result, ExtendedDFA)
    assert native_result.is_equivalent(custom_result)


@pytest.mark.parametrize(
    "operation",
    ["intersection", "union", "difference"]
)
def test_native_dfa_operand(first, second, operation):

    native_dfa = DFA(**second.input_parameters)

    method = getattr(first, operation + "_native")

    result = method(native_dfa)
    expected = method(second)

    assert isinstance(result, ExtendedDFA)
    assert result.is_equivalent(expected)


def test_native_operations_immutability(first, second):

    first_before = first.input_parameters
    second_before = second.input_parameters

    first.complement_native()
    first.intersection_native(second)
    first.union_native(second)
    first.difference_native(second)

    assert first.input_parameters == first_before
    assert second.input_parameters == second_before


# Opérations sur les DFA partiels
#--------------------------------
@pytest.fixture
def partial():
    return ExtendedDFA(
        states={"s0", "s1"},
        input_symbols={"a"},
        transitions={
            "s0": {"a": "s1"},
            "s1": {},
        },
        initial_state="s0",
        final_states={"s1"},
        allow_partial=True,
    )


@pytest.mark.parametrize(
    "operation",
    ["intersection", "union", "difference"]
)
@pytest.mark.parametrize("minify", [True, False])
def test_native_partial(first, partial, operation, minify):

    native_method = getattr(partial, operation + "_native")
    custom_method = getattr(partial, operation)

    native_result = native_method(first, minify=minify)
    custom_result = custom_method(first, minify=minify)

    assert isinstance(native_result, ExtendedDFA)
    assert native_result.is_equivalent(custom_result)


@pytest.mark.parametrize("minify", [True, False])
def test_complement_native_partial(partial, minify):

    result = partial.complement_native(minify=minify)

    assert isinstance(result, ExtendedDFA)
    assert result.is_complete()
    assert result.is_equivalent(partial.complement())

# Conservation des noms
# ---------------------

@pytest.mark.parametrize(
    "operation",
    ["intersection", "union", "difference"]
)
def test_native_retain_names(first, second, operation):

    method = getattr(first, operation + "_native")

    named = method(
        second, retain_names=True, minify=False
    )

    unnamed = method(
        second, retain_names=False, minify=False
    )

    assert named.initial_state == (
        first.initial_state, second.initial_state
    )

    assert named.is_equivalent(unnamed)


