import json
import re
import shutil

import pytest

from automata_extensions.fa.dfa import ExtendedDFA


# ============================================================
# Fixtures et fonctions auxiliaires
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


requires_graphviz = pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Graphviz est absent du PATH"
)


def extract_data(html):
    match = re.search(
        r"const data = (.*?);\s*\n",
        html,
        re.DOTALL
    )

    assert match is not None

    return json.loads(match.group(1))


# ============================================================
# 1. Structure du document HTML
# ============================================================

@requires_graphviz
def test_animate_return_type(dfa):
    assert isinstance(dfa.animate("aaa"), str)


@requires_graphviz
def test_animate_html_structure(dfa):
    html = dfa.animate("aaa")

    assert html.startswith("<!DOCTYPE html>")
    assert "</html>" in html
    assert "<style>" in html
    assert "<script>" in html


@requires_graphviz
def test_animate_contains_svg(dfa):
    html = dfa.animate("aaa")

    assert "<svg" in html
    assert "</svg>" in html


@requires_graphviz
@pytest.mark.parametrize(
    "command",
    ["reset", "previous", "next", "play", "pause"]
)
def test_animate_controls(dfa, command):
    html = dfa.animate("aaa")

    assert f'onclick="{command}()"' in html
    assert f"function {command}()" in html


# ============================================================
# 2. Reconnaissance des mots
# ============================================================

@requires_graphviz
@pytest.mark.parametrize(
    "word,expected",
    [
        ("", True),
        ("aaa", True),
        ("b", True),
        ("bbb", True),
        ("ababab", True),
        ("aaaaaa", True),
        ("a", False),
        ("aa", False),
        ("aab", False),
        ("ab", False),
        ("aaaa", False),
        ("c", False),
        ("aaac", False)
    ]
)
def test_animate_acceptance(dfa, word, expected):
    data = extract_data(dfa.animate(word))

    assert data["accepted"] == expected


# ============================================================
# 3. Données de l'animation
# ============================================================

@requires_graphviz
def test_animate_word(dfa):
    data = extract_data(dfa.animate("aab"))

    assert data["word"] == "aab"


@requires_graphviz
def test_animate_initial_step(dfa):
    data = extract_data(dfa.animate("aaa"))

    assert data["steps"][0] == {
        "state": "s0",
        "edge": None,
        "position": 0
    }


@requires_graphviz
@pytest.mark.parametrize("word", ["", "a", "aaa", "aab", "bbb"])
def test_animate_number_of_steps(dfa, word):
    data = extract_data(dfa.animate(word))

    assert len(data["steps"]) == len(word) + 1


@requires_graphviz
def test_animate_state_sequence(dfa):
    data = extract_data(dfa.animate("aab"))

    states = [step["state"] for step in data["steps"]]

    assert states == ["s0", "s1", "s2", "s2"]


@requires_graphviz
def test_animate_edge_sequence(dfa):
    data = extract_data(dfa.animate("aab"))

    edges = [step["edge"] for step in data["steps"]]

    assert edges == [
        None,
        "s0->s1",
        "s1->s2",
        "s2->s2"
    ]


@requires_graphviz
def test_animate_positions(dfa):
    data = extract_data(dfa.animate("aaa"))

    positions = [step["position"] for step in data["steps"]]

    assert positions == [0, 1, 2, 3]


# ============================================================
# 4. Cas particuliers
# ============================================================

@requires_graphviz
def test_animate_empty_word(dfa):
    data = extract_data(dfa.animate(""))

    assert data["word"] == ""
    assert data["accepted"] is True
    assert len(data["steps"]) == 1


@requires_graphviz
def test_animate_unknown_symbol(dfa):
    data = extract_data(dfa.animate("aac"))

    assert data["accepted"] is False
    assert len(data["steps"]) == 3
    assert data["steps"][-1]["position"] == 2


@requires_graphviz
def test_animate_partial_dfa():
    d = ExtendedDFA(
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

    data = extract_data(d.animate("ab"))

    assert data["accepted"] is False
    assert len(data["steps"]) == 2
    assert data["steps"][-1]["state"] == "s1"


@requires_graphviz
def test_animate_empty_language():
    d = ExtendedDFA(
        states={"0"},
        input_symbols={"a"},
        transitions={"0": {"a": "0"}},
        initial_state="0",
        final_states=set()
    )

    data = extract_data(d.animate(""))

    assert data["accepted"] is False


@pytest.mark.parametrize("word", [None, 123, [], {}])
def test_animate_invalid_word(dfa, word):
    with pytest.raises(TypeError):
        dfa.animate(word)


@requires_graphviz
def test_animate_script_escaping(dfa):
    word = "</script>"
    html = dfa.animate(word)

    assert html.count("</script>") == 1
    assert extract_data(html)["word"] == word


# ============================================================
# 5. Immutabilité et création de fichier
# ============================================================

@requires_graphviz
def test_animate_immutability(dfa):
    original = dfa.input_parameters

    dfa.animate("aaa")

    assert dfa.input_parameters == original


@requires_graphviz
def test_animate_reproducibility(dfa):
    assert dfa.animate("aaa") == dfa.animate("aaa")


@requires_graphviz
def test_animate_file_creation(dfa, tmp_path):
    filename = tmp_path / "animation.html"
    html = dfa.animate("aaa")

    filename.write_text(html, encoding="utf-8")

    assert filename.is_file()
    assert filename.read_text(encoding="utf-8") == html