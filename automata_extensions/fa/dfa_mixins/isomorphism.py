from collections import deque
from typing import Dict, Hashable

from automata.fa.dfa import DFA


class IsomorphismMixin:
    """Comparaison structurelle des automates déterministes."""

    def _extend_mapping(
        self,
        other: DFA,
        p: Hashable,
        q: Hashable,
        mapping: Dict[Hashable, Hashable],
        reverse_mapping: Dict[Hashable, Hashable],
    ) -> bool:
        """
        Propage une correspondance entre deux états.

        Paramètres :
            other : second automate.
            p, q : états à mettre en correspondance.
            mapping : correspondance directe.
            reverse_mapping : correspondance inverse.

        Postcondition :
            Renvoie True si la correspondance peut
            être propagée sans contradiction.

            Les dictionnaires sont mis à jour.
            En cas d'échec, ils peuvent contenir des
            correspondances partielles.

        Complexité temporelle :
            O(|Q| * (1 + |Σ|)) au maximum.
        """
        queue = deque([(p, q)])

        while queue:
            p, q = queue.popleft()

            if p in mapping:
                if mapping[p] != q:
                    return False
                continue

            if q in reverse_mapping:
                return False

            # Conservation du caractère final.
            if (p in self.final_states) != (
                q in other.final_states
            ):
                return False

            mapping[p] = q
            reverse_mapping[q] = p

            # Conservation des transitions.
            for symbol in self.input_symbols:
                has_first = symbol in self.transitions[p]
                has_second = symbol in other.transitions[q]

                if has_first != has_second:
                    return False

                if has_first:
                    queue.append((
                        self.transitions[p][symbol],
                        other.transitions[q][symbol],
                    ))

        return True

    def _match_remaining(
        self,
        other: DFA,
        mapping: Dict[Hashable, Hashable],
        reverse_mapping: Dict[Hashable, Hashable],
    ) -> bool:
        """
        Recherche une correspondance pour les états
        qui n'ont pas encore été associés.

        Postcondition :
            Renvoie True si la correspondance partielle
            peut être étendue à un isomorphisme.

        Complexité temporelle :
            Factorielle dans le pire cas.
        """
        if len(mapping) == len(self.states):
            return True

        # Sélection d'un état non associé.
        remaining = self.states - mapping.keys()
        p = next(iter(remaining))

        # Recherche d'une image disponible.
        for q in other.states:
            if q not in reverse_mapping:

                new_mapping = dict(mapping)
                new_reverse = dict(reverse_mapping)

                compatible = self._extend_mapping(
                    other,
                    p,
                    q,
                    new_mapping,
                    new_reverse,
                )

                if compatible:
                    if self._match_remaining(
                        other,
                        new_mapping,
                        new_reverse,
                    ):
                        return True

        return False

    def is_isomorphic_to(self, other: DFA) -> bool:
        """
        Vérifie si deux automates sont isomorphes.

        Paramètre :
            other : second automate déterministe.

        Précondition :
            Les deux automates sont déterministes.

        Postcondition :
            Renvoie True s'il existe une bijection
            préservant les états initiaux, les états
            finaux et les transitions.

            Les automates initiaux restent inchangés.

        Complexité temporelle :
            O(|Q| * (1 + |Σ|)) pour deux DFA accessibles.

            O(|Q|! * |Q| * (1 + |Σ|)) comme borne
            supérieure dans le cas général.
        """
        if not isinstance(other, DFA):
            raise TypeError(
                "Le second automate doit être un DFA."
            )

        if self.input_symbols != other.input_symbols:
            return False

        if len(self.states) != len(other.states):
            return False

        if len(self.final_states) != len(other.final_states):
            return False

        mapping = {}
        reverse_mapping = {}

        compatible = self._extend_mapping(
            other,
            self.initial_state,
            other.initial_state,
            mapping,
            reverse_mapping,
        )

        if not compatible:
            return False

        return self._match_remaining(
            other,
            mapping,
            reverse_mapping,
        )