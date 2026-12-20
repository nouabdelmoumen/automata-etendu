from typing import TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class BrzozowskiMixin:
    """Minimisation par l'algorithme de Brzozowski."""

    def _reverse_determinize(self) -> "ExtendedDFA":
        """
        Déterminise l'automate miroir sans conserver
        son état initial auxiliaire dans les noms
        des sous-ensembles.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un ExtendedDFA complet et
            accessible reconnaissant le langage
            miroir.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dépend du renversement et de la
            déterminisation.
        """
        from ..dfa import ExtendedDFA

        reversed_nfa = self.reverse()
        dfa = reversed_nfa.determinize()

        auxiliary = reversed_nfa.initial_state

        # Association de chaque sous-ensemble
        # à sa version sans état auxiliaire.
        mapping = {}

        for state in dfa.states:
            mapping[state] = state - {auxiliary}

        states = set(mapping.values())
        transitions = {}
        final_states = set()

        for state in dfa.states:
            new_state = mapping[state]

            transitions[new_state] = {}

            for symbol in dfa.input_symbols:
                successor = dfa.transitions[state][symbol]

                transitions[new_state][symbol] = (
                    mapping[successor]
                )

            if state in dfa.final_states:
                final_states.add(new_state)

        return ExtendedDFA(
            states=states,
            input_symbols=dfa.input_symbols,
            transitions=transitions,
            initial_state=mapping[dfa.initial_state],
            final_states=final_states,
            allow_partial=False,
        )

    def brzozowski_minimize(self) -> "ExtendedDFA":
        """
        Minimise l'automate par double renversement
        et déterminisation.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedDFA
            déterministe, complet, accessible
            et minimal.

            Le langage reconnu est identique
            à celui de l'automate initial.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dépend des deux déterminisations.
            Peut être exponentielle dans le
            pire cas.

        Complexité spatiale :
            Dépend de la taille des automates
            intermédiaires.
        """
        if not isinstance(self, (DFA, NFA)):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        # Premier renversement et déterminisation.
        first_dfa = self._reverse_determinize()

        # Second renversement et déterminisation.
        result = first_dfa._reverse_determinize()

        return result