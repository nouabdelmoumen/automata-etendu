"""Applications choisies du livret INF302, UGA.

Utilisation : python examples/td_demonstrations.py 21 41 50 70 --render
Sans numéro d'exercice, exécute toutes les démonstrations.
Les fonctions couvrent des questions sélectionnées, pas le corrigé intégral.
"""
import argparse
from pathlib import Path

from automata.fa.nfa import NFA as NativeNFA
from automata_extensions.fa import ExtendedDFA as DFA
from automata_extensions.fa import ExtendedNFA as NFA
from automata_extensions.regex import parse_regex, regex_to_string, simplify

ALPHABET = {"a", "b"}


def modulo(n):
    """Nombre de lettres a divisible par n ; b ne modifie pas le reste."""
    return DFA(
        states=set(range(n)),
        input_symbols=ALPHABET,
        transitions={i: {"a": (i + 1) % n, "b": i} for i in range(n)},
        initial_state=0,
        final_states={0},
    )


def regex_dfa(expression, alphabet=ALPHABET):
    return NFA.from_regex(expression, input_symbols=alphabet).determinize()


def avoid(pattern):
    """Automate de l'absence du facteur pattern."""
    contains = regex_dfa(f"(a|b)*{pattern}(a|b)*")
    return contains.complement(minify=True)


def ex21():
    print("\nTD 21 — produit, différence et complément")
    a, b = modulo(2), modulo(3)
    both = a.intersection(b)
    only = a.difference(b)
    assert both.is_equivalent(modulo(6))
    for w in ["", "aa", "aaa", "aabaabaa", "aaaaaa"]:
        print(repr(w), "intersection :", both.accepts(w),
              "différence :", only.accepts(w),
              "complément intersection :", both.complement().accepts(w))
    print("États du produit :", len(both.states))
    return both


def ex29():
    print("\nTD 29.4 — inclusion de deux langages")
    l1 = avoid("abaa").intersection(modulo(2))
    l2 = avoid("aba").intersection(modulo(4))
    assert l2.is_included_in(l1)
    assert l2.difference(l1).is_empty()
    print("L2 inclus dans L1 :", True)
    print("L1 inclus dans L2 :", l1.is_included_in(l2))
    return l2.minimize()


def ex30():
    print("\nTD 30 — langages préfixe-clos")
    yes = avoid("aba")
    no = regex_dfa("ab")
    assert yes.is_prefix_closed()
    assert not no.is_prefix_closed()
    print("Mots sans aba :", yes.is_prefix_closed())
    print("Langage {ab} :", no.is_prefix_closed())
    print("Plus grand sous-langage préfixe-clos de {ab} vide :",
          no.prefix_closed_sublanguage().is_empty())
    return yes


def ex36():
    print("\nTD 36.3 — déterminiser et minimiser l'automate C")
    n = NFA(
        states={1, 2, 3, 4, 5, 6}, input_symbols=ALPHABET,
        transitions={
            1: {"a": {2}},
            2: {"a": {3, 4}, "b": {5, 6}},
            3: {"a": {2}}, 4: {"b": {2}},
            5: {"a": {2}}, 6: {"b": {2}},
        },
        initial_state=1, final_states={2},
    )
    d = n.determinize()
    m = d.minimize()
    assert m.is_minimal() and d.is_equivalent(m)
    assert m.is_isomorphic_to(n.brzozowski_minimize())
    print("Nombre d'états : AFN", len(n.states), "AFD", len(d.states),
          "minimal", len(m.states))
    d.print_pair_table(show_round=True)
    return m


def ex39():
    print("\nTD 39.1–2 — quotients à gauche et à droite")
    d = regex_dfa("ab*")
    left = d.left_quotient_word("a")
    right = d.right_quotient_word("b")
    assert left.is_equivalent(regex_dfa("b*"))
    assert right.is_equivalent(d)
    print("a^-1 L =", left.to_regex())
    print("L / b =", right.to_regex())
    return left


def ex41():
    print("\nTD 41 — table 8.1a : supprimer epsilon et déterminiser")
    n = NFA(
        states={0, 1, 2, 3, 4}, input_symbols=ALPHABET,
        transitions={
            0: {"": {1, 3}}, 1: {"a": {2}},
            2: {"": {4}, "b": {1}}, 3: {"a": {4}},
            4: {"b": {3}},
        },
        initial_state=0, final_states={4},
    )
    print("Fermeture de 0 :", sorted(n.epsilon_closure(0)))
    without = n.remove_epsilon_transitions()
    direct = n.determinize()
    indirect = without.determinize()
    assert all("" not in row for row in without.transitions.values())
    assert direct.is_equivalent(indirect)
    print("Transitions sans epsilon :", without.transitions)
    print("Méthodes directe et indirecte équivalentes :", True)
    print("Mots les plus courts :", n.shortest_words())
    return direct.residual_automaton()


def ex44():
    print("\nTD 44 — langage miroir (illustration de la construction)")
    n = NFA.from_regex("ab*", input_symbols=ALPHABET)
    reverse = n.reverse()
    assert reverse.determinize().is_equivalent(regex_dfa("b*a"))
    print("Miroir de ab* :", reverse.to_regex_arden())
    return reverse


