from typing import Hashable, Union, TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class LanguageOperationsMixin:
    """Opérations rationnelles sur les automates."""

    @staticmethod
    def _language_components(
        automaton: Union[DFA, NFA],
        tag: Hashable
    ):
        """
        Copie les composants d'un automate en renommant
        ses états et en normalisant ses transitions.

        Paramètres :
            automaton : automate à copier.
            tag : identifiant associé à l'automate.

        Précondition :
            automaton est un DFA ou un NFA valide.
            tag est une valeur hachable.

        Postcondition :
            Renvoie les états, les transitions, l'état
            initial et les états finaux renommés.

            Les transitions sont représentées sous
            forme non déterministe et modifiable.

            L'automate initial reste inchangé.

        Complexité temporelle et spatiale :
            O(n + t), avec n états et t transitions.
        """

        if not isinstance(automaton, (DFA, NFA)):
            raise TypeError(
                "L'automate doit être un DFA ou un NFA."
            )

        names = {
            state: (tag, state)
            for state in automaton.states
        }

        states = set(names.values())

        transitions = {
            state: {} for state in states
        }

        for source, target, symbol in automaton.iter_transitions():

            transitions[names[source]].setdefault(
                symbol, set()
            ).add(names[target])

        initial = names[automaton.initial_state]

        final_states = {
            names[state]
            for state in automaton.final_states
        }

        return states, transitions, initial, final_states
    
    def union(
        self,
        other: Union[DFA, NFA]
    ) -> "ExtendedNFA":
        """
        Construit l'union non déterministe de deux automates.

        Précondition :
            Les deux automates sont des DFA ou NFA valides.

        Postcondition :
            Renvoie un ExtendedNFA reconnaissant
            l'union des deux langages.

            Les automates initiaux restent inchangés.

        Complexité temporelle et spatiale :
            O(n1 + n2 + t1 + t2 + k),
            avec k la taille de l'alphabet union.
        """

        from ..nfa import ExtendedNFA

        q1, t1, i1, f1 = self._language_components(self, 0)
        q2, t2, i2, f2 = self._language_components(other, 1)

        initial = "union_initial"

        states = q1 | q2 | {initial}

        transitions = {**t1, **t2}

        transitions[initial] = {
            "": {i1, i2}
        }

        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols | other.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=f1 | f2,
        )

    union_nfa = union

    def concatenation(
        self,
        other: Union[DFA, NFA]
    ) -> "ExtendedNFA":
        """
        Construit la concaténation de deux automates.

        Précondition :
            Les deux automates sont des DFA ou NFA valides.

        Postcondition :
            Renvoie un ExtendedNFA reconnaissant
            L(self) . L(other).

            Les automates initiaux restent inchangés.

        Complexité temporelle et spatiale :
            O(n1 + n2 + t1 + t2 + k),
            avec k la taille de l'alphabet union.
        """

        from ..nfa import ExtendedNFA

        q1, t1, i1, f1 = self._language_components(self, 0)
        q2, t2, i2, f2 = self._language_components(other, 1)

        states = q1 | q2

        transitions = {**t1, **t2}

        for state in f1:

            transitions[state].setdefault(
                "", set()
            ).add(i2)

        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols | other.input_symbols,
            transitions=transitions,
            initial_state=i1,
            final_states=f2,
        )

    def kleene_star(self) -> "ExtendedNFA":
        """
        Construit l'étoile de Kleene d'un automate.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un ExtendedNFA reconnaissant L(self)*.
            Le mot vide est toujours accepté.

            L'automate initial reste inchangé.

        Complexité temporelle et spatiale :
            O(n + t + k), avec k la taille de l'alphabet.
        """

        from ..nfa import ExtendedNFA

        states, transitions, old_initial, final_states = (
            self._language_components(self, 0)
        )

        initial = "star_initial"

        states.add(initial)

        transitions[initial] = {
            "": {old_initial}
        }

        for state in final_states:

            transitions[state].setdefault(
                "", set()
            ).add(old_initial)

        final_states.add(initial)

        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=final_states,
        )
    
    @staticmethod
    def _as_native_nfa(
        automaton: Union[DFA, NFA]
    ) -> NFA:
        """
        Renvoie une représentation NFA native de l'automate.
        """

        if isinstance(automaton, DFA):
            return NFA.from_dfa(automaton)

        if isinstance(automaton, NFA):
            return NFA(**automaton.input_parameters)

        raise TypeError(
            "L'automate doit être un DFA ou un NFA."
        )
    
    def union_nfa_native(
        self,
        other: Union[DFA, NFA]
    ) -> "ExtendedNFA":
        """Construit l'union par la méthode native."""

        from ..nfa import ExtendedNFA

        first = self._as_native_nfa(self)
        second = self._as_native_nfa(other)

        result = NFA.union(first, second)

        return ExtendedNFA(**result.input_parameters)

    def concatenation_native(
        self,
        other: Union[DFA, NFA]
    ) -> "ExtendedNFA":
        """Construit la concaténation par la méthode native."""

        from ..nfa import ExtendedNFA

        first = self._as_native_nfa(self)
        second = self._as_native_nfa(other)

        result = NFA.concatenate(first, second)

        return ExtendedNFA(**result.input_parameters)

    def kleene_star_native(self) -> "ExtendedNFA":
        """Construit l'étoile de Kleene par la méthode native."""

        from ..nfa import ExtendedNFA

        automaton = self._as_native_nfa(self)

        result = NFA.kleene_star(automaton)

        return ExtendedNFA(**result.input_parameters)
    
