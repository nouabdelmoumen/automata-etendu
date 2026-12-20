from itertools import combinations
from typing import Dict, FrozenSet, Hashable, Optional, Set, List


class MinimizationMixin:
    """Analyse et minimisation des automates déterministes."""

    def distinguishable_states(
        self,
    ) -> Set[FrozenSet[Hashable]]:
        """
        Calcule les couples d'états distinguables.

        Précondition :
            L'automate est déterministe et complet.

        Postcondition :
            Renvoie l'ensemble des couples d'états
            distincts pour lesquels il existe un mot
            distinguant.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Celle du calcul de la table de marquage.
        """
        table = self.pair_table()

        return {
            pair
            for pair, round_number in table.items()
            if round_number is not None
        }
    


    def pair_table(
        self,
    ) -> Dict[FrozenSet[Hashable], Optional[int]]:
        """
        Construit la table de marquage des couples.

        Précondition :
            L'automate est déterministe et complet.

        Postcondition :
            Associe à chaque couple d'états distincts :
                None : états équivalents.
                0 : états distingués initialement.
                n : états distingués au tour n.

            L'automate initial reste inchangé.

        Complexité temporelle :
            O(|Q|^4 * (1 + |Σ|)) dans le pire cas.

        Complexité spatiale :
            O(|Q|^2).
        """
        if not self.is_complete():
            raise ValueError(
                "L'automate doit être complet."
            )

        table = {
            frozenset((p, q)): None
            for p, q in combinations(self.states, 2)
        }

        # Marquage initial : tour 0.
        for pair in table:
            p, q = pair

            if (p in self.final_states) != (
                q in self.final_states
            ):
                table[pair] = 0

        # Propagation du marquage par tours.
        round_number = 1
        changed = True

        while changed:
            newly_marked = set()

            for pair in table:
                if table[pair] is None:
                    p, q = pair

                    for symbol in self.input_symbols:
                        next_p = self.transitions[p][symbol]
                        next_q = self.transitions[q][symbol]

                        next_pair = frozenset(
                            (next_p, next_q)
                        )

                        if table.get(next_pair) is not None:
                            newly_marked.add(pair)
                            break

            for pair in newly_marked:
                table[pair] = round_number

            changed = bool(newly_marked)
            round_number += 1

        return table
    


    def pair_table_str(
        self, show_round: bool = False
    ) -> str:
        """
        Construit une représentation ASCII triangulaire
        de la table de marquage.

        Paramètre :
            show_round : indique si les numéros des
                         tours doivent être affichés.

        Précondition :
            L'automate est déterministe et complet.

        Postcondition :
            Renvoie la représentation de la table.
            Les paires non marquées sont représentées
            par "-".

            L'automate initial reste inchangé.

        Complexité temporelle :
            Dominée par le calcul de pair_table().
        """
        table = self.pair_table()
        states = sorted(self.states, key=str)

        if len(states) <= 1:
            return ""

        # Calcul de la largeur des cellules.
        width = max(
            len(str(state)) for state in states
        )

        for value in table.values():
            if value is not None:
                width = max(width, len(str(value)))

        # Construction de l'en-tête.
        header = " " * (width + 2)

        header += " ".join(
            str(state).rjust(width)
            for state in states[:-1]
        )

        lines = [header]

        # Construction des lignes triangulaires.
        for i in range(1, len(states)):
            cells = []

            for j in range(i):
                pair = frozenset(
                    (states[i], states[j])
                )

                value = table[pair]

                if value is None:
                    cell = "-"
                elif show_round:
                    cell = str(value)
                else:
                    cell = "X"

                cells.append(cell.rjust(width))

            line = str(states[i]).rjust(width)
            line += " " + " ".join(cells)

            lines.append(line)

        return "\n".join(lines)



    def print_pair_table(
        self, show_round: bool = False
    ) -> None:
        """
        Affiche la table de marquage des états.

        Paramètre :
            show_round : indique si les numéros des
                         tours doivent être affichés.

        Précondition :
            L'automate est déterministe et complet.

        Postcondition :
            Affiche la représentation ASCII de la table.
            L'automate initial reste inchangé.

        Complexité temporelle :
            Celle de pair_table_str(), plus l'affichage.
        """
        print(self.pair_table_str(show_round))



    def equivalence_classes(
        self,
    ) -> List[FrozenSet[Hashable]]:
        """
        Calcule les classes d'équivalence des états.

        Préconditions :
            L'automate est déterministe et complet.

        Postcondition :
            Renvoie une partition de l'ensemble des
            états en classes d'équivalence.

            Deux états appartiennent à la même classe
            si et seulement s'ils sont équivalents.

            L'automate initial reste inchangé.

        Complexité temporelle :
            Celle du calcul des états distinguables,
            suivie d'un regroupement en O(|Q|^2).

        Complexité spatiale :
            O(|Q|^2), en tenant compte des couples
            d'états distinguables.
        """
        marked = self.distinguishable_states()

        remaining = set(self.states)
        classes = []

        while remaining:
            # Choix d'un représentant.
            p = next(iter(remaining))

            equivalence_class = {p}

            # Recherche des états équivalents à p.
            for q in remaining:
                if p != q:
                    pair = frozenset((p, q))

                    if pair not in marked:
                        equivalence_class.add(q)

            # Enregistrement de la classe.
            classes.append(frozenset(equivalence_class))

            # Suppression des états déjà classés.
            remaining.difference_update(
                equivalence_class
            )

        return classes
    



    def is_minimal(self) -> bool:
        """
        Vérifie si l'automate est minimal parmi
        les automates déterministes complets.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie True si l'automate est complet,
            accessible et si ses états distincts
            sont deux à deux distinguables.

            Renvoie False sinon.

        Complexité temporelle :
            Celle des tests de complétude et
            d'accessibilité, suivis du calcul
            des classes d'équivalence.
        """
        if not self.is_complete():
            return False

        if not self.is_accessible():
            return False

        classes = self.equivalence_classes()

        return len(classes) == len(self.states)
    



    def minimize(
        self, keep_original_names: bool = False
    ):
        """
        Construit l'automate déterministe complet
        minimal reconnaissant le même langage.

        Paramètre :
            keep_original_names : si True, chaque classe
                est représentée par un état de cette classe.
                Sinon, elle est représentée par un frozenset.

        Précondition :
            L'automate est déterministe.

        Postcondition :
            Renvoie un nouvel automate complet,
            accessible et minimal.

            Chaque état du nouvel automate
            représente une classe d'équivalence.

            Le langage reconnu est conservé.
            L'automate initial reste inchangé.

        Complexité temporelle :
            Dominée par le calcul des classes
            d'équivalence.

            O(n^4 * (1 + k)) comme borne supérieure,
            avec n le nombre d'états après complétion
            et k la taille de l'alphabet.

        Complexité spatiale :
            O(n^2 + n * k).
        """
        # 1. Complétion de l'automate.
        completed = self.complete()

        # 2. Suppression des états inaccessibles.
        accessible = completed.induced_subautomaton(
            completed.accessible_states()
        )

        # 3. Calcul des classes d'équivalence.
        classes = accessible.equivalence_classes()

        # 4. Association de chaque état à sa classe.
        state_to_class = {}

        for equivalence_class in classes:
            if keep_original_names:
                name = min(equivalence_class, key=str)
            else:
                name = equivalence_class

            for state in equivalence_class:
                state_to_class[state] = name

        # 5. Détermination de l'état initial.
        initial_state = state_to_class[
            accessible.initial_state
        ]

        # 6. Détermination des états finaux.
        final_states = set()

        for state in accessible.final_states:
            final_states.add(state_to_class[state])

        # 7. Construction des transitions.
        transitions = {}

        for equivalence_class in classes:
            representative = next(
                iter(equivalence_class)
            )
            name = state_to_class[representative]

            transitions[name] = {}

            for symbol in accessible.input_symbols:
                successor = accessible.transitions[
                    representative
                ][symbol]

                transitions[name][symbol] = (
                    state_to_class[successor]
                )

        # 8. Construction de l'automate minimal.
        return self.__class__(
            states=set(state_to_class.values()),
            input_symbols=accessible.input_symbols,
            transitions=transitions,
            initial_state=initial_state,
            final_states=final_states,
            allow_partial=False,
        )