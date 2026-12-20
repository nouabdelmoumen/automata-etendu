from automata.fa.dfa import DFA


class InclusionMixin:
    """Inclusion et équivalence des langages réguliers."""

    def is_included_in(self, other: DFA) -> bool:
        """
        Vérifie l'inclusion de deux langages.

        Paramètre :
            other : second automate déterministe.

        Préconditions :
            Les deux automates sont déterministes.
            Ils possèdent le même alphabet.

        Postcondition :
            Renvoie True si le langage reconnu par self
            est inclus dans celui reconnu par other,
            False sinon.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            Celle de la différence suivie du test
            de vacuité du langage.
        """
        return self.difference(other).is_empty()

    def is_equivalent(self, other: DFA) -> bool:
        """
        Vérifie l'équivalence de deux automates.

        Paramètre :
            other : second automate déterministe.

        Préconditions :
            Les deux automates sont déterministes.
            Ils possèdent le même alphabet.

        Postcondition :
            Renvoie True si les deux automates
            reconnaissent le même langage, False sinon.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            Au plus celle de deux tests d'inclusion.
        """
        return (
            self.is_included_in(other)
            and self.product(
                other,
                lambda p, q: (
                    p not in self.final_states
                    and q in other.final_states
                ),
            ).is_empty()
        )