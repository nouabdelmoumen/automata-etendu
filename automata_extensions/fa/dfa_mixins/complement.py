from automata.fa.dfa import DFA


class ComplementMixin:
    """Complémentation et universalité des automates."""

    def complement(
        self,
        *,
        retain_names: bool = False,
        minify: bool = False,
    ):
        """
        Construit le complémentaire de l'automate.

        Paramètres :
            minify : indique si le résultat doit être
                     minimisé.

            retain_names : indique si les noms des états
                           doivent être conservés lors
                           de la minimisation.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie un nouvel automate complet
            reconnaissant le complémentaire du langage
            initial relativement à son alphabet.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q| * (1 + |Σ|)), hors validation
            et minimisation éventuelle.
        """
        completed = self.complete()

        result = self.__class__(
            states=completed.states,
            input_symbols=completed.input_symbols,
            transitions=completed.transitions,
            initial_state=completed.initial_state,
            final_states=(
                completed.states - completed.final_states
            ),
            allow_partial=False,
        )

        if minify:
            result = result.minimize(
                keep_original_names=retain_names
            )

        return result

    def is_universal(self) -> bool:
        """
        Vérifie si le langage reconnu est universel.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie True si le langage reconnu est
            égal à Σ*, False sinon.

        Complexité temporelle :
            Celle de la complémentation suivie
            du test de vacuité du langage.
        """
        return self.complement().is_empty()
    
    
    def complement_native(
        self,
        *,
        retain_names: bool = False,
        minify: bool = True
    ):
        """
        Calcule le complément avec l'algorithme natif.

        Précondition :
            L'automate est un DFA valide.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            le complément du langage initial.
            L'automate initial reste inchangé.

        Complexité :
            Dépend de l'implémentation native.
        """
        return DFA.complement(
            self,
            retain_names=retain_names,
            minify=minify
        )