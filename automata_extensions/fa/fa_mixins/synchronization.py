from collections import deque
from typing import Callable, FrozenSet, Hashable, Optional, TYPE_CHECKING

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

if TYPE_CHECKING:
    from ..nfa import ExtendedNFA


class SynchronizationMixin:
    """Opérations de synchronisation entre automates."""

    @staticmethod
    def _sync_successors(
        automaton,
        state: Hashable,
        symbol: str
    ) -> FrozenSet[Hashable]:
        """
        Renvoie les successeurs d'un état pour un symbole,
        indépendamment du type DFA ou NFA.

        Précondition :
            automaton est un DFA ou un NFA valide.

        Postcondition :
            Renvoie un ensemble immuable de successeurs.
            Renvoie l'ensemble vide en l'absence de transition.
        """

        outgoing = automaton.transitions.get(state, {})

        if symbol not in outgoing:
            return frozenset()

        if isinstance(automaton, DFA):
            return frozenset({outgoing[symbol]})

        return frozenset(outgoing[symbol])

    def synchronized_product(
        self,
        other,
        *,
        state_name: Optional[
            Callable[[Hashable, Hashable], Hashable]
        ] = None,
        is_final: Optional[
            Callable[[Hashable, Hashable], bool]
        ] = None
    ) -> "ExtendedNFA":
        """
        Construit le produit synchronisé de deux automates.

        Paramètres :
            other : second automate.
            state_name : fonction de nommage des couples.
            is_final : prédicat déterminant les couples finaux.

        Précondition :
            Les deux automates sont des DFA ou des NFA valides.
            La fonction de nommage est injective sur les
            couples accessibles et renvoie des valeurs hachables.

        Postcondition :
            Renvoie un ExtendedNFA dont l'alphabet est
            l'union des alphabets des deux automates.

            Les lettres communes sont synchronisées.
            Les lettres privées et les epsilon-transitions
            sont exécutées indépendamment.

            Seuls les couples accessibles sont construits.
            Les automates initiaux restent inchangés.

        Complexité temporelle :
            O(R(1 + k) + T).

        Complexité spatiale :
            O(R + T + k).

            R : nombre de couples accessibles.
            k : taille de l'alphabet union.
            T : nombre de transitions élémentaires produites.
        """

        from ..nfa import ExtendedNFA

        if not isinstance(self, (DFA, NFA)):
            raise TypeError("Le premier automate doit être un DFA ou NFA.")

        if not isinstance(other, (DFA, NFA)):
            raise TypeError("Le second automate doit être un DFA ou NFA.")

        if state_name is None:
            state_name = lambda p, q: f"({p},{q})"

        if is_final is None:
            is_final = lambda p, q: (
                p in self.final_states
                and q in other.final_states
            )

        alphabet = self.input_symbols | other.input_symbols

        initial = (self.initial_state, other.initial_state)

        states = {initial}
        transitions = {}
        final_states = set()

        queue = deque([initial])

        # Construction des couples accessibles.
        while queue:

            current = queue.popleft()
            p, q = current

            transitions[current] = {}

            if is_final(p, q):
                final_states.add(current)

            # Traitement des lettres de l'alphabet.
            for symbol in alphabet:

                if symbol in self.input_symbols:
                    left = self._sync_successors(
                        self, p, symbol
                    )
                else:
                    left = frozenset({p})

                if symbol in other.input_symbols:
                    right = self._sync_successors(
                        other, q, symbol
                    )
                else:
                    right = frozenset({q})

                successors = {
                    (p_next, q_next)
                    for p_next in left
                    for q_next in right
                }

                if successors:
                    transitions[current][symbol] = successors

            # Traitement indépendant des epsilon-transitions.
            epsilon_successors = {
                (p_next, q)
                for p_next in self._sync_successors(self, p, "")
            }

            epsilon_successors.update(
                (p, q_next)
                for q_next in self._sync_successors(other, q, "")
            )

            if epsilon_successors:
                transitions[current][""] = epsilon_successors

            # Découverte des nouveaux couples.
            for successors in transitions[current].values():
                for successor in successors:

                    if successor not in states:
                        states.add(successor)
                        queue.append(successor)

        # Association des couples à leurs noms publics.
        names = {}
        used_names = set()

        for p, q in states:

            name = state_name(p, q)

            if name in used_names:
                raise ValueError(
                    f"Collision de noms d'états : {name!r}"
                )

            names[(p, q)] = name
            used_names.add(name)

        # Construction des transitions avec les noms publics.
        named_transitions = {
            names[source]: {
                symbol: {
                    names[target]
                    for target in successors
                }
                for symbol, successors in outgoing.items()
            }
            for source, outgoing in transitions.items()
        }

        return ExtendedNFA(
            states=used_names,
            input_symbols=alphabet,
            transitions=named_transitions,
            initial_state=names[initial],
            final_states={
                names[state] for state in final_states
            }
        )