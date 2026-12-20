from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class ResidualMixin:

    def residual_automaton(self) -> "ExtendedDFA":
        """
        Construit l'automate des résiduels du langage reconnu.

        Précondition :
            L'automate est un AFD valide.

        Postconditions :
            - Retourne un AFD minimal complet.
            - Chaque état représente un résiduel distinct.
            - Les états sont nommés q0, q1, ..., selon
              leur ordre de découverte par BFS.
            - Le langage reconnu reste inchangé.
            - L'automate original reste inchangé.

        Complexité temporelle :
            O(n² + kn³ + k log k).

        Complexité spatiale :
            O(n² + nk + n).

        Avec n le nombre d'états après complétion
        et k la taille de l'alphabet.
        """

        from ..dfa import ExtendedDFA

        # 1. Complétion et minimisation.

        minimal = self.complete().minimize()

        # 2. Initialisation du parcours BFS.

        alphabet = sorted(minimal.input_symbols)

        names = {minimal.initial_state: "q0"}

        queue = deque([minimal.initial_state])

        transitions = {}
        final_states = set()

        # 3. Parcours et renommage des états.

        while queue:

            current = queue.popleft()
            current_name = names[current]

            transitions[current_name] = {}

            if current in minimal.final_states:
                final_states.add(current_name)

            for symbol in alphabet:

                target = minimal.transitions[current][symbol]

                if target not in names:

                    names[target] = f"q{len(names)}"
                    queue.append(target)

                transitions[current_name][symbol] = names[target]

        # 4. Construction de l'automate résiduel.

        return ExtendedDFA(
            states=set(names.values()),
            input_symbols=minimal.input_symbols,
            transitions=transitions,
            initial_state="q0",
            final_states=final_states
        )