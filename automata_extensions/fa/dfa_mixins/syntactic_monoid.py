from collections import deque
from typing import FrozenSet, Tuple


class SyntacticMonoidMixin:

    def syntactic_monoid(self) -> FrozenSet[Tuple[int, ...]]:
        """
        Calcule le monoïde syntaxique du langage reconnu.

        Précondition :
            L'automate est un AFD valide.

        Postconditions :
            - Retourne toutes les transformations distinctes
              induites par les mots sur l'AFD minimal complet.
            - La transformation identité appartient au résultat.
            - Le résultat est fermé par composition.
            - L'automate original reste inchangé.

        Complexité temporelle :
            O(r + kr + mkr + m).

        Complexité spatiale :
            O(r + kr + mr).

        Avec r le nombre d'états de l'automate résiduel,
        k la taille de l'alphabet et m le cardinal du monoïde.

        Ces complexités excluent la construction de
        l'automate résiduel.
        """

        # 1. Construction de l'automate résiduel.

        residual = self.residual_automaton()

        n = len(residual.states)

        states = tuple(f"q{i}" for i in range(n))

        indices = {
            state: index
            for index, state in enumerate(states)
        }

        # 2. Construction des transformations génératrices.

        generators = set()

        for symbol in residual.input_symbols:

            transformation = tuple(
                indices[residual.transitions[state][symbol]]
                for state in states
            )

            generators.add(transformation)

        # 3. Initialisation avec la transformation identité.

        identity = tuple(range(n))

        monoid = {identity}

        queue = deque([identity])

        # 4. Exploration des transformations par BFS.

        while queue:

            current = queue.popleft()

            for generator in generators:

                composition = tuple(
                    generator[current[i]]
                    for i in range(n)
                )

                if composition not in monoid:

                    monoid.add(composition)

                    queue.append(composition)

        # 5. Retour du monoïde syntaxique.

        return frozenset(monoid)