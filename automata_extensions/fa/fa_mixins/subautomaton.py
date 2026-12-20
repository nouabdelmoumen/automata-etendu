from typing import Hashable, FrozenSet

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class SubautomatonMixin:
    """Construction de sous-automates induits."""

    def induced_subautomaton(
        self, states: FrozenSet[Hashable]
    ):
        """
        Construit le sous-automate induit par un ensemble d'états.

        Paramètre :
            states : ensemble des états à conserver.

        Préconditions :
            states est inclus dans l'ensemble des états
            de l'automate.
            states contient l'état initial.

        Postcondition :
            Renvoie un nouvel automate contenant uniquement
            les états de states et les transitions reliant
            ces états.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| + |E|) pour la construction des données,
            hors validation du nouvel automate.
        """
        states = frozenset(states)

        if not states.issubset(self.states):
            raise ValueError("Ensemble d'états invalide.")

        if self.initial_state not in states:
            raise ValueError("L'état initial doit être conservé.")

        transitions = {state: {} for state in states}

        # Conservation des transitions entre les états retenus.
        if isinstance(self, DFA):

            for source, target, symbol in self.iter_transitions():
                if source in states and target in states:
                    transitions[source][symbol] = target

            return self.__class__(
                states=states,
                input_symbols=self.input_symbols,
                transitions=transitions,
                initial_state=self.initial_state,
                final_states=self.final_states & states,
                allow_partial=True,
            )

        elif isinstance(self, NFA):

            for source, target, symbol in self.iter_transitions():
                if source in states and target in states:
                    transitions[source].setdefault(
                        symbol, set()
                    ).add(target)

            return self.__class__(
                states=states,
                input_symbols=self.input_symbols,
                transitions=transitions,
                initial_state=self.initial_state,
                final_states=self.final_states & states,
            )

        else:
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )