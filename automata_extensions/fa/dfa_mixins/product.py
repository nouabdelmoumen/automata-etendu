from collections import deque
from typing import Callable, Hashable

from automata.fa.dfa import DFA


class ProductMixin:
    """Construction du produit des automates déterministes."""

    def product(
        self,
        other: DFA,
        is_final: Callable[[Hashable, Hashable], bool],
    ):
        """
        Construit le produit accessible de deux DFA.

        Paramètres :
            other : second automate déterministe.
            is_final : fonction recevant deux états et
                       déterminant si leur couple est final.

        Préconditions :
            Les deux automates sont déterministes.
            Ils possèdent le même alphabet.
            is_final est un prédicat défini sur les couples
            d'états des deux automates après complétion.

        Postcondition :
            Renvoie un nouvel automate déterministe
            complet et accessible.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            O(|Q1| * |Q2| * (1 + |Σ|)) dans le pire cas,
            hors complétion et validation.
            Q1 et Q2 désignent les états après complétion.
        """
        if not isinstance(other, DFA):
            raise TypeError(
                "Le second automate doit être un DFA."
            )

        if self.input_symbols != other.input_symbols:
            raise ValueError(
                "Les automates doivent avoir le même alphabet."
            )

        # Complétion des deux automates.
        first = self.complete()
        second = other.to_complete()

        # Construction du couple initial.
        initial = (
            first.initial_state,
            second.initial_state,
        )

        states = {initial}
        transitions = {}
        final_states = set()

        queue = deque([initial])

        # Construction des couples accessibles.
        while queue:
            current = queue.popleft()
            p, q = current

            transitions[current] = {}

            # Détermination des états finaux.
            if is_final(p, q):
                final_states.add(current)

            # Calcul des transitions du produit.
            for symbol in self.input_symbols:

                successor = (
                    first.transitions[p][symbol],
                    second.transitions[q][symbol],
                )

                transitions[current][symbol] = successor

                if successor not in states:
                    states.add(successor)
                    queue.append(successor)

        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=final_states,
            allow_partial=False,
        )

    def intersection(
        self, other: DFA, *, retain_names: bool = False,
        minify: bool = False
    ):
        """
        Construit l'intersection de deux automates.

        Paramètres :
            other : second automate déterministe.
            retain_names : conserve les noms des états
                           lors de la minimisation.
            minify : indique si le résultat doit être
                     minimisé.

        Précondition :
            Les deux automates ont le même alphabet.

        Postcondition :
            Renvoie un automate reconnaissant
            L(self) intersection L(other).

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            Celle du produit, hors minimisation.
        """
        result = self.product(
            other,
            lambda p,q: (
                p in self.final_states
                and q in other.final_states
            ),
        )

        if minify:
            result = result.minimize(
                keep_original_names=retain_names
            )

        return result
    
    
    def intersection_native(
        self,
        other: DFA,
        *,
        retain_names: bool = False,
        minify: bool = True
    ):
        """
        Calcule l'intersection avec l'algorithme natif.

        Précondition :
            Les deux DFA possèdent le même alphabet.

        Postcondition :
            Renvoie un ExtendedDFA reconnaissant
            l'intersection des deux langages.
            Les automates initiaux restent inchangés.

        Complexité :
            Dépend de l'implémentation native.
        """
        return DFA.intersection(
            self,
            other,
            retain_names=retain_names,
            minify=minify
        )