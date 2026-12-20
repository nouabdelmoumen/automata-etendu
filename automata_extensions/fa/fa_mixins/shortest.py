from itertools import islice
from typing import (
    Dict, FrozenSet, Hashable,
    Iterator, List, Optional, Tuple
)

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


Configuration = FrozenSet[Hashable]

ShortestDAG = Dict[
    Configuration,
    Dict[str, Configuration]
]


class ShortestWordsMixin:
    """Recherche des mots acceptés de longueur minimale."""

    def _shortest_successor(
        self,
        configuration: Configuration,
        symbol: str
    ) -> Configuration:
        """
        Calcule la configuration obtenue après lecture
        d'un symbole.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie l'ensemble des états atteignables
            après lecture du symbole et fermeture epsilon.
        """

        if isinstance(self, DFA):

            state = next(iter(configuration))
            outgoing = self.transitions[state]

            if symbol not in outgoing:
                return frozenset()

            return frozenset({outgoing[symbol]})

        successors = set()

        for state in configuration:

            successors.update(
                self.transitions[state].get(symbol, ())
            )

        return self.epsilon_closure_of_set(
            frozenset(successors)
        )
    
    def _shortest_dag(
        self
    ) -> Tuple[Configuration, ShortestDAG, int]:
        """
        Construit le DAG des chemins acceptants minimaux.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie la configuration initiale, le DAG
            des chemins acceptants minimaux et leur longueur.

            La longueur vaut -1 si le langage est vide.
            L'automate initial reste inchangé.
        """

        if not isinstance(self, (DFA, NFA)):
            raise TypeError(
                "L'automate doit être un DFA ou un NFA."
            )

        initial = frozenset({self.initial_state})

        if isinstance(self, NFA):
            initial = self.epsilon_closure_of_set(initial)

        alphabet = sorted(self.input_symbols)

        distances = {initial: 0}
        levels = [[initial]]

        dag = {}

        depth = 0

        # Phase 1 : exploration par niveaux.
        while levels[depth]:

            current_level = levels[depth]

            accepting = {
                configuration
                for configuration in current_level
                if configuration & self.final_states
            }

            # Premier niveau acceptant.
            if accepting:
                break

            next_level = []

            for configuration in current_level:

                dag[configuration] = {}

                for symbol in alphabet:

                    successor = self._shortest_successor(
                        configuration, symbol
                    )

                    if not successor:
                        continue

                    if successor not in distances:

                        distances[successor] = depth + 1
                        next_level.append(successor)

                    if distances[successor] == depth + 1:

                        dag[configuration][symbol] = successor

            if not next_level:
                return initial, {}, -1

            levels.append(next_level)
            depth += 1

        # Phase 2 : filtrage des chemins non acceptants.
        useful = accepting

        filtered_dag = {}

        for level in reversed(levels[:-1]):

            for configuration in level:

                outgoing = {
                    symbol: successor
                    for symbol, successor
                    in dag[configuration].items()
                    if successor in useful
                }

                if outgoing:

                    filtered_dag[configuration] = outgoing
                    useful.add(configuration)

        return initial, filtered_dag, depth
    
    def iter_shortest_words(self) -> Iterator[str]:
        """
        Génère les mots acceptés de longueur minimale.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Produit chaque mot minimal une seule fois,
            dans l'ordre lexicographique.

            Ne construit pas la liste complète des mots.
            Ne produit aucun mot si le langage est vide.
            L'automate initial reste inchangé.
        """

        initial, dag, depth = self._shortest_dag()

        if depth == -1:
            return

        if depth == 0:
            yield ""
            return

        # Parcours itératif du DAG.
        prefix = []

        stack = [
            iter(dag[initial].items())
        ]

        while stack:

            try:
                symbol, successor = next(stack[-1])

            except StopIteration:

                stack.pop()

                if prefix:
                    prefix.pop()

                continue

            prefix.append(symbol)

            if len(prefix) == depth:

                yield "".join(prefix)
                prefix.pop()

            else:

                stack.append(
                    iter(dag[successor].items())
                )

    def shortest_words(
        self,
        limit: Optional[int] = None
    ) -> List[str]:
        """
        Renvoie les mots acceptés de longueur minimale.

        Paramètres :
            limit : nombre maximal de mots à retourner.
                    None signifie aucune limite.

        Précondition :
            limit est None ou un entier positif ou nul.

        Postcondition :
            Renvoie les mots minimaux dans l'ordre
            lexicographique, sans doublons.

            Renvoie une liste vide si le langage est vide
            ou si limit vaut 0.
        """

        if limit is None:
            return list(self.iter_shortest_words())

        if not isinstance(limit, int):
            raise TypeError("limit doit être un entier.")

        if limit < 0:
            raise ValueError("limit doit être positif ou nul.")

        if limit == 0:
            return []

        return list(
            islice(self.iter_shortest_words(), limit)
        )