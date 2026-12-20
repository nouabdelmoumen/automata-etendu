class PrefixMixin:
    """Fermeture par préfixe des langages réguliers."""

    def is_prefix_closed(self) -> bool:
        """
        Vérifie si le langage est fermé par préfixe.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie True si tout préfixe d'un mot
            accepté est également accepté,
            False sinon.

        Complexité temporelle :
            Celle du calcul des états utiles,
            suivie d'un test d'inclusion.
        """
        return self.useful_states().issubset(
            self.final_states
        )

    def prefix_closed_sublanguage(self):
        """
        Construit le plus grand sous-langage fermé
        par préfixe du langage reconnu.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie un nouvel automate reconnaissant
            le plus grand sous-langage fermé par
            préfixe de L(self).

            L'automate initial reste inchangé.

        Complexité temporelle :
            Celle de la construction d'un sous-automate
            induit suivie de son émondage.
        """
        if self.initial_state not in self.final_states:
            return self.__class__(
                states={self.initial_state},
                input_symbols=self.input_symbols,
                transitions={
                    self.initial_state: {}
                },
                initial_state=self.initial_state,
                final_states=set(),
                allow_partial=True,
            )

        result = self.induced_subautomaton(
            self.final_states
        )

        return result.trim()