from typing import Hashable, Dict

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class CycleMixin:
    """Détection des cycles et analyse du langage."""

    def _detect_cycle(
        self, state: Hashable, colors: Dict[Hashable, int]
    ) -> bool:
        """
        Détecte un cycle par un parcours en profondeur.

        Paramètres :
            state : état courant du parcours.
            colors : dictionnaire des couleurs des états.

        Préconditions :
            state appartient aux états de l'automate.
            colors associe une couleur à chaque état.

        Postcondition :
            Renvoie True si un cycle est détecté,
            False sinon.

        Complexité temporelle :
            O(|Q| * (1 + |E|)) dans le pire cas.
        """
        colors[state] = 1
        cycle = False

        for successor in self.successors_graph(state):

            if colors[successor] == 1:
                cycle = True

            elif colors[successor] == 0:
                cycle = self._detect_cycle(successor, colors)

            if cycle:
                break

        colors[state] = 2

        return cycle

    def has_cycle_from(self, state: Hashable) -> bool:
        """
        Vérifie si un cycle est atteignable depuis un état.

        Paramètre :
            state : état de départ du parcours.

        Précondition :
            state appartient aux états de l'automate.

        Postcondition :
            Renvoie True si un cycle est atteignable
            depuis state, False sinon.

        Complexité temporelle :
            O(|Q| * (1 + |E|)).
        """
        colors = {q: 0 for q in self.states}

        return self._detect_cycle(state, colors)

    def has_cycle(self) -> bool:
        """
        Vérifie si l'automate contient au moins un cycle.

        Postcondition :
            Renvoie True si un cycle existe dans l'automate,
            même s'il est inaccessible depuis l'état initial,
            False sinon.

        Complexité temporelle :
            O(|Q| * (1 + |E|)).
        """
        colors = {q: 0 for q in self.states}
        cycle = False

        for state in self.states:

            if colors[state] == 0:
                cycle = self._detect_cycle(state, colors)

            if cycle:
                break

        return cycle

    def is_empty(self) -> bool:
        """
        Vérifie si le langage reconnu est vide.

        Précondition :
            L'automate est un DFA ou un NFA.

        Postcondition :
            Renvoie True si aucun état final n'est
            accessible depuis l'état initial, False sinon.

        Complexité temporelle :
            Celle du calcul des états accessibles.
        """
        return not (
            self.accessible_states() & self.final_states
        )

    def is_finite(self) -> bool:
        """
        Vérifie si le langage reconnu est fini.

        Précondition :
            L'automate est un DFA ou un NFA.

        Postcondition :
            Renvoie True si le langage contient un nombre
            fini de mots, False sinon.

        Complexité temporelle :
            O(|Q| * |E| * (1 + |E|)) pour la recherche
            des cycles productifs dans le pire cas,
            hors calcul des états utiles et coût des tris.
        """
        if not isinstance(self, (DFA, NFA)):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        useful = self.useful_states()
        infinite = False

        for source, target, symbol in self.iter_transitions():

            if (
                source in useful
                and target in useful
                and symbol != ""
            ):
                if source in self.reachable_states(target):
                    infinite = True

            if infinite:
                break

        return not infinite