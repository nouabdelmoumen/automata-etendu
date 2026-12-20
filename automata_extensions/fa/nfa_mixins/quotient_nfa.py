from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class QuotientNFAMixin:
    """Quotients par un mot pour les NFA."""

    def left_quotient_word(
        self,
        word: str
    ) -> "ExtendedNFA":
        """
        Construit le quotient à gauche par word.

        Précondition :
            word est une chaîne de caractères.

        Postcondition :
            Renvoie un ExtendedNFA reconnaissant
            {w | word + w appartient à L(self)}.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O((m + 1)(n + t) + k).

        Complexité spatiale :
            O(n + t + k).
        """

        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne.")

        if word == "":
            return self.copy()

        current = self.epsilon_closure(
            self.initial_state
        )

        for symbol in word:

            if symbol not in self.input_symbols:
                current = frozenset()
                break

            successors = set()

            for state in current:

                successors.update(
                    self.transitions[state].get(symbol, ())
                )

            current = self.epsilon_closure_of_set(
                frozenset(successors)
            )

            if not current:
                break

        states = set(self.states)

        transitions = {
            state: {
                symbol: set(targets)
                for symbol, targets in outgoing.items()
            }
            for state, outgoing in self.transitions.items()
        }

        initial = "quotient_initial"
        index = 0

        while initial in states:

            index += 1
            initial = f"quotient_initial_{index}"

        states.add(initial)

        transitions[initial] = (
            {"": set(current)} if current else {}
        )

        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=self.final_states,
        )
    
    def right_quotient_word(
        self,
        word: str
    ) -> "ExtendedNFA":
        """
        Construit le quotient à droite par word.

        Précondition :
            word est une chaîne de caractères.

        Postcondition :
            Renvoie un ExtendedNFA reconnaissant
            {w | w + word appartient à L(self)}.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O((m + 1)(n + t) + k).

        Complexité spatiale :
            O(n + t + k).
        """

        final_states = self._quotient_final_states(word)

        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=self.transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )
    