def ex45():
    print("\nTD 45.2–3 — étoile, union et inclusion")
    a = NFA.from_regex("a", input_symbols=ALPHABET)
    b = NFA.from_regex("b", input_symbols=ALPHABET)
    left = a.kleene_star().union(b.kleene_star()).determinize()
    right = a.union(b).kleene_star().determinize()
    assert left.is_included_in(right)
    assert not right.is_included_in(left)
    assert right.accepts("ab") and not left.accepts("ab")
    print("Inclusion stricte ; contre-exemple à l'égalité : ab")
    return right.minimize()


def ex48():
    print("\nTD 48.1–3 — lois algébriques (R=a, S=b)")
    for lhs, rhs, expected in [
        ("(()|a)*", "a*", True),
        ("(()|a)a*", "a*", True),
        ("(a|b)*", "a*|b*", False),
    ]:
        equivalent = regex_dfa(lhs).is_equivalent(regex_dfa(rhs))
        assert equivalent == expected
        print(lhs, "≡", rhs, ":", equivalent)
    print("Simplification de (()|a)* :", regex_to_string(simplify(parse_regex("(()|a)*"))))
    return regex_dfa("(a|b)*")


def ex50():
    print("\nTD 50 — figure 10.2a : automate des mots sans aba")
    d = DFA(
        states={0, 1, 2, 3}, input_symbols=ALPHABET,
        transitions={
            0: {"a": 1, "b": 0}, 1: {"a": 1, "b": 2},
            2: {"a": 3, "b": 0}, 3: {"a": 3, "b": 3},
        },
        initial_state=0, final_states={0, 1, 2},
    )
    for method in ["to_regex", "to_regex_arden", "to_regex_optimum",
                   "to_regex_arden_optimum", "to_regex_native"]:
        expression = getattr(d, method)()
        print(method, ":", expression)
        assert expression is not None
        if method == "to_regex_native":
            # Le parser natif peut utiliser des opérateurs supplémentaires.
            rebuilt_native = NativeNFA.from_regex(expression, input_symbols=ALPHABET)
            rebuilt = NFA(**rebuilt_native.input_parameters).determinize()
        else:
            rebuilt = regex_dfa(expression)
        assert d.is_equivalent(rebuilt)
    return d


def ex51():
    print("\nTD 51.1–3 — Thompson (pas les dérivées syntaxiques)")
    for expression in ["ab", "a*b", "(a|b)*a*b*"]:
        n = NFA.from_regex(expression, input_symbols=ALPHABET)
        d = n.determinize().minimize()
        print(expression, ":", len(n.states), "états Thompson ;",
              len(d.states), "états minimaux")
        print("  Mots minimaux :", d.shortest_words())
    return NFA.from_regex("a*b", input_symbols=ALPHABET)


def ex70():
    print("\nTD 70 — modèle réduit : une boisson, sans annulation ni rendu")
    user = NFA(
        states={"u0", "u1", "u2", "u3"}, input_symbols={"p", "b", "r"},
        transitions={
            "u0": {"p": {"u1"}}, "u1": {"b": {"u2"}},
            "u2": {"r": {"u3"}}, "u3": {},
        }, initial_state="u0", final_states={"u3"},
    )
    machine = NFA(
        states={"m0", "m1", "m2", "m3"}, input_symbols={"p", "b", "c"},
        transitions={
            "m0": {"p": {"m1"}}, "m1": {"b": {"m2"}},
            "m2": {"c": {"m3"}}, "m3": {},
        }, initial_state="m0", final_states={"m3"},
    )
    system = user.synchronized_product(machine)
    assert system.shortest_words() == ["pbcr", "pbrc"]
    print("Exécutions terminales :", system.shortest_words())
    print("Couples accessibles :", sorted(system.states))
    # Ce premier modèle autorise r avant c : propriété violée.
    good = regex_dfa("pbcr", system.input_symbols)
    assert not system.determinize().is_included_in(good)
    print("Récupération avant café possible :", system.accepts("pbrc"))
    # Synchroniser r avec la machine, une fois la boisson prête.
    fixed_machine = NFA(
        states={"m0", "m1", "m2", "m3", "m4"},
        input_symbols={"p", "b", "c", "r"},
        transitions={
            "m0": {"p": {"m1"}}, "m1": {"b": {"m2"}},
            "m2": {"c": {"m3"}}, "m3": {"r": {"m4"}}, "m4": {},
        }, initial_state="m0", final_states={"m4"},
    )
    fixed = user.synchronized_product(fixed_machine)
    assert fixed.determinize().is_equivalent(good)
    print("Après correction, seules les exécutions pbcr sont acceptées.")
    return fixed


DEMOS = {
    21: ex21, 29: ex29, 30: ex30, 36: ex36, 39: ex39,
    41: ex41, 44: ex44, 45: ex45, 48: ex48, 50: ex50,
    51: ex51, 70: ex70,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exercises", type=int, nargs="*")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    for number in args.exercises or list(DEMOS):
        if number not in DEMOS:
            parser.error(f"Exercice inconnu : {number}")
        result = DEMOS[number]()
        if args.render:
            directory = Path("demo_outputs")
            directory.mkdir(exist_ok=True)
            result.svg(directory / f"td{number}.svg")
            if number == 21:
                (directory / "td21_animation.html").write_text(
                    result.animate("aaaaaa"), encoding="utf-8"
                )
    print("\nDémonstrations terminées.")


if __name__ == "__main__":
    main()
