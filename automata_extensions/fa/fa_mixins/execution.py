from typing import List, FrozenSet, Hashable

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.base.exceptions import RejectionException


class ConfigurationTraceMixin:
    """Trace des configurations successives d'un automate fini."""

    def configuration_trace(
        self, word: str
    ) -> List[FrozenSet[Hashable]]:
        """
        Calcule les configurations successives de
        l'automate pendant la lecture d'un mot.

        Paramètres :
            word : mot à lire.

        Précondition :
            L'automate est un DFA ou un NFA valide.
            word est une chaîne de caractères.

        Postcondition :
            Renvoie une liste de len(word) + 1
            configurations.

            Chaque configuration est un frozenset
            contenant les états atteignables après
            la lecture du préfixe correspondant.

            En cas de blocage, les configurations
            restantes sont des ensembles vides.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dépend de read_input_stepwise().
            O(m + 1) pour la normalisation d'un DFA.
            O((m + 1)*n) au plus pour la copie
            des configurations d'un NFA.

        Complexité spatiale :
            O(m + 1) pour un DFA.
            O((m + 1)*n) pour un NFA,
            pour le stockage de la trace.

            m : longueur du mot.
            n : nombre d'états.
        """

        if not isinstance(self, (DFA, NFA)):
            raise NotImplementedError(
                "Type d'automate non pris en charge."
            )

        trace = []

        # Récupération des configurations successives.
        try:
            for configuration in self.read_input_stepwise(word):

                if isinstance(self, DFA):
                    if configuration is None:
                        trace.append(frozenset())
                    else:
                        trace.append(
                            frozenset({configuration})
                        )

                else:
                    trace.append(frozenset(configuration))

        except RejectionException:
            # Le rejet du mot n'empêche pas de
            # conserver les configurations déjà obtenues.
            pass

        # Complément de la trace en cas de blocage.
        while len(trace) < len(word) + 1:
            trace.append(frozenset())

        return trace