from typing import Hashable, FrozenSet


class GraphMixin:

    """Opérations sur le graphe des automates finis."""

    def successors_graph(
        self, state: Hashable
    ) -> FrozenSet[Hashable]:
        """
        Calcule l'ensemble des successeurs directs d'un état.

        Paramètre :
            state : état dont on cherche les successeurs.

        Précondition :
            state appartient à l'ensemble des états de l'automate.

        Postcondition :
            Renvoie l'ensemble immuable des états atteignables
            depuis state en empruntant une seule transition.

        Complexité temporelle :
            O(|E|), où E est l'ensemble des transitions.
        """
        
        successors = set()

        for source, target, symbol in self.iter_transitions():
            if source == state:
                successors.add(target)

        return frozenset(successors)

    def predecessors_graph(
        self, state: Hashable
    ) -> FrozenSet[Hashable]:
        """
        Calcule l'ensemble des prédécesseurs directs d'un état.

        Paramètre :
            state : état dont on cherche les prédécesseurs.

        Précondition :
            state appartient à l'ensemble des états de l'automate.

        Postcondition :
            Renvoie l'ensemble immuable des états depuis lesquels
            state est atteignable en empruntant une seule transition.

        Complexité temporelle :
            O(|E|), où E est l'ensemble des transitions.
        """
        predecessors = set()

        for source, target, symbol in self.iter_transitions():
            if target == state:
                predecessors.add(source)

        return frozenset(predecessors)