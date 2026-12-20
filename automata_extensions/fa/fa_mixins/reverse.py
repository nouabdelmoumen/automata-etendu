from typing import TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class ReverseMixin:
    """Construction de l'automate miroir."""

    def reverse(self) -> "ExtendedNFA":
        """
        Construit l'automate reconnaissant le miroir
        du langage de l'automate initial.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedNFA
            reconnaissant le langage miroir.

            Toutes les transitions sont inversées.

            Un nouvel état initial est relié par
            epsilon-transitions aux anciens états
            finaux.

            L'ancien état initial devient l'unique
            état final.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| + |E|), hors validation.

        Complexité spatiale :
            O(|Q| + |E|).
        """
        from ..nfa import ExtendedNFA

        if not isinstance(self, (DFA, NFA)):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        # 1. Copie de l'ensemble des états.
        states = set(self.states)

        # 2. Création d'un nouvel état initial.
        initial_state = "reverse_initial"
        i = 0

        while initial_state in states:
            i += 1
            initial_state = f"reverse_initial_{i}"

        states.add(initial_state)

        # 3. Initialisation des transitions.
        transitions = {
            state: {} for state in states
        }

        # 4. Inversion des transitions.
        for source, target, symbol in self.iter_transitions():
            transitions[target].setdefault(
                symbol, set()
            ).add(source)

        # 5. Ajout des nouvelles epsilon-transitions.
        if self.final_states:
            transitions[initial_state][""] = set(
                self.final_states
            )

        # 6. Construction de l'automate miroir.
        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial_state,
            final_states={self.initial_state},
        )

    def reverse_native(self) -> "ExtendedNFA":
        """
        Construit l'automate miroir en utilisant
        l'algorithme natif d'automata-lib.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedNFA
            reconnaissant le langage miroir.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dépend de la conversion éventuelle
            en NFA et de l'algorithme natif reverse.
        """
        from ..nfa import ExtendedNFA

        if isinstance(self, DFA):
            nfa = NFA.from_dfa(self)

        elif isinstance(self, NFA):
            nfa = self

        else:
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        result = NFA.reverse(nfa)

        return ExtendedNFA(
            states=result.states,
            input_symbols=result.input_symbols,
            transitions=result.transitions,
            initial_state=result.initial_state,
            final_states=result.final_states,
        )