from collections import deque
from typing import Hashable, FrozenSet, Optional


class AccessibilityMixin:
    """Opérations d'accessibilité sur les automates finis."""

    def reachable_states(
        self, state: Hashable
    ) -> FrozenSet[Hashable]:
        """
        Calcule les états atteignables depuis un état donné.

        Paramètre :
            state : état de départ du parcours.

        Précondition :
            state appartient à l'ensemble des états de l'automate.

        Postcondition :
            Renvoie l'ensemble immuable des états atteignables
            depuis state, y compris state lui-même.

        Complexité temporelle :
            Celle du parcours BFS.
        """
        return frozenset(self.bfs(state))

    def accessible_states(self) -> FrozenSet[Hashable]:
        """
        Calcule l'ensemble des états accessibles de l'automate.

        Postcondition :
            Renvoie l'ensemble immuable des états atteignables
            depuis l'état initial.

        Complexité temporelle :
            Celle du parcours BFS.
        """
        return self.reachable_states(self.initial_state)
    


    def is_accessible(
        self, state: Optional[Hashable] = None
    ) -> bool:
        """
        Vérifie l'accessibilité d'un état ou de l'automate.

        Paramètre :
            state : état à vérifier, facultatif.

        Précondition :
            state appartient aux états de l'automate
            ou vaut None.

        Postcondition :
            Si state vaut None, renvoie True si tous
            les états sont accessibles.
            Sinon, renvoie True si state est accessible.

        Complexité temporelle :
            Celle du calcul des états accessibles.
        """
        if state is None:
            return self.accessible_states() == self.states

        if state not in self.states:
            raise ValueError("État inexistant.")

        return state in self.accessible_states()
    
    

    def coaccessible_states(self) -> FrozenSet[Hashable]:
        """
        Calcule l'ensemble des états coaccessibles de l'automate.

        Postcondition :
            Renvoie l'ensemble immuable des états depuis
            lesquels au moins un état final est atteignable.

        Complexité temporelle :
            O(|Q| * (1 + |E|)), où Q est l'ensemble des états
            et E l'ensemble des transitions.
        """
        visited = set(self.final_states)
        queue = deque(self.final_states)

        while queue:
            current = queue.popleft()

            for predecessor in self.predecessors_graph(current):
                if predecessor not in visited:
                    visited.add(predecessor)
                    queue.append(predecessor)

        return frozenset(visited)

    def is_coaccessible(
        self, state: Optional[Hashable] = None
    ) -> bool:
        """
        Vérifie la coaccessibilité d'un état ou de l'automate.

        Paramètre :
            state : état à vérifier, facultatif.

        Précondition :
            state appartient aux états de l'automate
            ou vaut None.

        Postcondition :
            Si state vaut None, renvoie True si tous
            les états sont coaccessibles.
            Sinon, renvoie True si state est coaccessible.

        Complexité temporelle :
            Celle du calcul des états coaccessibles.
        """
        if state is None:
            return self.coaccessible_states() == self.states

        if state not in self.states:
            raise ValueError("État inexistant.")

        return state in self.coaccessible_states()
    

    def useful_states(self) -> FrozenSet[Hashable]:
        """
        Calcule l'ensemble des états utiles de l'automate.

        Postcondition :
            Renvoie l'intersection des ensembles des états
            accessibles et coaccessibles.

        Complexité temporelle :
            Celle du calcul des états accessibles et
            coaccessibles.
        """
        return (
            self.accessible_states()
            & self.coaccessible_states()
        )

    def is_trim(self) -> bool:
        """
        Vérifie si l'automate est émondé.

        Postcondition :
            Renvoie True si tous les états de l'automate
            sont utiles, False sinon.

        Complexité temporelle :
            Celle du calcul des états utiles.
        """
        return self.useful_states() == self.states
    
    
    def trim(self):

        """
        Construit l'automate émondé associé à l'automate courant.

        Postcondition :
            Renvoie un nouvel automate contenant uniquement
            les états utiles et les transitions entre eux.

            Le langage reconnu reste inchangé.
            L'automate initial reste inchangé.

            Si le langage est vide, renvoie un automate
            réduit à un état initial non final.

        Complexité temporelle :
            Celle du calcul des états utiles et de la
            construction du sous-automate induit.
        """
        
        states = self.useful_states()

        # Cas particulier du langage vide.
        if not states:
            states = frozenset({self.initial_state})

        return self.induced_subautomaton(states)