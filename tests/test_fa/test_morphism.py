from itertools import product

import pytest

from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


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
def nfa():
    return ExtendedNFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"": {"1"}},
            "1": {"a": {"1", "2"}, "b": {"2"}},
            "2": {}
        },
        initial_state="0",
        final_states={"2"}
    )


@pytest.fixture
def identity():
    return {"0": "0", "1": "1", "2": "2"}


@pytest.fixture
def fusion():
    return {"0": "A", "1": "B", "2": "B"}


# ============================================================
# 1. Tests de is_morphism_to()
# ============================================================

def test_morphism_dfa_identity(dfa, identity):
    assert dfa.is_morphism_to(dfa, identity)


def test_morphism_nfa_identity(nfa, identity):
    assert nfa.is_morphism_to(nfa, identity)


def test_morphism_invalid_transition(dfa):
    mapping = {"0": "0", "1": "2", "2": "1"}

    assert not dfa.is_morphism_to(dfa, mapping)


def test_morphism_invalid_initial_state(dfa):
    mapping = {"0": "1", "1": "2", "2": "0"}

    assert not dfa.is_morphism_to(dfa, mapping)


def test_morphism_incomplete_mapping(dfa):
    mapping = {"0": "0", "1": "1"}

    assert not dfa.is_morphism_to(dfa, mapping)


def test_morphism_extra_state(dfa):
    mapping = {
        "0": "0", "1": "1", "2": "2", "3": "0"
    }

    assert not dfa.is_morphism_to(dfa, mapping)


def test_morphism_unknown_target_state(dfa):
    mapping = {"0": "0", "1": "1", "2": "X"}

    assert not dfa.is_morphism_to(dfa, mapping)


def test_morphism_invalid_final_states(dfa, identity):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = {"1"}

    other = ExtendedDFA(**parameters)

    assert not dfa.is_morphism_to(other, identity)


def test_morphism_additional_final_states(dfa, identity):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = {"0", "1"}

    other = ExtendedDFA(**parameters)

    assert dfa.is_morphism_to(other, identity)


def test_morphism_renamed_states(dfa):
    other = ExtendedDFA(
        states={"A", "B", "C"},
        input_symbols={"a", "b"},
        transitions={
            "A": {"a": "B", "b": "A"},
            "B": {"a": "C", "b": "B"},
            "C": {"a": "A", "b": "C"}
        },
        initial_state="A",
        final_states={"A"}
    )

    mapping = {"0": "A", "1": "B", "2": "C"}

    assert dfa.is_morphism_to(other, mapping)


def test_morphism_incompatible_alphabet(dfa, identity):
    other = ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "2"},
            "2": {"a": "0"}
        },
        initial_state="0",
        final_states={"0"}
    )

    assert not dfa.is_morphism_to(other, identity)


def test_morphism_dfa_to_nfa(dfa, identity):
    other = dfa.project({})

    assert dfa.is_morphism_to(other, identity)


def test_morphism_nfa_to_dfa(nfa, dfa, identity):
    assert not nfa.is_morphism_to(dfa, identity)


def test_morphism_missing_epsilon_transition(nfa, identity):
    other = ExtendedNFA(
        states=nfa.states,
        input_symbols=nfa.input_symbols,
        transitions={
            "0": {},
            "1": {"a": {"1", "2"}, "b": {"2"}},
            "2": {}
        },
        initial_state=nfa.initial_state,
        final_states=nfa.final_states
    )

    assert not nfa.is_morphism_to(other, identity)


def test_morphism_missing_nfa_target(nfa, identity):
    other = ExtendedNFA(
        states=nfa.states,
        input_symbols=nfa.input_symbols,
        transitions={
            "0": {"": {"1"}},
            "1": {"a": {"1"}, "b": {"2"}},
            "2": {}
        },
        initial_state=nfa.initial_state,
        final_states=nfa.final_states
    )

    assert not nfa.is_morphism_to(other, identity)


@pytest.mark.parametrize("other", [None, 42, "automate"])
def test_morphism_invalid_automaton(dfa, identity, other):
    with pytest.raises(TypeError):
        dfa.is_morphism_to(other, identity)


# ============================================================
# 2. Tests de project()
# ============================================================

def test_project_return_type(dfa):
    assert isinstance(dfa.project({}), ExtendedNFA)


def test_project_identity(dfa):
    result = dfa.project({})

    assert result.determinize() == dfa


def test_project_alphabet(dfa):
    result = dfa.project({"a": "x", "b": None})

    assert result.input_symbols == frozenset({"x"})


def test_project_states(dfa):
    result = dfa.project({"a": "x"})

    assert result.states == dfa.states
    assert result.initial_state == dfa.initial_state
    assert result.final_states == dfa.final_states


def test_project_renamed_transition(dfa):
    result = dfa.project({"a": "x"})

    assert result.transitions["0"]["x"] == frozenset({"1"})


def test_project_erased_transition(dfa):
    result = dfa.project({"b": None})

    assert result.transitions["0"][""] == frozenset({"0"})


def test_project_unmapped_symbol(dfa):
    result = dfa.project({"a": "x"})

    assert "b" in result.input_symbols
    assert result.transitions["0"]["b"] == frozenset({"0"})


@pytest.mark.parametrize(
    "word,expected",
    [
        ("", True),
        ("x", False),
        ("xx", False),
        ("xxx", True),
        ("xxxx", False),
        ("xxxxxx", True),
        ("a", False),
        ("b", False)
    ]
)
def test_project_language(dfa, word, expected):
    result = dfa.project({"a": "x", "b": None})

    assert result.accepts_input(word) == expected


