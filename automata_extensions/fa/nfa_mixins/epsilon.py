from collections import deque
from typing import FrozenSet, Hashable


class EpsilonMixin:
    """Calcul des epsilon-fermetures des états."""

    def epsilon_closure(
        self,
        state: Hashable,
    ) -> FrozenSet[Hashable]:
        """
        Calcule l'epsilon-fermeture d'un état.

        Paramètre :
            state : état de départ.

        Précondition :
            state appartient à l'ensemble des états.

        Postcondition :
            Renvoie l'ensemble des états accessibles
            depuis state en empruntant uniquement
            des epsilon-transitions.

            L'état state appartient au résultat.
            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| + |E_epsilon|) dans le pire cas.
        """
        return self.epsilon_closure_of_set(
            frozenset({state})
        )

    def epsilon_closure_of_set(
        self,
        states: FrozenSet[Hashable],
    ) -> FrozenSet[Hashable]:
        """
        Calcule l'epsilon-fermeture d'un ensemble
        d'états.

        Paramètre :
            states : ensemble des états de départ.

        Précondition :
            states est un sous-ensemble des états
            de l'automate.

        Postcondition :
            Renvoie l'ensemble des états accessibles
            depuis au moins un état de states en
            empruntant uniquement des
            epsilon-transitions.

            L'ensemble states est inclus dans
            le résultat.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| + |E_epsilon|) dans le pire cas.

        Complexité spatiale :
            O(|Q|).
        """
        states = frozenset(states)

        if not states.issubset(self.states):
            raise ValueError(
                "Ensemble d'états invalide."
            )

        visited = set(states)
        queue = deque(states)

        while queue:
            current = queue.popleft()

            successors = self.transitions.get(
                current, {}
            ).get("", frozenset())

            for successor in successors:
                if successor not in visited:
                    visited.add(successor)
                    queue.append(successor)

        return frozenset(visited)