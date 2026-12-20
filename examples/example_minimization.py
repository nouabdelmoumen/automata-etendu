from automata_extensions.fa import ExtendedDFA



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

table = dfa().pair_table()

for pair, distinguishable in table.items():
    p, q = sorted(pair)

    print(p, q, distinguishable)