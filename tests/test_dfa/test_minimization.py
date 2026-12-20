import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def dfa():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3", "b": "q1"},
            "q2": {"a": "q3", "b": "q2"},
            "q3": {"a": "q3", "b": "q3"},
        },
        initial_state="q0",
        final_states={"q3"},
    )


def test_initial_marking(dfa):
    marked = dfa.distinguishable_states()

    assert frozenset(("q0", "q3")) in marked
    assert frozenset(("q1", "q3")) in marked
    assert frozenset(("q2", "q3")) in marked


def test_propagation(dfa):
    marked = dfa.distinguishable_states()

    assert frozenset(("q0", "q1")) in marked
    assert frozenset(("q0", "q2")) in marked


def test_equivalent_states(dfa):
    marked = dfa.distinguishable_states()

    assert frozenset(("q1", "q2")) not in marked


def test_exact_distinguishable_pairs(dfa):
    assert dfa.distinguishable_states() == {
        frozenset(("q0", "q1")),
        frozenset(("q0", "q2")),
        frozenset(("q0", "q3")),
        frozenset(("q1", "q3")),
        frozenset(("q2", "q3")),
    }


def test_pair_table_size(dfa):
    table = dfa.pair_table()

    assert len(table) == 6


def test_pair_table_values(dfa):
    table = dfa.pair_table()

    assert table[frozenset(("q0", "q1"))] == 1
    assert table[frozenset(("q1", "q2"))] is None


def test_single_state():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.distinguishable_states() == set()
    assert dfa.pair_table() == {}


def test_all_states_final():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
    )

    assert not dfa.distinguishable_states()


def test_no_final_states():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert not dfa.distinguishable_states()


def test_all_states_distinguishable():
    dfa = ExtendedDFA(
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

    assert len(dfa.distinguishable_states()) == 3


def test_multiple_propagations():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q3"},
            "q3": {"a": "q3"},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    assert len(dfa.distinguishable_states()) == 6


def test_incomplete_automaton():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    with pytest.raises(ValueError):
        dfa.distinguishable_states()


def test_distinguishable_states_return_type(dfa):
    marked = dfa.distinguishable_states()

    assert isinstance(marked, set)

    for pair in marked:
        assert isinstance(pair, frozenset)


def test_immutability(dfa):
    dfa.distinguishable_states()
    dfa.pair_table()

    assert dfa.states == {"q0", "q1", "q2", "q3"}
    assert dfa.final_states == {"q3"}
    assert dfa.transitions["q0"]["a"] == "q1"



# Tests des classes d'équivalence.

def test_equivalence_classes(dfa):
    assert set(dfa.equivalence_classes()) == {
        frozenset({"q0"}),
        frozenset({"q1", "q2"}),
        frozenset({"q3"}),
    }


def test_number_of_classes(dfa):
    assert len(dfa.equivalence_classes()) == 3


def test_classes_cover_all_states(dfa):
    classes = dfa.equivalence_classes()

    states = set()

    for equivalence_class in classes:
        states.update(equivalence_class)

    assert states == dfa.states


def test_disjoint_classes(dfa):
    classes = dfa.equivalence_classes()

    for first in classes:
        for second in classes:
            if first != second:
                assert not first.intersection(second)


def test_no_empty_class(dfa):
    for equivalence_class in dfa.equivalence_classes():
        assert len(equivalence_class) > 0


def test_equivalent_states_same_class(dfa):
    classes = dfa.equivalence_classes()

    assert any(
        {"q1", "q2"}.issubset(equivalence_class)
        for equivalence_class in classes
    )


def test_distinguishable_states_different_classes(dfa):
    classes = dfa.equivalence_classes()
    marked = dfa.distinguishable_states()

    for pair in marked:
        for equivalence_class in classes:
            assert not pair.issubset(equivalence_class)


def test_single_equivalence_class():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0", "q1", "q2"},
    )

    assert set(dfa.equivalence_classes()) == {
        frozenset({"q0", "q1", "q2"})
    }


