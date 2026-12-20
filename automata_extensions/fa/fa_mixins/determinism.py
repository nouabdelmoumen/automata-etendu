from automata.fa.dfa import DFA
from automata.fa.nfa import NFA


class DeterminismMixin:
    """Vérification du déterminisme des automates."""

    def is_deterministic(self) -> bool:
        """
        Vérifie si l'automate est déterministe.

        Précondition :
            L'automate est un DFA ou un NFA valide.

        Postcondition :
            Renvoie True si l'automate ne possède
            aucune epsilon-transition et si chaque
            couple (état, symbole) possède au plus
            un état successeur.

            Renvoie False sinon.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(1) pour un DFA.

            O(|Q| + |Q| * |Σ|) pour un NFA,
            dans le pire cas.

        Complexité spatiale :
            O(1).
        """
        if isinstance(self, DFA):
            return True

        if not isinstance(self, NFA):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        deterministic = True

        for state in self.states:
            for symbol, targets in self.transitions.get(
                state, {}
            ).items():

                if symbol == "" and targets:
                    deterministic = False

                elif len(targets) > 1:
                    deterministic = False

                if not deterministic:
                    break

            if not deterministic:
                break

        return deterministic