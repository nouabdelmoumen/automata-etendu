from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class WordMixin:
    """Reconnaissance de mots par un automate fini."""

    def accepts(self, word: str) -> bool:
        """
        Teste si un mot appartient au langage reconnu
        par l'automate.

        Paramètres :
            word : mot à reconnaître.

        Précondition :
            L'automate est un DFA ou un NFA valide.
            word est une chaîne de caractères.

        Postcondition :
            Renvoie True si le mot appartient au
            langage reconnu, False sinon.

            L'automate initial reste inchangé.

        Complexité temporelle et spatiale :
            Dépend de l'algorithme natif accepts_input().
        """

        if not isinstance(self, (DFA, NFA)):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        return self.accepts_input(word)