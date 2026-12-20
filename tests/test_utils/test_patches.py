import gc
import weakref
import pytest

from automata.fa.dfa import DFA
from automata_extensions.fa import ExtendedDFA
from automata_extensions.utils.patches import patch_cached_method


@pytest.fixture
def dfa():
    return DFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


def test_patch_idempotent():
    assert patch_cached_method() is False
    assert patch_cached_method() is False


def test_temporary_difference(dfa):
    assert (dfa - dfa).isempty()


def test_chained_difference(dfa):
    assert dfa.difference(dfa).isempty()


def test_named_difference(dfa):
    result = dfa - dfa
    assert result.isempty()


def test_nonempty_language(dfa):
    assert not dfa.isempty()


def test_cache_preserved(dfa):
    dfa.isempty.cache_clear()

    dfa.isempty()
    dfa.isempty()

    info = dfa.isempty.cache_info()

    assert info.misses == 1
    assert info.hits == 1


def test_bound_method_keeps_instance_alive(dfa):
    result = dfa - dfa
    method = result.isempty

    del result
    gc.collect()

    assert method()


def test_no_reference_cycle(dfa):
    result = dfa - dfa
    result.isempty()

    ref = weakref.ref(result)

    del result
    gc.collect()

    assert ref() is None


def test_cached_temporary_instance(dfa):

    def create_result():
        result = dfa - dfa
        result.isempty()
        return result

    assert create_result().isempty()


def test_extended_dfa(dfa):
    extended = ExtendedDFA(**dfa.input_parameters)

    assert extended.difference(extended).isempty()