import pytest

from itertools import product

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)


@pytest.fixture
def first():
    """Automate reconnaissant {ab}."""

    return ExtendedDFA(
        states={"p0", "p1", "p2"},
        input_symbols={"a", "b"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"b": "p2"},
            "p2": {},
        },
        initial_state="p0",
        final_states={"p2"},
        allow_partial=True,
    )


@pytest.fixture
def second():
    """Automate reconnaissant {bc}."""

    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"b", "c"},
        transitions={
            "q0": {"b": "q1"},
            "q1": {"c": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


@pytest.fixture
def epsilon_nfa():
    """NFA reconnaissant {a} avec une epsilon-transition."""

    return ExtendedNFA(
        states={"r0", "r1", "r2"},
        input_symbols={"a"},
        transitions={
            "r0": {"": {"r1"}},
            "r1": {"a": {"r2"}},
            "r2": {},
        },
        initial_state="r0",
        final_states={"r2"},
    )

# Structure du produit synchronisé

def test_synchronized_return_type(first, second):
    result = first.synchronized_product(second)

    assert isinstance(result, ExtendedNFA)


def test_synchronized_alphabet(first, second):
    result = first.synchronized_product(second)

    assert result.input_symbols == {"a", "b", "c"}


def test_synchronized_initial_state(first, second):
    result = first.synchronized_product(second)

    assert result.initial_state == "(p0,q0)"


def test_synchronized_states(first, second):
    result = first.synchronized_product(second)

    assert result.states == {
        "(p0,q0)",
        "(p1,q0)",
        "(p2,q1)",
        "(p2,q2)",
    }


def test_synchronized_final_states(first, second):
    result = first.synchronized_product(second)

    assert result.final_states == {"(p2,q2)"}


def test_synchronized_transitions(first, second):
    result = first.synchronized_product(second)

    assert result.transitions == {
        "(p0,q0)": {"a": {"(p1,q0)"}},
        "(p1,q0)": {"b": {"(p2,q1)"}},
        "(p2,q1)": {"c": {"(p2,q2)"}},
        "(p2,q2)": {},
    }


def test_synchronized_accessibility(first, second):
    result = first.synchronized_product(second)

    assert result.is_accessible()

# Vérification du langage

@pytest.mark.parametrize(
    "word, expected",
    [
        ("abc", True),
        ("acb", False),
        ("abbc", False),
        ("ab", False),
        ("bc", False),
        ("", False),
        ("abcd", False),
    ]
)
def test_synchronized_language(
    first, second, word, expected
):
    result = first.synchronized_product(second)

    assert result.accepts(word) == expected


# Propriétés mathématiques

def test_synchronized_same_alphabet(first):

    result = first.synchronized_product(first)

    expected = first.intersection(first)

    assert result.determinize().is_equivalent(expected)

# Entrelacement lorsque les alphabets sont disjoints

def test_synchronized_disjoint_alphabets(first):

    other = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"c"},
        transitions={
            "q0": {"c": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    result = first.synchronized_product(other)

    assert result.accepts("abc")
    assert result.accepts("acb")
    assert result.accepts("cab")

    assert not result.accepts("cba")
    assert not result.accepts("ab")
    assert not result.accepts("ccab")

# Caractérisation par projection

def test_synchronized_projection(first, second):

    result = first.synchronized_product(second)

    for length in range(6):

        for letters in product("abc", repeat=length):

            word = "".join(letters)

            projection_first = "".join(
                symbol for symbol in word
                if symbol in first.input_symbols
            )

            projection_second = "".join(
                symbol for symbol in word
                if symbol in second.input_symbols
            )

            expected = (
                first.accepts(projection_first)
                and second.accepts(projection_second)
            )

            assert result.accepts(word) == expected

# Combinaisons DFA et NFA

@pytest.mark.parametrize("left_nfa", [True, False])
@pytest.mark.parametrize("right_nfa", [True, False])
def test_synchronized_automaton_types(
    first, second, left_nfa, right_nfa
):

    left = (
        ExtendedNFA.from_dfa(first)
        if left_nfa else first
    )

    right = (
        ExtendedNFA.from_dfa(second)
        if right_nfa else second
    )

    result = left.synchronized_product(right)

    assert isinstance(result, ExtendedNFA)
    assert result.accepts("abc")
    assert not result.accepts("acb")

# ε-transitions et non-déterminisme

def test_synchronized_epsilon_left(epsilon_nfa, first):

    result = epsilon_nfa.synchronized_product(first)

    assert result.transitions["(r0,p0)"][""] == {
        "(r1,p0)"
    }

    assert result.accepts("ab")


def test_synchronized_epsilon_right(first, epsilon_nfa):

    result = first.synchronized_product(epsilon_nfa)

    assert result.transitions["(p0,r0)"][""] == {
        "(p0,r1)"
    }

    assert result.accepts("ab")


def test_synchronized_epsilon_both(epsilon_nfa):

    result = epsilon_nfa.synchronized_product(epsilon_nfa)

    assert result.transitions["(r0,r0)"][""] == {
        "(r1,r0)",
        "(r0,r1)",
    }

    assert result.accepts("a")
    assert not result.accepts("")
    assert not result.accepts("aa")

# Vérification du produit cartésien des successeurs

def test_synchronized_nondeterminism():

    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    result = nfa.synchronized_product(nfa)

    assert result.transitions["(q0,q0)"]["a"] == {
        "(q1,q1)",
        "(q1,q2)",
        "(q2,q1)",
        "(q2,q2)",
    }

    assert result.accepts("a")

# Personnalisation du produit

def test_synchronized_custom_names(first, second):

    result = first.synchronized_product(
        second,
        state_name=lambda p, q: (p, q)
    )

    assert result.initial_state == ("p0", "q0")

    assert result.final_states == {
        ("p2", "q2")
    }

    assert result.accepts("abc")


def test_synchronized_name_collision(first, second):

    with pytest.raises(ValueError):
        first.synchronized_product(
            second,
            state_name=lambda p, q: "same_name"
        )


def test_synchronized_custom_final(first, second):

    result = first.synchronized_product(
        second,
        is_final=lambda p, q: p in first.final_states
    )

    assert result.accepts("ab")
    assert result.accepts("abc")


def test_synchronized_all_final(first, second):

    result = first.synchronized_product(
        second,
        is_final=lambda p, q: True
    )

    assert result.states == result.final_states
    assert result.accepts("")


def test_synchronized_no_final(first, second):

    result = first.synchronized_product(
        second,
        is_final=lambda p, q: False
    )

    assert result.is_empty()

# Compatibilité et cas particuliers

def test_synchronized_native_dfa(first, second):

    native = DFA(**second.input_parameters)

    result = first.synchronized_product(native)

    assert result.accepts("abc")


def test_synchronized_native_nfa(first, second):

    native = NFA.from_dfa(second)

    result = first.synchronized_product(native)

    assert result.accepts("abc")


def test_synchronized_invalid_operand(first):

    with pytest.raises(TypeError):
        first.synchronized_product("invalid")


def test_synchronized_gnfa(first):

    gnfa = ExtendedGNFA.from_dfa(first)

    with pytest.raises(TypeError):
        gnfa.synchronized_product(first)


def test_synchronized_immutability(first, second):

    first_before = first.input_parameters
    second_before = second.input_parameters

    first.synchronized_product(second)

    assert first.input_parameters == first_before
    assert second.input_parameters == second_before

# États représentés par des frozenset

def test_synchronized_frozenset_states(first, second):

    determinized = ExtendedNFA.from_dfa(first).determinize()

    result = determinized.synchronized_product(
        second,
        state_name=lambda p, q: (p, q)
    )

    assert result.initial_state == (
        frozenset({"p0"}), "q0"
    )

    assert result.accepts("abc")

# Exemple de la machine à café

@pytest.fixture
def coffee_system():

    utilisateur = ExtendedNFA(
        states={"u0", "u1", "u2", "u3"},
        input_symbols={"p", "b", "r"},
        transitions={
            "u0": {"p": {"u1"}},
            "u1": {"b": {"u2"}},
            "u2": {"r": {"u3"}},
            "u3": {},
        },
        initial_state="u0",
        final_states={"u3"},
    )

    machine = ExtendedNFA(
        states={"m0", "m1", "m2", "m3"},
        input_symbols={"p", "b", "c"},
        transitions={
            "m0": {"p": {"m1"}},
            "m1": {"b": {"m2"}},
            "m2": {"c": {"m3"}},
            "m3": {},
        },
        initial_state="m0",
        final_states={"m3"},
    )

    return utilisateur, machine

def test_synchronized_coffee_system(coffee_system):

    utilisateur, machine = coffee_system

    systeme = utilisateur.synchronized_product(machine)

    assert systeme.states == {
        "(u0,m0)",
        "(u1,m1)",
        "(u2,m2)",
        "(u2,m3)",
        "(u3,m2)",
        "(u3,m3)",
    }

    mots = ["pbcr", "pbrc", "pcbr", "pbr", "pbc", "bpcr"]

    assert sorted(
        w for w in mots if systeme.accepts_input(w)
    ) == ["pbcr", "pbrc"]

# Modélisation du blocage

def test_synchronized_coffee_blocking(coffee_system):

    utilisateur, machine = coffee_system

    systeme = utilisateur.synchronized_product(
        machine,
        state_name=lambda p, q: f"{p}{q}",
        is_final=lambda p, q: q == "m3" and p != "u3",
    )

    assert systeme.final_states == {"u2m3"}

    assert systeme.accepts_input("pbc")
    assert not systeme.accepts_input("pbcr")

# Comparaison avec NFA.intersection

def test_synchronized_native_intersection():

    a = ExtendedNFA.from_regex(
        "a(a|b)*", input_symbols={"a", "b"}
    )

    b = ExtendedNFA.from_regex(
        "(a|b)*b", input_symbols={"a", "b"}
    )

    result = a.synchronized_product(b)
    expected = a.intersection(b)

    mots = ["", "a", "ab", "ba", "abb", "abab"]

    for word in mots:
        assert (
            result.accepts_input(word)
            == expected.accepts_input(word)
        )

# Comparaison avec NFA.shuffle_product

def test_synchronized_native_shuffle():

    c = ExtendedNFA.from_regex(
        "ab", input_symbols={"a", "b"}
    )

    d = ExtendedNFA.from_regex(
        "cc*", input_symbols={"c"}
    )

    result = c.synchronized_product(d)
    expected = c.shuffle_product(d)

    melanges = ["", "ab", "abc", "acb", "cab", "abcc", "cabc"]

    for word in melanges:
        assert (
            result.accepts_input(word)
            == expected.accepts_input(word)
        )

