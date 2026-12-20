from typing import List, Tuple, Hashable


class ExecutionMixin:
    """Trace d'exécution d'un automate déterministe."""

    def execution_trace(
        self, word: str
    ) -> List[Tuple[Hashable, str, Hashable]]:
        """
        Calcule la trace des transitions parcourues
        pendant la lecture d'un mot.

        Paramètres :
            word : mot à lire.

        Précondition :
            L'automate est un DFA valide.
            word est une chaîne de caractères.

        Postcondition :
            Renvoie une liste de triplets
            (source, symbole, destination).

            En cas de blocage, la trace s'arrête
            à la dernière transition effectuée.

            Pour le mot vide, renvoie une liste vide.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(m).

        Complexité spatiale :
            O(m) pour le stockage de la trace.

            m : longueur du mot.
        """

        trace = []
        current = self.initial_state

        for symbol in word:

            # Récupération des transitions sortantes.
            outgoing = self.transitions[current]

            # Arrêt en cas de transition inexistante.
            if symbol not in outgoing:
                break

            successor = outgoing[symbol]

            # Enregistrement de la transition.
            trace.append(
                (current, symbol, successor)
            )

            current = successor

        return trace