from typing import Hashable, Optional


class CompletenessMixin:
    """Vérification et complétion des automates déterministes."""

    def is_complete(self) -> bool:
        """
        Vérifie si l'automate est complet.

        Postcondition :
            Renvoie True si chaque état possède une
            transition pour chaque symbole de l'alphabet,
            False sinon.

        Complexité temporelle :
            O(|Q| * |Σ|), où Q est l'ensemble des états
            et Σ l'alphabet de l'automate.
        """
        complete = True

        for state in self.states:
            for symbol in self.input_symbols:
                if symbol not in self.transitions[state]:
                    complete = False
                    break

            if not complete:
                break

        return complete

    def complete(
        self, trap_state: Optional[Hashable] = None
    ):
        """
        Construit un automate complet équivalent.

        Paramètre :
            trap_state : nom de l'état puits à ajouter.
                         Si None, un nom est choisi
                         automatiquement.

        Précondition :
            Si l'automate est incomplet et trap_state
            est fourni, celui-ci ne doit pas appartenir
            aux états de l'automate.

        Postcondition :
            Renvoie un nouvel automate complet
            reconnaissant le même langage.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| * (1 + |Σ|)) pour la construction
            des données, hors validation.
        """
        states = set(self.states)

        transitions = {
            state: dict(self.transitions[state])
            for state in self.states
        }

        if not self.is_complete():

            # Recherche d'un nom disponible pour l'état puits.
            if trap_state is None:
                trap_state = "trap"
                i = 0

                while trap_state in states:
                    i += 1
                    trap_state = f"trap_{i}"

            elif trap_state in states:
                raise ValueError(
                    "L'état puits appartient déjà à l'automate."
                )

            states.add(trap_state)

            # Création des boucles de l'état puits.
            transitions[trap_state] = {
                symbol: trap_state
                for symbol in self.input_symbols
            }

            # Ajout des transitions manquantes.
            for state in self.states:
                for symbol in self.input_symbols:
                    if symbol not in transitions[state]:
                        transitions[state][symbol] = trap_state

        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
            allow_partial=False,
        )