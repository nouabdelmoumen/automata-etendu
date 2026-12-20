from typing import Hashable, FrozenSet, Set, List


class SCCMixin:
    """
    Calcule les composantes fortement connexes
    du graphe de transition de l'automate
    à l'aide de l'algorithme de Kosaraju.

    Complexité temporelle : O(|Q| + |E|).
    Complexité spatiale : O(|Q| + |E|).
    """

    def _dfs_finish(
        self,
        state: Hashable,
        visited: Set[Hashable],
        order: List[Hashable],
    ) -> None:
        """
        Effectue un parcours en profondeur du graphe original.

        Paramètres :
            state : état courant.
            visited : ensemble des états déjà visités.
            order : liste des états par ordre de fin
                    d'exploration.

        Précondition :
            state appartient aux états de l'automate
            et n'a pas encore été visité.

        Postcondition :
            Les états nouvellement visités sont ajoutés
            à order après l'exploration de leurs successeurs.

        Complexité temporelle :
            O(|Q| * (1 + |E|)) dans le pire cas.
        """
        visited.add(state)

        for successor in self.successors_graph(state):
            if successor not in visited:
                self._dfs_finish(successor, visited, order)

        order.append(state)

    def _dfs_reverse(
        self,
        state: Hashable,
        visited: Set[Hashable],
        component: Set[Hashable],
    ) -> None:
        """
        Effectue un parcours en profondeur du graphe inversé.

        Paramètres :
            state : état courant.
            visited : ensemble des états déjà visités.
            component : ensemble des états découverts
                        pendant ce parcours.

        Précondition :
            state appartient aux états de l'automate
            et n'a pas encore été visité.

        Postcondition :
            Les états nouvellement atteints par le parcours
            inverse sont ajoutés à visited et component.

        Complexité temporelle :
            O(|Q| * (1 + |E|)) dans le pire cas.
        """
        visited.add(state)
        component.add(state)

        for predecessor in self.predecessors_graph(state):
            if predecessor not in visited:
                self._dfs_reverse(
                    predecessor, visited, component
                )

    def strongly_connected_components(
        self,
    ) -> FrozenSet[FrozenSet[Hashable]]:
        """
        Calcule les composantes fortement connexes
        par l'algorithme de Kosaraju.

        Postcondition :
            Renvoie un ensemble immuable de composantes
            fortement connexes.

            Chaque état appartient à une unique composante.
            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| * (1 + |E|)) avec notre représentation
            actuelle des successeurs et prédécesseurs.
        """
        visited = set()
        order = []

        # Premier parcours : graphe original.
        for state in self.states:
            if state not in visited:
                self._dfs_finish(state, visited, order)

        visited = set()
        components = set()

        # Second parcours : graphe inversé.
        for state in reversed(order):
            if state not in visited:
                component = set()

                self._dfs_reverse(
                    state, visited, component
                )

                components.add(frozenset(component))

        return frozenset(components)

    def is_strongly_connected(self) -> bool:
        """
        Vérifie si l'automate est fortement connexe.

        Postcondition :
            Renvoie True si l'automate possède exactement
            une composante fortement connexe, False sinon.

        Complexité temporelle :
            Celle du calcul des composantes fortement
            connexes.
        """
        return len(self.strongly_connected_components()) == 1