def test_all_classes_singletons():
    dfa = ExtendedDFA(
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

    assert set(dfa.equivalence_classes()) == {
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q2"}),
    }


def test_classes_no_final_states():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    assert set(dfa.equivalence_classes()) == {
        frozenset({"q0", "q1"})
    }


def test_classes_unreachable_states():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
    )

    assert set(dfa.equivalence_classes()) == {
        frozenset({"q0", "q1"})
    }


def test_classes_preserve_final_status(dfa):
    for equivalence_class in dfa.equivalence_classes():
        assert (
            equivalence_class.issubset(dfa.final_states)
            or not equivalence_class.intersection(
                dfa.final_states
            )
        )


def test_classes_preserve_transitions(dfa):
    classes = dfa.equivalence_classes()

    for equivalence_class in classes:
        for symbol in dfa.input_symbols:
            successors = {
                dfa.transitions[state][symbol]
                for state in equivalence_class
            }

            assert any(
                successors.issubset(target_class)
                for target_class in classes
            )


def test_classes_return_type(dfa):
    classes = dfa.equivalence_classes()

    assert isinstance(classes, list)

    for equivalence_class in classes:
        assert isinstance(equivalence_class, frozenset)


def test_classes_incomplete_automaton():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    with pytest.raises(ValueError):
        dfa.equivalence_classes()


def test_classes_immutability(dfa):
    dfa.equivalence_classes()

    assert dfa.states == {"q0", "q1", "q2", "q3"}
    assert dfa.final_states == {"q3"}
    assert dfa.transitions["q0"]["a"] == "q1"


# Tests de minimalité.

def test_is_not_minimal(dfa):
    assert not dfa.is_minimal()


def test_is_minimal(dfa):
    result = dfa.minimize()

    assert result.is_minimal()


def test_minimal_single_state():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.is_minimal()


def test_minimal_incomplete():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=True,
    )

    assert not dfa.is_minimal()


# Tests de construction de l'automate minimal.

def test_minimize_number_of_states(dfa):
    result = dfa.minimize()

    assert len(result.states) == 3


def test_minimize_exact_states(dfa):
    result = dfa.minimize()

    assert result.states == {
        frozenset({"q0"}),
        frozenset({"q1", "q2"}),
        frozenset({"q3"}),
    }


def test_minimize_initial_state(dfa):
    result = dfa.minimize()

    assert result.initial_state == frozenset({"q0"})


def test_minimize_final_states(dfa):
    result = dfa.minimize()

    assert result.final_states == {
        frozenset({"q3"})
    }


def test_minimize_transitions(dfa):
    result = dfa.minimize()

    c0 = frozenset({"q0"})
    c1 = frozenset({"q1", "q2"})
    c2 = frozenset({"q3"})

    assert result.transitions[c0]["a"] == c1
    assert result.transitions[c0]["b"] == c1

    assert result.transitions[c1]["a"] == c2
    assert result.transitions[c1]["b"] == c1

    assert result.transitions[c2]["a"] == c2
    assert result.transitions[c2]["b"] == c2


def test_minimize_language(dfa):
    result = dfa.minimize()

    assert result.is_equivalent(dfa)


def test_minimize_complete(dfa):
    assert dfa.minimize().is_complete()


def test_minimize_accessible(dfa):
    assert dfa.minimize().is_accessible()


def test_minimize_return_type(dfa):
    assert isinstance(
        dfa.minimize(),
        ExtendedDFA,
    )


def test_minimize_immutability(dfa):
    dfa.minimize()

    assert dfa.states == {
        "q0", "q1", "q2", "q3"
    }

    assert dfa.final_states == {"q3"}
    assert dfa.initial_state == "q0"
    assert dfa.transitions["q0"]["a"] == "q1"


def test_minimize_idempotence(dfa):
    first = dfa.minimize()
    second = first.minimize()

    assert first.is_isomorphic_to(second)


