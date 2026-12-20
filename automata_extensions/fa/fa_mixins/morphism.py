from typing import Mapping, Hashable, Optional, TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class MorphismMixin:

    def is_morphism_to(
        self,
        other,
        state_map: Mapping[Hashable, Hashable]
    ) -> bool:
        """
        Vérifie si state_map définit un morphisme vers other.

        :param other: Automate d'arrivée.
        :param state_map: Application entre les états.

        Précondition :
            Les deux automates sont des AFD ou des AFN.

        Postcondition :
            Retourne True si le morphisme préserve l'état
            initial, les états finaux et les transitions.

        Complexité temporelle : O(n + t + k).
        Complexité spatiale : O(n).
        """

        if not isinstance(self, (DFA, NFA)):
            raise TypeError("Automate source non supporté.")

        if not isinstance(other, (DFA, NFA)):
            raise TypeError("Automate cible non supporté.")

        # 1. Vérification du domaine de l'application.

        if set(state_map) != self.states:
            return False

        # 2. Vérification des états images.

        if not all(
            state in other.states
            for state in state_map.values()
        ):
            return False

        # 3. Vérification des alphabets.

        if not self.input_symbols <= other.input_symbols:
            return False

        # 4. Conservation de l'état initial.

        if state_map[self.initial_state] != other.initial_state:
            return False

        # 5. Conservation des états finaux.

        if not all(
            state_map[state] in other.final_states
            for state in self.final_states
        ):
            return False

        # 6. Conservation des transitions.

        for source, target, symbol in self.iter_transitions():

            mapped_source = state_map[source]
            mapped_target = state_map[target]

            transitions = other.transitions.get(
                mapped_source, {}
            )

            if symbol not in transitions:
                return False

            if isinstance(other, DFA):

                if transitions[symbol] != mapped_target:
                    return False

            else:

                if mapped_target not in transitions[symbol]:
                    return False

        return True

    def project(
        self,
        symbol_map: Mapping[str, Optional[str]]
    ) -> "ExtendedNFA":
        """
        Projette le langage en renommant ou effaçant
        les symboles de l'alphabet.

        :param symbol_map: Application entre les symboles.
                           None représente un effacement.

        Préconditions :
            - L'automate est un AFD ou un AFN.
            - Chaque image est un caractère ou None.
            - Les clés appartiennent à l'alphabet.

        Postconditions :
            - Retourne un AFN reconnaissant le langage projeté.
            - L'automate original reste inchangé.

        Complexité temporelle : O(n + t + k).
        Complexité spatiale : O(n + t + k).
        """

        from ..nfa import ExtendedNFA

        if not isinstance(self, (DFA, NFA)):
            raise TypeError("Automate non supporté.")

        # 1. Validation de l'application.

        for symbol, image in symbol_map.items():

            if symbol not in self.input_symbols:
                raise ValueError(f"Symbole inconnu : {symbol}")

            if image is not None and (
                not isinstance(image, str) or len(image) != 1
            ):
                raise ValueError(
                    "Une image doit être un caractère ou None."
                )

        # 2. Construction du nouvel alphabet.

        alphabet = set()

        for symbol in self.input_symbols:

            image = symbol_map.get(symbol, symbol)

            if image is not None:
                alphabet.add(image)

        # 3. Construction des nouvelles transitions.

        transitions = {
            state: {} for state in self.states
        }

        for source, target, symbol in self.iter_transitions():

            if symbol == "":
                image = ""

            else:
                image = symbol_map.get(symbol, symbol)

                if image is None:
                    image = ""

            transitions[source].setdefault(
                image, set()
            ).add(target)

        # 4. Construction de l'AFN projeté.

        return ExtendedNFA(
            states=self.states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states
        )

    def quotient_by(
        self,
        state_map: Mapping[Hashable, Hashable]
    ) -> "ExtendedNFA":
        """
        Construit un automate quotient par fusion d'états.

        :param state_map: Application définissant les fusions.

        Préconditions :
            - L'automate est un AFD ou un AFN.
            - L'application est définie sur tous les états.
            - Les états images sont hachables.

        Postconditions :
            - Retourne un AFN contenant le langage original.
            - L'automate original reste inchangé.

        Complexité temporelle : O(n + t + k).
        Complexité spatiale : O(n + t + k).
        """

        from ..nfa import ExtendedNFA

        if not isinstance(self, (DFA, NFA)):
            raise TypeError("Automate non supporté.")

        # 1. Validation de l'application.

        if set(state_map) != self.states:
            raise ValueError(
                "L'application doit être définie "
                "exactement sur les états de l'automate."
            )

        # 2. Construction des nouveaux états.

        states = set(state_map.values())

        initial_state = state_map[self.initial_state]

        final_states = {
            state_map[state]
            for state in self.final_states
        }

        # 3. Construction des nouvelles transitions.

        transitions = {
            state: {} for state in states
        }

        for source, target, symbol in self.iter_transitions():

            mapped_source = state_map[source]
            mapped_target = state_map[target]

            transitions[mapped_source].setdefault(
                symbol, set()
            ).add(mapped_target)

        # 4. Construction de l'automate quotient.

        return ExtendedNFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states
        )