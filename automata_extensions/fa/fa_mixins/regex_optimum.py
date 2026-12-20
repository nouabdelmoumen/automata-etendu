from itertools import permutations

from typing import (
    Dict,
    Tuple,
    Set,
    Hashable,
    Iterator,
    Optional,
)

from ...regex.ast import (
    Regex,
    Empty,
    regex_to_string,
)

from ...regex.simplify import (
    simplify,
    ast_size,
)


EliminationOrder = Tuple[Hashable, ...]

RegexScore = Tuple[int, int, str]


class RegexOptimumMixin:
    """
    Recherche des expressions régulières compactes
    en combinant plusieurs ordres d'élimination
    et des simplifications algébriques.

    Ne garantit pas une minimalité globale.
    """

    _REGEX_EXHAUSTIVE_LIMIT = 5


    @staticmethod
    def _regex_optimum_state_cost(
        state: Hashable,
        R: Dict[Tuple[Hashable, Hashable], Regex],
    ) -> int:
        """
        Calcule le coût heuristique d'élimination
        d'un état.

        Coût = degré entrant * degré sortant.

        Les boucles ne sont pas comptabilisées.

        Complexité temporelle : O(len(R)).
        """

        incoming = 0
        outgoing = 0

        for (source, target), expression in R.items():

            if isinstance(expression, Empty):
                continue

            if source == target:
                continue

            if target == state:

                incoming += 1

            if source == state:

                outgoing += 1

        return incoming * outgoing


    def _regex_optimum_greedy_order(
        self,
        arden: bool = False,
    ) -> EliminationOrder:
        """
        Construit un ordre glouton d'élimination.

        À chaque étape, choisit l'état de coût minimal,
        puis met à jour le système.

        Postcondition :
            Renvoie un ordre valide d'élimination.
            L'automate reste inchangé.
        """

        if arden:

            states, R, B = self._arden_build_system()

            candidates = states - {self.initial_state}

        else:

            states, R, initial, final = (
                self._regex_normalize()
            )

            candidates = states - {initial, final}

        order = []

        while candidates:

            state = min(
                candidates,
                key=lambda q: (
                    self._regex_optimum_state_cost(q, R),
                    str(q),
                ),
            )

            order.append(state)

            if arden:

                self._arden_eliminate_variable(
                    states,
                    R,
                    B,
                    state,
                )

            else:

                self._regex_eliminate_state(
                    states,
                    R,
                    state,
                )

            candidates.remove(state)

        return tuple(order)


    def _regex_optimum_orders(
        self,
        arden: bool = False,
    ) -> Iterator[EliminationOrder]:
        """
        Génère les ordres candidats.

        Recherche exhaustive si le nombre d'états
        à éliminer est inférieur ou égal au seuil.

        Recherche heuristique dans le cas contraire.

        Chaque ordre est produit au maximum une fois.
        """

        states = set(self.states)

        if arden:

            states.remove(self.initial_state)

        ordered = tuple(sorted(states, key=str))

        if len(ordered) <= self._REGEX_EXHAUSTIVE_LIMIT:

            yield from permutations(ordered)

            return

        candidates = [
            ordered,
            tuple(reversed(ordered)),
        ]

        if not arden:

            initial_last = tuple(
                state
                for state in ordered
                if state != self.initial_state
            ) + (self.initial_state,)

            candidates.append(initial_last)

        candidates.append(
            self._regex_optimum_greedy_order(arden)
        )

        seen: Set[EliminationOrder] = set()

        for order in candidates:

            if order not in seen:

                seen.add(order)

                yield order


    @staticmethod
    def _regex_optimum_score(
        expression: Regex,
    ) -> RegexScore:
        """
        Calcule le score lexicographique d'un AST.

        Critères :
            1. Longueur de l'expression sérialisée.
            2. Nombre de noeuds de l'AST.
            3. Ordre lexicographique de la chaîne.
        """

        text = regex_to_string(expression)

        if text is None:

            return (0, ast_size(expression), "")

        return (
            len(text),
            ast_size(expression),
            text,
        )


    def _regex_optimum_ast(
        self,
        arden: bool = False,
    ) -> Regex:
        """
        Recherche le meilleur AST parmi les
        ordres d'élimination candidats.

        Postcondition :
            Le langage reconnu reste inchangé.
            Le score obtenu est inférieur ou égal
            au score de la méthode habituelle.

        Invariant :
            best est le meilleur AST parmi tous
            les candidats examinés.
        """

        if arden:

            best = self._arden_ast()

        else:

            best = self._regex_elimination_ast()

        best_score = self._regex_optimum_score(best)

        if isinstance(best, Empty):

            return best

        for order in self._regex_optimum_orders(arden):

            if arden:

                expression = self._arden_ast(order)

            else:

                expression = self._regex_elimination_ast(
                    order
                )

            simplified = simplify(expression)

            for candidate in (expression, simplified):

                score = self._regex_optimum_score(
                    candidate
                )

                if score < best_score:

                    best = candidate
                    best_score = score

        return best


    def to_regex_optimum(self) -> Optional[str]:
        """
        Convertit l'automate en expression régulière
        par élimination d'états optimisée.

        Renvoie None si le langage est vide.
        Ne garantit pas une minimalité globale.
        """

        expression = self._regex_optimum_ast(
            arden=False
        )

        return regex_to_string(expression)


    def to_regex_arden_optimum(self) -> Optional[str]:
        """
        Convertit l'automate en expression régulière
        par la méthode d'Arden optimisée.

        Renvoie None si le langage est vide.
        Ne garantit pas une minimalité globale.
        """

        expression = self._regex_optimum_ast(
            arden=True
        )

        return regex_to_string(expression)