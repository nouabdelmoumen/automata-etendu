from typing import Dict, Tuple, Hashable, Set, Optional, Iterable

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.fa.gnfa import GNFA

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


RegexTransitions = Dict[Tuple[Hashable, Hashable], Regex]


class RegexMixin:
    """Conversion en expression régulière."""

    def _regex_normalize(
        self
    ) -> Tuple[
        Set[Hashable],
        RegexTransitions,
        Hashable,
        Hashable
    ]:
        """
        Construit une représentation généralisée
        normalisée de l'automate.

        Précondition :
            self est un DFA ou un NFA valide.

        Postcondition :
            L'automate généralisé possède un unique
            état initial sans transition entrante
            et un unique état final sans transition
            sortante.

            Le langage reconnu reste inchangé.

        Complexité temporelle et spatiale :
            O(n + t).
        """

        if not isinstance(self, (DFA, NFA)):
            raise TypeError(
                "L'automate doit être un DFA ou un NFA."
            )

        states = set(self.states)

        initial = "regex_initial"

        while initial in states:
            initial += "_"

        states.add(initial)

        final = "regex_final"

        while final in states:
            final += "_"

        states.add(final)

        transitions = {}

        for source, target, symbol in self.iter_transitions():

            expression = (
                Epsilon() if symbol == ""
                else Symbol(symbol)
            )

            key = (source, target)

            transitions[key] = union(
                transitions.get(key, Empty()),
                expression
            )

        transitions[(initial, self.initial_state)] = Epsilon()

        for state in self.final_states:

            transitions[(state, final)] = Epsilon()

        return states, transitions, initial, final
    
    # Élimination d'un état

    @staticmethod
    def _regex_eliminate_state(
        states: Set[Hashable],
        transitions: RegexTransitions,
        state: Hashable
    ) -> None:
        """
        Elimine un état de la représentation
        généralisée.

        Précondition :
            state appartient à states et n'est
            ni l'état initial ni l'état final.

        Postcondition :
            state et ses transitions sont supprimés.

            Les chemins passant par state sont
            représentés par les nouvelles transitions.

        Complexité :
            O(n²) opérations algébriques.
        """

        remaining = states - {state}

        loop = star(
            transitions.get((state, state), Empty())
        )

        for source in remaining:

            incoming = transitions.get(
                (source, state), Empty()
            )

            if isinstance(incoming, Empty):
                continue

            for target in remaining:

                outgoing = transitions.get(
                    (state, target), Empty()
                )

                if isinstance(outgoing, Empty):
                    continue

                direct = transitions.get(
                    (source, target), Empty()
                )

                indirect = concat(
                    concat(incoming, loop),
                    outgoing
                )

                transitions[(source, target)] = union(
                    direct, indirect
                )

        for other in states:

            transitions.pop((other, state), None)
            transitions.pop((state, other), None)

        states.remove(state)


    def _regex_elimination_ast(
    self,
    elimination_order: Optional[Iterable[Hashable]] = None,
    ) -> Regex:
    
        """
        Convertit l'automate en expression régulière par
        élimination successive des états.

        Paramètre :
            elimination_order : ordre d'élimination des états.
                Si None, utilise l'ordre lexicographique.

        Préconditions :
            L'automate est un DFA ou un NFA.
            Si elimination_order n'est pas None, il contient
            exactement tous les états de l'automate,
            chacun une seule fois.

        Postconditions :
            Renvoie un AST représentant le langage reconnu
            par l'automate.
            Respecte l'ordre d'élimination fourni.
            L'automate reste inchangé.

        Complexité temporelle :
            O(n³ + t) opérations sur l'AST.

        Complexité spatiale :
            O(n²) pour le dictionnaire des transitions.
            O(n³ + t) pour les noeuds de l'AST partagé
            dans le pire cas.
        """

        states, transitions, initial, final = (
            self._regex_normalize()
        )

        if elimination_order is None:

            elimination_order = sorted(
                self.states,
                key=str,
            )

        for state in elimination_order:

            self._regex_eliminate_state(
                states,
                transitions,
                state
            )

        return transitions.get(
            (initial, final),
            Empty()
        )
    
    def to_regex(self) -> Optional[str]:
        """
        Convertit l'automate en expression régulière
        par élimination d'états.

        Précondition :
            self est un DFA ou un NFA valide.

        Postcondition :
            Renvoie une expression régulière
            reconnaissant le même langage.

            Renvoie None si le langage est vide.

            Renvoie "()" si le langage contient
            uniquement le mot vide.

            L'automate initial reste inchangé.
        """

        expression = self._regex_elimination_ast()

        return regex_to_string(expression)
    
    def to_regex_native(self) -> Optional[str]:
        """
        Convertit l'automate en expression régulière
        avec l'algorithme natif d'automata-lib.

        Postcondition :
            Renvoie une expression régulière
            équivalente ou None pour le langage vide.
        """

        if isinstance(self, DFA):

            gnfa = GNFA.from_dfa(self)

        elif isinstance(self, NFA):

            gnfa = GNFA.from_nfa(self)

        else:

            raise TypeError(
                "L'automate doit être un DFA ou un NFA."
            )

        return gnfa.to_regex()
    