def test_project_symbol_collision(dfa):
    result = dfa.project({"a": "x", "b": "x"})

    assert result.input_symbols == frozenset({"x"})
    assert result.transitions["0"]["x"] == frozenset({"0", "1"})


def test_project_all_symbols_erased(dfa):
    result = dfa.project({"a": None, "b": None})

    assert result.input_symbols == frozenset()
    assert result.accepts_input("")
    assert not result.accepts_input("a")


def test_project_preserves_epsilon(nfa):
    result = nfa.project({"a": "x"})

    assert result.transitions["0"][""] == frozenset({"1"})


def test_project_nfa_collision(nfa):
    result = nfa.project({"a": "x", "b": "x"})

    assert result.transitions["1"]["x"] == frozenset({"1", "2"})


def test_project_nfa_erasure(nfa):
    result = nfa.project({"a": None, "b": None})

    assert result.accepts_input("")


def test_project_unknown_symbol(dfa):
    with pytest.raises(ValueError):
        dfa.project({"z": "x"})


@pytest.mark.parametrize("image", ["", "xy", 42, True, []])
def test_project_invalid_image(dfa, image):
    with pytest.raises(ValueError):
        dfa.project({"a": image})


# ============================================================
# 3. Tests de quotient_by()
# ============================================================

def test_quotient_return_type(dfa, fusion):
    assert isinstance(dfa.quotient_by(fusion), ExtendedNFA)


def test_quotient_identity(dfa, identity):
    result = dfa.quotient_by(identity)

    assert result.determinize() == dfa


def test_quotient_states(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert result.states == frozenset({"A", "B"})


def test_quotient_initial_state(dfa, fusion):
    assert dfa.quotient_by(fusion).initial_state == "A"


def test_quotient_final_states(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert result.final_states == frozenset({"A"})


def test_quotient_alphabet(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert result.input_symbols == dfa.input_symbols


def test_quotient_transitions(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert result.transitions["A"]["a"] == frozenset({"B"})
    assert result.transitions["A"]["b"] == frozenset({"A"})
    assert result.transitions["B"]["a"] == frozenset({"A", "B"})
    assert result.transitions["B"]["b"] == frozenset({"B"})


def test_quotient_language_enlargement(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert not dfa.accepts_input("aa")
    assert result.accepts_input("aa")


def test_quotient_all_states_merged(dfa):
    result = dfa.quotient_by({
        "0": "X", "1": "X", "2": "X"
    })

    assert result.states == frozenset({"X"})
    assert result.initial_state == "X"
    assert result.final_states == frozenset({"X"})
    assert result.transitions["X"]["a"] == frozenset({"X"})
    assert result.transitions["X"]["b"] == frozenset({"X"})


def test_quotient_nfa_epsilon(nfa, fusion):
    result = nfa.quotient_by(fusion)

    assert result.transitions["A"][""] == frozenset({"B"})


def test_quotient_nfa_final_states(nfa, fusion):
    result = nfa.quotient_by(fusion)

    assert result.final_states == frozenset({"B"})


def test_quotient_nfa_transitions(nfa, fusion):
    result = nfa.quotient_by(fusion)

    assert result.transitions["B"]["a"] == frozenset({"B"})
    assert result.transitions["B"]["b"] == frozenset({"B"})


def test_quotient_incomplete_mapping(dfa):
    with pytest.raises(ValueError):
        dfa.quotient_by({"0": "A", "1": "B"})


def test_quotient_extra_state(dfa):
    with pytest.raises(ValueError):
        dfa.quotient_by({
            "0": "A", "1": "B", "2": "B", "3": "C"
        })


def test_quotient_unhashable_image(dfa):
    with pytest.raises(TypeError):
        dfa.quotient_by({
            "0": [], "1": "B", "2": "B"
        })


# ============================================================
# 4. Propriétés mathématiques et intégration
# ============================================================

def test_quotient_induces_morphism_dfa(dfa, fusion):
    result = dfa.quotient_by(fusion)

    assert dfa.is_morphism_to(result, fusion)


def test_quotient_induces_morphism_nfa(nfa, fusion):
    result = nfa.quotient_by(fusion)

    assert nfa.is_morphism_to(result, fusion)


@pytest.mark.parametrize("length", range(6))
def test_quotient_language_inclusion(dfa, fusion, length):
    result = dfa.quotient_by(fusion)

    for symbols in product("ab", repeat=length):
        word = "".join(symbols)

        if dfa.accepts_input(word):
            assert result.accepts_input(word)


@pytest.mark.parametrize("length", range(6))
def test_project_language_preservation(dfa, length):
    result = dfa.project({"a": "x", "b": None})

    for symbols in product("ab", repeat=length):
        word = "".join(symbols)

        if dfa.accepts_input(word):
            projected = word.replace("a", "x").replace("b", "")

            assert result.accepts_input(projected)


# ============================================================
# 5. Immutabilité
# ============================================================

def test_project_immutability(dfa):
    original = dfa.input_parameters
    mapping = {"a": "x", "b": None}

    dfa.project(mapping)

    assert dfa.input_parameters == original
    assert mapping == {"a": "x", "b": None}


def test_quotient_immutability(dfa, fusion):
    original = dfa.input_parameters
    mapping = fusion.copy()

    dfa.quotient_by(fusion)

    assert dfa.input_parameters == original
    assert fusion == mapping


def test_morphism_immutability(dfa, identity):
    original = dfa.input_parameters
    mapping = identity.copy()

    dfa.is_morphism_to(dfa, identity)

    assert dfa.input_parameters == original
    assert identity == mapping