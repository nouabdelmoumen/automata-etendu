import pytest

from automata_extensions.fa.dfa import ExtendedDFA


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
def partial_dfa():
    return ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1"},
            "1": {}
        },
        initial_state="0",
        final_states={"1"},
        allow_partial=True
    )


@pytest.fixture
def nonminimal_dfa():
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "2"},
            "1": {"a": "1", "b": "1"},
            "2": {"a": "2", "b": "2"}
        },
        initial_state="0",
        final_states={"1", "2"}
    )


# ============================================================
# 1. Structure de l'automate résiduel
# ============================================================

def test_residual_return_type(dfa):
    result = dfa.residual_automaton()

    assert isinstance(result, ExtendedDFA)


def test_residual_states(dfa):
    result = dfa.residual_automaton()

    assert result.states == frozenset({"q0", "q1", "q2"})


def test_residual_initial_state(dfa):
    result = dfa.residual_automaton()

    assert result.initial_state == "q0"


def test_residual_final_states(dfa):
    result = dfa.residual_automaton()

    assert result.final_states == frozenset({"q0"})


def test_residual_alphabet(dfa):
    result = dfa.residual_automaton()

    assert result.input_symbols == dfa.input_symbols


def test_residual_transitions(dfa):
    result = dfa.residual_automaton()

    assert result.transitions == {
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q2", "b": "q1"},
        "q2": {"a": "q0", "b": "q2"}
    }


def test_residual_complete(dfa):
    assert dfa.residual_automaton().is_complete()


def test_residual_minimal(dfa):
    assert dfa.residual_automaton().is_minimal()


def test_residual_accessible(dfa):
    assert dfa.residual_automaton().is_accessible()


# ============================================================
# 2. Conservation du langage
# ============================================================

def test_residual_language_equivalence(dfa):
    result = dfa.residual_automaton()

    assert result == dfa


@pytest.mark.parametrize(
    "word,expected",
    [
        ("", True),
        ("a", False),
        ("aa", False),
        ("aaa", True),
        ("aaaa", False),
        ("aaaaaa", True),
        ("b", True),
        ("bbbb", True),
        ("aba", False),
        ("ababa", True),
        ("baaab", True),
        ("aab", False),
        ("x", False)
    ]
)
def test_residual_acceptance(dfa, word, expected):
    result = dfa.residual_automaton()

    assert result.accepts_input(word) == expected


# ============================================================
# 3. Automates non minimaux
# ============================================================

def test_residual_merges_equivalent_states(nonminimal_dfa):
    result = nonminimal_dfa.residual_automaton()

    assert len(result.states) == 2


def test_residual_nonminimal_equivalence(nonminimal_dfa):
    result = nonminimal_dfa.residual_automaton()

    assert result == nonminimal_dfa


def test_residual_nonminimal_transitions(nonminimal_dfa):
    result = nonminimal_dfa.residual_automaton()

    assert result.transitions == {
        "q0": {"a": "q1", "b": "q1"},
        "q1": {"a": "q1", "b": "q1"}
    }


def test_residual_nonminimal_final_states(nonminimal_dfa):
    result = nonminimal_dfa.residual_automaton()

    assert result.final_states == frozenset({"q1"})


def test_residual_removes_inaccessible_states():
    automaton = ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "0"},
            "2": {"a": "2"}
        },
        initial_state="0",
        final_states={"0", "2"}
    )

    result = automaton.residual_automaton()

    assert len(result.states) == 2
    assert result == automaton


# ============================================================
# 4. Automates partiels et résiduel vide
# ============================================================

def test_residual_partial_complete(partial_dfa):
    result = partial_dfa.residual_automaton()

    assert result.is_complete()


def test_residual_partial_states(partial_dfa):
    result = partial_dfa.residual_automaton()

    assert len(result.states) == 3


def test_residual_partial_equivalence(partial_dfa):
    result = partial_dfa.residual_automaton()

    assert result == partial_dfa


def test_residual_empty_residual(partial_dfa):
    result = partial_dfa.residual_automaton()

    assert result.transitions["q0"]["b"] == "q2"
    assert result.transitions["q2"]["a"] == "q2"
    assert result.transitions["q2"]["b"] == "q2"
    assert "q2" not in result.final_states


