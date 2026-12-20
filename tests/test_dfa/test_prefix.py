import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def closed():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q0", "q1", "q2"},
        allow_partial=True,
    )


@pytest.fixture
def not_closed():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {},
            "q2": {"a": "q3"},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q0", "q1", "q3"},
        allow_partial=True,
    )


# Tests de fermeture par préfixe.

def test_prefix_closed(closed):
    assert closed.is_prefix_closed()


def test_not_prefix_closed(not_closed):
    assert not not_closed.is_prefix_closed()


def test_empty_language(closed):
    empty = closed.difference(closed)

    assert empty.is_prefix_closed()


def test_universal_language(closed):
    universal = closed.union(closed.complement())

    assert universal.is_prefix_closed()


def test_nonfinal_trap_state(closed):
    completed = closed.complete()

    assert completed.is_prefix_closed()


# Tests du plus grand sous-langage.

def test_sublanguage(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert result.accepts_input("")
    assert result.accepts_input("a")
    assert not result.accepts_input("b")
    assert not result.accepts_input("ba")


def test_sublanguage_is_prefix_closed(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert result.is_prefix_closed()


def test_sublanguage_inclusion(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert result.is_included_in(not_closed)


def test_already_prefix_closed(closed):
    result = closed.prefix_closed_sublanguage()

    assert result.is_equivalent(closed)


def test_nonfinal_initial_state():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    result = dfa.prefix_closed_sublanguage()

    assert result.is_empty()
    assert result.is_prefix_closed()


def test_sublanguage_accessibility(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert result.states == {"q0", "q1"}
    assert result.is_accessible()


def test_sublanguage_idempotence(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert result.is_equivalent(
        result.prefix_closed_sublanguage()
    )


def test_return_type(not_closed):
    result = not_closed.prefix_closed_sublanguage()

    assert isinstance(result, ExtendedDFA)


def test_immutability(not_closed):
    not_closed.prefix_closed_sublanguage()

    assert not_closed.states == {
        "q0", "q1", "q2", "q3"
    }

    assert not_closed.final_states == {
        "q0", "q1", "q3"
    }

    assert not_closed.accepts_input("ba")


def test_empty_word_language():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    result = dfa.prefix_closed_sublanguage()

    assert result.is_prefix_closed()
    assert result.accepts_input("")
    assert not result.accepts_input("a")