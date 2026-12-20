from automata.fa.dfa import DFA


class UnionMixin:
    """Union des automates finis déterministes."""

    def union(
        self,
        other: DFA,
        *,
        retain_names: bool = False,
        minify: bool = False,
    ):
        """
        Construit l'union de deux automates.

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
            l'union des deux langages.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            Celle du produit, hors minimisation.
        """
        result = self.product(
            other,
            lambda p, q: (
                p in self.final_states
                or q in other.final_states
            ),
        )

        if minify:
            result = result.minimize(
                keep_original_names=retain_names
            )

        return result
    

    def union_native(
        self,
        other: DFA,
        *,
        retain_names: bool = False,
        minify: bool = True
    ):
        """
        Calcule l'union avec l'algorithme natif.

        Précondition :
            Les deux DFA possèdent le même alphabet.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            l'union des deux langages.
            Les automates initiaux restent inchangés.

        Complexité :
            Dépend de l'implémentation native.
        """
        return DFA.union(
            self,
            other,
            retain_names=retain_names,
            minify=minify
        )