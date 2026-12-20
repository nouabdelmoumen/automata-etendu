from collections import deque
from typing import Hashable, Optional, List


class TraversalMixin:
    """Algorithmes de parcours des automates finis."""

    def bfs(
        self, state: Optional[Hashable] = None
    ) -> List[Hashable]:
        """
        Effectue un parcours en largeur (BFS) de l'automate
        à partir d'un état donné.

        Paramètre :
            state : état de départ du parcours.
                    Par défaut, l'état initial de l'automate.

        Précondition :
            L'état de départ appartient à l'ensemble des états
            de l'automate.

        Postcondition :
            Renvoie la liste des états accessibles depuis
            l'état de départ, dans leur ordre de visite.
            Chaque état apparaît une seule fois.

        Complexité temporelle :
            O(|Q| * (1 + |E|)), hors coût du tri des successeurs,
            où Q est l'ensemble des états et E l'ensemble
            des transitions.
        """
        if state is None:
            state = self.initial_state

        visited = {state}
        queue = deque([state])
        result = []

        while queue:
            current = queue.popleft()
            result.append(current)

            for successor in sorted(
                self.successors_graph(current), key=str
            ):
                if successor not in visited:
                    visited.add(successor)
                    queue.append(successor)

        return result

    def dfs(
        self,
        state: Optional[Hashable] = None,
        recursive: bool = False,
    ) -> List[Hashable]:
        """
        Effectue un parcours en profondeur (DFS) de l'automate
        à partir d'un état donné.

        Le parcours peut être réalisé de manière itérative
        ou récursive.

        Paramètres :
            state : état de départ du parcours.
                    Par défaut, l'état initial de l'automate.

            recursive : True pour un parcours récursif,
                        False pour un parcours itératif.

        Précondition :
            L'état de départ appartient à l'ensemble des états
            de l'automate.

        Postcondition :
            Renvoie la liste des états accessibles depuis
            l'état de départ, dans leur ordre de visite.
            Chaque état apparaît une seule fois.

        Complexité temporelle :
            O(|Q| * (1 + |E|)), hors coût du tri des successeurs,
            où Q est l'ensemble des états et E l'ensemble
            des transitions.
        """
        if state is None:
            state = self.initial_state

        visited = set()
        result = []

        if recursive:

            def visit(current):
                visited.add(current)
                result.append(current)

                for successor in sorted(
                    self.successors_graph(current), key=str
                ):
                    if successor not in visited:
                        visit(successor)

            visit(state)

        else:
            stack = [state]

            while stack:
                current = stack.pop()

                if current not in visited:
                    visited.add(current)
                    result.append(current)

                    for successor in sorted(
                        self.successors_graph(current),
                        key=str,
                        reverse=True,
                    ):
                        if successor not in visited:
                            stack.append(successor)

        return result