@pytest.mark.parametrize(
    "word,expected",
    [
        ("", False),
        ("a", True),
        ("b", False),
        ("aa", False),
        ("ab", False),
        ("ba", False)
    ]
)
def test_residual_partial_acceptance(
    partial_dfa, word, expected
):
    result = partial_dfa.residual_automaton()

    assert result.accepts_input(word) == expected


# ============================================================
# 5. Langages particuliers
# ============================================================

def test_residual_empty_language(dfa):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = set()

    automaton = ExtendedDFA(**parameters)

    result = automaton.residual_automaton()

    assert result.states == frozenset({"q0"})
    assert result.final_states == frozenset()
    assert result.transitions == {
        "q0": {"a": "q0", "b": "q0"}
    }


def test_residual_universal_language(dfa):
    parameters = dict(dfa.input_parameters)
    parameters["final_states"] = dfa.states

    automaton = ExtendedDFA(**parameters)

    result = automaton.residual_automaton()

    assert result.states == frozenset({"q0"})
    assert result.final_states == frozenset({"q0"})
    assert result.transitions == {
        "q0": {"a": "q0", "b": "q0"}
    }


def test_residual_epsilon_language():
    automaton = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"},
        allow_partial=True
    )

    result = automaton.residual_automaton()

    assert len(result.states) == 2
    assert result.accepts_input("")
    assert not result.accepts_input("a")
    assert result.is_complete()


@pytest.mark.parametrize("accepts_epsilon", [True, False])
def test_residual_empty_alphabet(accepts_epsilon):
    automaton = ExtendedDFA(
        states={"0"},
        input_symbols=set(),
        transitions={"0": {}},
        initial_state="0",
        final_states={"0"} if accepts_epsilon else set()
    )

    result = automaton.residual_automaton()

    assert result.states == frozenset({"q0"})
    assert result.input_symbols == frozenset()
    assert result.accepts_input("") == accepts_epsilon


# ============================================================
# 6. Caractère canonique
# ============================================================

def test_residual_canonical_renaming(dfa):
    renamed = ExtendedDFA(
        states={"Z", "X", "Y"},
        input_symbols={"a", "b"},
        transitions={
            "Z": {"a": "X", "b": "Z"},
            "X": {"a": "Y", "b": "X"},
            "Y": {"a": "Z", "b": "Y"}
        },
        initial_state="Z",
        final_states={"Z"}
    )

    first = dfa.residual_automaton()
    second = renamed.residual_automaton()

    assert first.input_parameters == second.input_parameters


def test_residual_canonical_equivalent_automata(
    nonminimal_dfa
):
    minimal = nonminimal_dfa.minimize()

    first = nonminimal_dfa.residual_automaton()
    second = minimal.residual_automaton()

    assert first.input_parameters == second.input_parameters


def test_residual_idempotence(dfa):
    first = dfa.residual_automaton()
    second = first.residual_automaton()

    assert first.input_parameters == second.input_parameters


def test_residual_reproducibility(dfa):
    first = dfa.residual_automaton()
    second = dfa.residual_automaton()

    assert first.input_parameters == second.input_parameters


# ============================================================
# 7. Intégration avec les quotients à gauche
# ============================================================

@pytest.mark.parametrize(
    "word,state",
    [
        ("", "q0"),
        ("a", "q1"),
        ("aa", "q2"),
        ("aaa", "q0"),
        ("aaaa", "q1"),
        ("ababa", "q0"),
        ("bbbb", "q0")
    ]
)
def test_residual_corresponds_to_left_quotient(
    dfa, word, state
):
    residual = dfa.residual_automaton()

    parameters = dict(residual.input_parameters)
    parameters["initial_state"] = state

    state_language = ExtendedDFA(**parameters)

    quotient = dfa.left_quotient_word(word)

    assert state_language == quotient


# ============================================================
# 8. Immutabilité
# ============================================================

def test_residual_immutability(dfa):
    original = dfa.input_parameters

    dfa.residual_automaton()

    assert dfa.input_parameters == original


def test_residual_partial_immutability(partial_dfa):
    original = partial_dfa.input_parameters

    partial_dfa.residual_automaton()

    assert partial_dfa.input_parameters == original


def test_residual_new_instance(dfa):
    result = dfa.residual_automaton()

    assert result is not dfa