def test_minimize_native_comparison(dfa):
    result = dfa.minimize()
    native = dfa.minify().to_complete()

    assert result.is_equivalent(native)
    assert len(result.states) == len(native.states)


def test_minimize_unreachable_states():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q0", "q2"},
    )

    assert not dfa.is_minimal()

    result = dfa.minimize()

    assert len(result.states) == 2
    assert result.is_minimal()
    assert result.is_equivalent(dfa)


def test_minimize_empty_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states=set(),
    )

    result = dfa.minimize()

    assert len(result.states) == 1
    assert result.is_empty()
    assert result.is_minimal()


def test_minimize_universal_language():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
    )

    result = dfa.minimize()

    assert len(result.states) == 1
    assert result.is_universal()
    assert result.is_minimal()


def test_minimize_incomplete_automaton():
    dfa = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    result = dfa.minimize()

    assert len(result.states) == 3
    assert result.is_complete()
    assert result.is_minimal()
    assert result.is_equivalent(dfa)


def test_minimize_preserves_trap_state():
    dfa = ExtendedDFA(
        states={"q0", "trap"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "trap"},
            "trap": {"a": "trap"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    result = dfa.minimize()

    assert len(result.states) == 2
    assert result.is_complete()
    assert result.is_minimal()
    assert not result.is_trim()
    assert result.accepts_input("")
    assert not result.accepts_input("a")


def test_pair_table_exact_rounds(dfa):
    assert dfa.pair_table() == {
        frozenset(("q0", "q1")): 1,
        frozenset(("q0", "q2")): 1,
        frozenset(("q0", "q3")): 0,
        frozenset(("q1", "q2")): None,
        frozenset(("q1", "q3")): 0,
        frozenset(("q2", "q3")): 0,
    }


def test_pair_table_multiple_rounds():
    dfa = ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q2"},
            "q2": {"a": "q3"},
            "q3": {"a": "q3"},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    table = dfa.pair_table()

    assert table[frozenset(("q2", "q3"))] == 0
    assert table[frozenset(("q1", "q2"))] == 1
    assert table[frozenset(("q0", "q1"))] == 2

def test_distinguishable_states_independent_results(dfa):
    marked = dfa.distinguishable_states()
    marked.clear()

    assert len(dfa.distinguishable_states()) == 5


def test_pair_table_str_with_rounds(dfa):
    expected = (
        "    q0 q1 q2\n"
        "q1  1\n"
        "q2  1  -\n"
        "q3  0  0  0"
    )

    assert dfa.pair_table_str(
        show_round=True
    ) == expected


def test_pair_table_str_without_rounds(dfa):
    expected = (
        "    q0 q1 q2\n"
        "q1  X\n"
        "q2  X  -\n"
        "q3  X  X  X"
    )

    assert dfa.pair_table_str() == expected


def test_print_pair_table(dfa, capsys):
    dfa.print_pair_table(show_round=True)

    captured = capsys.readouterr()

    assert captured.out == (
        dfa.pair_table_str(show_round=True) + "\n"
    )


def test_pair_table_str_single_state():
    dfa = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert dfa.pair_table_str() == ""


def test_minimize_keep_original_names(dfa):
    result = dfa.minimize(keep_original_names=True)

    assert result.states == {"q0", "q1", "q3"}
    assert result.initial_state == "q0"
    assert result.final_states == {"q3"}


def test_minimize_original_names_transitions(dfa):
    result = dfa.minimize(keep_original_names=True)

    assert result.transitions == {
        "q0": {"a": "q1", "b": "q1"},
        "q1": {"a": "q3", "b": "q1"},
        "q3": {"a": "q3", "b": "q3"},
    }


def test_minimize_original_names_language(dfa):
    result = dfa.minimize(keep_original_names=True)

    assert result.is_equivalent(dfa)
    assert result.is_minimal()
    assert result.is_complete()
    assert result.is_accessible()


def test_minimize_both_representations(dfa):
    first = dfa.minimize(keep_original_names=False)
    second = dfa.minimize(keep_original_names=True)

    assert first.is_isomorphic_to(second)