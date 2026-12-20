from typing import Dict, Tuple, Hashable, Set, Optional, Iterable

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from ...regex.ast import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    union,
    concat,
    star,
    regex_to_string,
)


ArdenCoefficients = Dict[Tuple[Hashable, Hashable], Regex]
ArdenConstants = Dict[Hashable, Regex]


class ArdenMixin:
    """
    Conversion d'un automate fini en expression régulière
    par résolution d'un système d'équations de langages
    à l'aide du lemme d'Arden.
    """

    def _arden_build_system(
        self,
    ) -> Tuple[Set[Hashable], ArdenCoefficients, ArdenConstants]:
        """
        Construit le système d'équations X = RX U B.

        Précondition :
            L'automate est un DFA ou un NFA.

        Postcondition :
            R contient les coefficients des inconnues.
            B contient les termes constants.
            L'automate reste inchangé.

        Complexité temporelle : O(n + t).
        """

        if not isinstance(self, (DFA, NFA)):
            raise TypeError(
                "L'automate doit être un DFA ou un NFA."
            )

        states = set(self.states)

        R: ArdenCoefficients = {}
        B: ArdenConstants = {}

        for source, target, symbol in self.iter_transitions():

            if symbol == "":
                expression = Epsilon()
            else:
                expression = Symbol(symbol)

            key = (source, target)

            R[key] = union(
                R.get(key, Empty()),
                expression,
            )

        for state in states:

            if state in self.final_states:
                B[state] = Epsilon()
            else:
                B[state] = Empty()

        return states, R, B


    @staticmethod
    def _arden_eliminate_variable(
        states: Set[Hashable],
        R: ArdenCoefficients,
        B: ArdenConstants,
        state: Hashable,
    ) -> None:
        """
        Élimine une inconnue du système par le lemme
        d'Arden et substitution.

        Précondition :
            state appartient à states.

        Postcondition :
            L'inconnue state est supprimée du système.
            La plus petite solution des inconnues restantes
            est conservée.

        Complexité temporelle : O(m²) opérations sur l'AST,
            où m est le nombre d'inconnues restantes.
        """

        remaining = states - {state}

        loop = star(
            R.get((state, state), Empty())
        )

        for source in remaining:

            incoming = R.get(
                (source, state),
                Empty(),
            )

            if isinstance(incoming, Empty):
                continue

            factor = concat(incoming, loop)

            for target in remaining:

                outgoing = R.get(
                    (state, target),
                    Empty(),
                )

                if isinstance(outgoing, Empty):
                    continue

                direct = R.get(
                    (source, target),
                    Empty(),
                )

                R[(source, target)] = union(
                    direct,
                    concat(factor, outgoing),
                )

            B[source] = union(
                B[source],
                concat(factor, B[state]),
            )

        for other in states:

            R.pop((other, state), None)
            R.pop((state, other), None)

        B.pop(state)

        states.remove(state)

    def _arden_ast(
    self,
    elimination_order: Optional[Iterable[Hashable]] = None,
    ) -> Regex:
        """
        Résout le système d'équations de langages
        à l'aide du lemme d'Arden.

        Paramètre :
            elimination_order : ordre d'élimination des inconnues.
                Si None, utilise l'ordre lexicographique,
                en excluant l'état initial.

        Préconditions :
            L'automate est un DFA ou un NFA.
            Si elimination_order n'est pas None, il contient
            exactement tous les états sauf l'état initial,
            chacun une seule fois.

        Postconditions :
            Renvoie un AST représentant le langage reconnu
            par l'automate.
            Respecte l'ordre d'élimination fourni.
            L'inconnue associée à l'état initial est résolue
            en dernier.
            L'automate reste inchangé.

        Complexité temporelle :
            O(n³ + t) opérations sur l'AST.

        Complexité spatiale :
            O(n²) pour les coefficients et les constantes.
            O(n³ + t) pour les noeuds de l'AST partagé
            dans le pire cas.
        """

        states, R, B = self._arden_build_system()

        initial = self.initial_state

        if elimination_order is None:

            elimination_order = sorted(
            states - {initial},
            key=str,
            )

        for state in elimination_order:

            self._arden_eliminate_variable(
                states,
                R,
                B,
                state,
            )

        return concat(
            star(R.get((initial, initial), Empty())),
            B[initial],
        )


    def to_regex_arden(self) -> Optional[str]:
        """
        Convertit l'automate en expression régulière
        par résolution du système d'équations de langages.

        Postcondition :
            Renvoie une expression régulière équivalente.
            Renvoie None si le langage est vide.
            L'automate reste inchangé.
        """

        expression = self._arden_ast()

        return regex_to_string(expression)

