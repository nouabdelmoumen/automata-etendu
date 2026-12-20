import pytest

from itertools import product
from types import GeneratorType

from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedNFA,
    ExtendedGNFA,
)


@pytest.fixture
def dfa():

    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b", "c"},
        transitions={
            "q0": {"a": "q1", "b": "q1"},
            "q1": {"c": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


@pytest.fixture
def nfa():

    return ExtendedNFA.from_regex(
        "(a|b)(a|b)(a|b)",
        input_symbols={"a", "b"}
    )

def test_shortest_dfa(dfa):

    assert dfa.shortest_words() == ["ac", "bc"]


def test_shortest_nfa(nfa):

    assert nfa.shortest_words() == [
        "aaa", "aab", "aba", "abb",
        "baa", "bab", "bba", "bbb",
    ]


def test_shortest_complete_dfa(dfa):

    assert dfa.complete().shortest_words() == [
        "ac", "bc"
    ]


def test_shortest_return_type(dfa):

    assert isinstance(dfa.shortest_words(), list)


def test_shortest_generator_type(dfa):

    assert isinstance(
        dfa.iter_shortest_words(),
        GeneratorType
    )


def test_shortest_generator(dfa):

    generator = dfa.iter_shortest_words()

    assert next(generator) == "ac"
    assert next(generator) == "bc"

    with pytest.raises(StopIteration):
        next(generator)


def test_shortest_lexicographic_order(nfa):

    words = nfa.shortest_words()

    assert words == sorted(words)


def test_shortest_no_duplicates(nfa):

    words = nfa.shortest_words()

    assert len(words) == len(set(words))

@pytest.mark.parametrize(
    "limit",
    [0, 1, 2, 3, 8, 10, None]
)
def test_shortest_limit(nfa, limit):

    expected = [
        "aaa", "aab", "aba", "abb",
        "baa", "bab", "bba", "bbb",
    ]

    assert nfa.shortest_words(limit=limit) == expected[:limit]


def test_shortest_negative_limit(nfa):

    with pytest.raises(ValueError):
        nfa.shortest_words(limit=-1)


def test_shortest_invalid_limit(nfa):

    with pytest.raises(TypeError):
        nfa.shortest_words(limit=2.5)

# Cas limites

def test_shortest_empty_language():

    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert dfa.shortest_words() == []
    assert list(dfa.iter_shortest_words()) == []


def test_shortest_empty_word():

    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.shortest_words() == [""]


@pytest.mark.parametrize("accepting", [True, False])
def test_shortest_empty_alphabet(accepting):

    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols=set(),
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"} if accepting else set(),
    )

    expected = [""] if accepting else []

    assert dfa.shortest_words() == expected


def test_shortest_epsilon_cycle():

    nfa = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q0"}, "a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )

    assert nfa.shortest_words() == ["a"]


def test_shortest_empty_nfa_with_cycle():

    nfa = ExtendedNFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"": {"q0"}, "a": {"q1"}},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert nfa.shortest_words() == []

# Propriétés mathématiques et immuabilité

def test_shortest_all_words_accepted(nfa):

    assert all(
        nfa.accepts(word)
        for word in nfa.shortest_words()
    )


def test_shortest_minimality(nfa):

    words = nfa.shortest_words()
    depth = len(words[0])

    for length in range(depth):

        for letters in product("ab", repeat=length):

            word = "".join(letters)

            assert not nfa.accepts(word)


def test_shortest_exhaustiveness(nfa):

    expected = [
        "".join(letters)
        for letters in product("ab", repeat=3)
        if nfa.accepts("".join(letters))
    ]

    assert nfa.shortest_words() == expected


def test_shortest_native_comparison(dfa):

    expected = list(
        dfa.words_of_length(
            dfa.minimum_word_length()
        )
    )

    assert dfa.shortest_words() == expected


def test_shortest_immutability(dfa, nfa):

    dfa_before = dfa.input_parameters
    nfa_before = nfa.input_parameters

    dfa.shortest_words()
    nfa.shortest_words()

    assert dfa.input_parameters == dfa_before
    assert nfa.input_parameters == nfa_before


def test_shortest_frozenset_states(nfa):

    dfa = nfa.determinize()

    assert dfa.shortest_words() == nfa.shortest_words()


def test_shortest_gnfa(dfa):

    gnfa = ExtendedGNFA.from_dfa(dfa)

    with pytest.raises(TypeError):
        gnfa.shortest_words()

# Vérification de l'efficacité du générateur

def test_shortest_large_language():

    length = 30

    transitions = {
        i: {"a": i + 1, "b": i + 1}
        for i in range(length)
    }

    transitions[length] = {}

    dfa = ExtendedDFA(
        states=set(range(length + 1)),
        input_symbols={"a", "b"},
        transitions=transitions,
        initial_state=0,
        final_states={length},
        allow_partial=True,
    )

    assert dfa.shortest_words(limit=3) == [
        "a" * 30,
        "a" * 29 + "b",
        "a" * 28 + "ba",
    ]

# Recherche des mots minimaux

def test_shortest_reference_regex():

    a = ExtendedNFA.from_regex(
        "(a|b)*(ab|ba)(a|b)*",
        input_symbols={"a", "b"}
    )

    assert a.shortest_words() == ["ab", "ba"]

# Générateur et limite

def test_shortest_reference_limit():

    a = ExtendedNFA.from_regex(
        "(a|b)(a|b)(a|b)",
        input_symbols={"a", "b"}
    )

    assert len(a.shortest_words()) == 8

    assert a.shortest_words(limit=3) == [
        "aaa", "aab", "aba"
    ]

    assert next(a.iter_shortest_words()) == "aaa"

# Doublons et ε-transitions

def test_shortest_reference_ambiguity():

    ambigu = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    assert ambigu.shortest_words() == ["a"]


def test_shortest_reference_epsilon():

    libre = ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {
                "": {"q1"},
                "a": {"q2"},
            },
            "q1": {},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )

    assert libre.shortest_words() == [""]

# Recherche sans déterminisation complète

def test_shortest_reference_large_nfa():

    taille = 16

    etats = {
        f"q{i}" for i in range(taille + 1)
    } | {"zf"}

    trans = {e: {} for e in etats}

    trans["q0"] = {
        "a": {"q0", "q1"},
        "b": {"q0"},
        "c": {"zf"},
    }

    for i in range(1, taille):

        trans[f"q{i}"] = {
            "a": {f"q{i+1}"},
            "b": {f"q{i+1}"},
        }

    grand = ExtendedNFA(
        states=etats,
        input_symbols={"a", "b", "c"},
        transitions=trans,
        initial_state="q0",
        final_states={f"q{taille}", "zf"},
    )

    assert grand.shortest_words() == ["c"]

def test_shortest_without_determinization(
    nfa, monkeypatch
):

    def forbidden(*args, **kwargs):

        pytest.fail(
            "La déterminisation ne doit pas être appelée."
        )

    monkeypatch.setattr(
        ExtendedNFA,
        "determinize",
        forbidden
    )

    monkeypatch.setattr(
        ExtendedNFA,
        "to_dfa",
        forbidden
    )

    assert nfa.shortest_words(limit=1) == ["aaa"]