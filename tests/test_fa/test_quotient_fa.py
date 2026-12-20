import pytest

from automata_extensions.fa import ExtendedNFA


@pytest.fixture
def nfa():

    return ExtendedNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {"": {"q3"}},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )


# Tests des transitions inverses

def test_reverse_transitions(nfa):

    assert nfa._quotient_reverse_transitions() == {
        "": {
            "q1": {"q0"},
            "q3": {"q2"},
        },
        "a": {
            "q2": {"q1"},
        },
    }


# Tests de la fermeture epsilon inverse

def test_reverse_epsilon_closure(nfa):

    reverse = nfa._quotient_reverse_transitions()

    assert nfa._quotient_reverse_epsilon_closure(
        {"q3"}, reverse
    ) == {"q2", "q3"}


def test_reverse_epsilon_closure_empty(nfa):

    reverse = nfa._quotient_reverse_transitions()

    assert nfa._quotient_reverse_epsilon_closure(
        set(), reverse
    ) == set()


def test_reverse_epsilon_closure_cycle():

    reverse = {
        "": {
            "q0": {"q1"},
            "q1": {"q0"},
        }
    }

    assert ExtendedNFA._quotient_reverse_epsilon_closure(
        {"q0"}, reverse
    ) == {"q0", "q1"}


# Tests du calcul des nouveaux états finaux

@pytest.mark.parametrize(
    "word, expected",
    [
        ("a", {"q0", "q1"}),
        ("b", set()),
        ("aa", set()),
        ("", {"q3"}),
        ("c", set()),
    ]
)
def test_quotient_final_states(nfa, word, expected):

    assert nfa._quotient_final_states(word) == expected

