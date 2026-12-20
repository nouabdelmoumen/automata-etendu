from typing import TYPE_CHECKING

from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class EliminationMixin:
    """Élimination des epsilon-transitions."""

    def remove_epsilon_transitions(self) -> "ExtendedNFA":
        """
        Construit un automate équivalent sans
        epsilon-transitions.

        Précondition :
            L'automate est un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedNFA sans
            epsilon-transitions.

            Le langage, les états, l'alphabet et
            l'état initial sont conservés.

            Les états finaux sont éventuellement
            étendus.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(n(n + m_epsilon) + k*n^3),
            hors validation du constructeur.

        Complexité spatiale :
            O(n^2 + k*n^2).

            n : nombre d'états.
            k : taille de l'alphabet.
            m_epsilon : nombre d'epsilon-transitions.
        """

        # 1. Précalcul des epsilon-fermetures.
        closures = {}

        for state in self.states:
            closures[state] = self.epsilon_closure(state)

        # 2. Construction des nouveaux états finaux.
        final_states = set()

        for state in self.states:
            if closures[state] & self.final_states:
                final_states.add(state)

        # 3. Initialisation des transitions.
        transitions = {
            state: {} for state in self.states
        }

        # 4. Construction des nouvelles transitions.
        for state in self.states:
            for symbol in self.input_symbols:

                # Destinations après lecture du symbole.
                targets = set()

                for p in closures[state]:
                    successors = self.transitions.get(
                        p, {}
                    ).get(symbol, frozenset())

                    targets.update(successors)

                # Epsilon-fermeture des destinations.
                new_targets = set()

                for target in targets:
                    new_targets.update(closures[target])

                # Enregistrement des transitions non vides.
                if new_targets:
                    transitions[state][symbol] = new_targets

        # 5. Construction du nouvel automate.
        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )
    

    def eliminate_lambda(self) -> "ExtendedNFA":
        """
        Élimine les epsilon-transitions en déléguant
        à notre méthode remove_epsilon_transitions.

        Précondition :
            L'automate est un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedNFA sans
            epsilon-transitions reconnaissant
            le même langage.

            L'automate initial reste inchangé.
        """
        return self.remove_epsilon_transitions()
    


    def remove_epsilon_transitions_native(
        self,
    ) -> "ExtendedNFA":
        """
        Élimine les epsilon-transitions en utilisant
        l'algorithme natif d'automata-lib.

        Précondition :
            L'automate est un NFA valide.

        Postcondition :
            Renvoie un nouvel ExtendedNFA sans
            epsilon-transitions reconnaissant
            le même langage.

            Les états inaccessibles peuvent être
            supprimés.

            L'automate initial reste inchangé.

        Complexité temporelle et spatiale :
            Dépend de l'algorithme natif
            eliminate_lambda().
        """

        result = NFA.eliminate_lambda(self)

        return self.__class__(
            states=result.states,
            input_symbols=result.input_symbols,
            transitions=result.transitions,
            initial_state=result.initial_state,
            final_states=result.final_states,
        )