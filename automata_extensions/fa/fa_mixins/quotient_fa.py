from collections import deque
from typing import Dict, Set, Hashable, FrozenSet


class QuotientFAMixin:
    """Algorithmes communs aux quotients par un mot."""

    def _quotient_reverse_transitions(
        self
    ) -> Dict[str, Dict[Hashable, Set[Hashable]]]:
        """
        Construit un index des transitions inverses.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            reverse[a][q] contient les états depuis
            lesquels une transition étiquetée a
            permet d'atteindre q.

        Complexité temporelle et spatiale :
            O(t), avec t le nombre de transitions.
        """

        reverse = {}

        for source, target, symbol in self.iter_transitions():

            reverse.setdefault(symbol, {}).setdefault(
                target, set()
            ).add(source)

        return reverse

    @staticmethod
    def _quotient_reverse_epsilon_closure(
        states: Set[Hashable],
        reverse: Dict[str, Dict[Hashable, Set[Hashable]]]
    ) -> Set[Hashable]:
        """
        Calcule la fermeture epsilon inverse d'un
        ensemble d'états.

        Postcondition :
            Renvoie les états pouvant atteindre un
            état de states uniquement par des
            epsilon-transitions.

        Complexité temporelle :
            O(n + t_epsilon).

        Complexité spatiale :
            O(n).
        """

        closure = set(states)
        queue = deque(states)

        epsilon_transitions = reverse.get("", {})

        while queue:

            current = queue.popleft()

            for predecessor in epsilon_transitions.get(
                current, ()
            ):

                if predecessor not in closure:

                    closure.add(predecessor)
                    queue.append(predecessor)

        return closure

    def _quotient_final_states(
        self,
        word: str
    ) -> FrozenSet[Hashable]:
        """
        Calcule les états finaux du quotient à droite.

        Précondition :
            word est une chaîne de caractères.

        Postcondition :
            Renvoie les états depuis lesquels la
            lecture de word permet d'atteindre un
            ancien état final.

        Complexité temporelle :
            O((m + 1)(n + t)).

        Complexité spatiale :
            O(n + t).
        """

        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne.")

        if word == "":
            return self.final_states

        if any(
            symbol not in self.input_symbols
            for symbol in word
        ):
            return frozenset()

        reverse = self._quotient_reverse_transitions()

        current = self._quotient_reverse_epsilon_closure(
            set(self.final_states), reverse
        )

        for symbol in reversed(word):

            predecessors = set()

            incoming = reverse.get(symbol, {})

            for state in current:

                predecessors.update(
                    incoming.get(state, ())
                )

            current = self._quotient_reverse_epsilon_closure(
                predecessors, reverse
            )

            if not current:
                break

        return frozenset(current)
    