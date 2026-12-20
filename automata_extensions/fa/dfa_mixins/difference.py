from automata.fa.dfa import DFA


class DifferenceMixin:
    """Différence des automates finis déterministes."""

    def difference(
        self,
        other: DFA,
        *,
        retain_names: bool = False,
        minify: bool = False,
    ):
        """
        Construit la différence de deux automates.

        Paramètres :
            other : second automate déterministe.
            retain_names : conserve les noms des états
                           lors de la minimisation.
            minify : indique si le résultat doit être
                     minimisé.

        Précondition :
            Les deux automates possèdent le même alphabet.

        Postcondition :
            Renvoie un nouvel automate reconnaissant
            les mots acceptés par self mais pas par other.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            Celle du produit, hors minimisation.
        """
        result = self.product(
            other,
            lambda p, q :(
                p in self.final_states
                and q not in other.final_states
            ),
        )

        if minify:
            result = result.minimize(
                keep_original_names=retain_names
            )

        return result
    

    def difference_native(
        self,
        other: DFA,
        *,
        retain_names: bool = False,
        minify: bool = True
    ):
        """
        Calcule la différence avec l'algorithme natif.

        Précondition :
            Les deux DFA possèdent le même alphabet.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            la différence des deux langages.
            Les automates initiaux restent inchangés.

        Complexité :
            Dépend de l'implémentation native.
        """
        return DFA.difference(
            self,
            other,
            retain_names=retain_names,
            minify=minify
        )