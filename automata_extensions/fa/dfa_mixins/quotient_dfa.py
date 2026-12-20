from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..dfa import ExtendedDFA


class QuotientDFAMixin:
    """Quotients par un mot pour les DFA."""

    def left_quotient_word(
        self,
        word: str
    ) -> "ExtendedDFA":
        """
        Construit le quotient à gauche par word.

        Précondition :
            word est une chaîne de caractères.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            {w | word + w appartient à L(self)}.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(m + n + t + k).

        Complexité spatiale :
            O(n + t + k).
        """

        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne.")

        current = self.initial_state

        for symbol in word:

            outgoing = self.transitions[current]

            if symbol not in outgoing:

                return self.__class__(
                    states=self.states,
                    input_symbols=self.input_symbols,
                    transitions=self.transitions,
                    initial_state=self.initial_state,
                    final_states=frozenset(),
                    allow_partial=self.allow_partial,
                )

            current = outgoing[symbol]

        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=self.transitions,
            initial_state=current,
            final_states=self.final_states,
            allow_partial=self.allow_partial,
        )
    
    def right_quotient_word(
        self,
        word: str
    ) -> "ExtendedDFA":
        """
        Construit le quotient à droite par word.

        Précondition :
            word est une chaîne de caractères.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            {w | w + word appartient à L(self)}.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(n + t + mn + k).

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
            allow_partial=self.allow_partial,
        )