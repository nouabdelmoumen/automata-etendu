from automata_extensions.fa import (
    ExtendedFA,
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.fa.gnfa import GNFA
import pytest


def test_inheritance():
    assert issubclass(ExtendedDFA, ExtendedFA)
    assert issubclass(ExtendedNFA, ExtendedFA)
    assert issubclass(ExtendedGNFA, ExtendedFA)

    assert issubclass(ExtendedDFA, DFA)
    assert issubclass(ExtendedNFA, NFA)
    assert issubclass(ExtendedGNFA, GNFA)


def test_extended_dfa():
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

    assert dfa.accepts_input("a")
    assert dfa.accepts_input("aaa")
    assert not dfa.accepts_input("")


@pytest.mark.parametrize(
    "automaton_class",
    [ExtendedDFA, ExtendedNFA, ExtendedGNFA]
)
def test_copy(automaton_class):
    d = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    if automaton_class is ExtendedDFA:
        automaton = d
    else:
        automaton = automaton_class.from_dfa(d)

    copied = automaton.copy()

    assert type(copied) is automaton_class
    assert copied.input_parameters == automaton.input_parameters
    assert copied is not automaton