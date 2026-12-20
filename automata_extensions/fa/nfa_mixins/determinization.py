from collections import deque

from ..dfa import ExtendedDFA


class DeterminizationMixin:
    """Déterminisation des automates non déterministes."""

    def determinize(self) -> ExtendedDFA:
        """
        Déterminise l'automate par construction
        des sous-ensembles.

        Précondition :
            L'automate est un NFA valide.

        Postcondition :
            Renvoie un nouvel automate déterministe,
            complet et accessible reconnaissant
            le même langage.

            Chaque état du DFA représente un
            ensemble d'états du NFA.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(2^n * (1 + k) * n^2) dans le pire cas,
            avec n le nombre d'états du NFA et
            k la taille de l'alphabet.
        """
        # 1. Calcul de l'état initial.
        initial_state = self.epsilon_closure(
            self.initial_state
        )

        # 2. Initialisation des structures.
        states = {initial_state}
        transitions = {}
        final_states = set()

        queue = deque([initial_state])

        # 3. Construction des sous-ensembles.
        while queue:
            current = queue.popleft()

            transitions[current] = {}

            # Vérification du caractère final.
            if current.intersection(self.final_states):
                final_states.add(current)

            # Construction des transitions.
            for symbol in self.input_symbols:
                targets = set()

                for state in current:
                    successors = self.transitions.get(
                        state, {}
                    ).get(symbol, frozenset())

                    targets.update(successors)

                # Calcul de l'epsilon-fermeture.
                successor = self.epsilon_closure_of_set(
                    frozenset(targets)
                )

                transitions[current][symbol] = successor

                # Découverte d'un nouvel état.
                if successor not in states:
                    states.add(successor)
                    queue.append(successor)

        # 4. Construction du DFA.
        return ExtendedDFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states,
            allow_partial=False,
        )


    # Alias de la méthode de déterminisation.
    to_dfa = determinize
    

    def determinize_native(
        self,
        *,
        retain_names: bool = True,
        minify: bool = False,
    ) -> ExtendedDFA:
        """
        Convertit le NFA en DFA en utilisant
        l'algorithme natif d'automata-lib.

        Paramètres :
            retain_names : conserve les ensembles
                d'états comme noms des nouveaux états.

            minify : minimise le DFA obtenu.

        Précondition :
            L'automate est un NFA valide.

        Postcondition :
            Renvoie un ExtendedDFA complet
            reconnaissant le même langage.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dépend de l'algorithme natif from_nfa,
            de la complétion et de l'éventuelle
            minimisation.
        """
        result = ExtendedDFA.from_nfa(
            self,
            retain_names=retain_names,
            minify=minify,
        )

        return result.complete()