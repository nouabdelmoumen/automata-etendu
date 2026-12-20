from typing import Dict, Set, Tuple, Optional, AbstractSet

from automata.fa.nfa import NFA

from ...regex.ast import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
)

from ...regex.parser import parse_regex


ThompsonFragment = Tuple[int, int]

ThompsonTransitions = Dict[int, Dict[str, Set[int]]]


class _ThompsonBuilder:
    """
    Construit les fragments d'un automate de Thompson
    à partir d'un AST d'expression régulière.
    """

    def __init__(self):
        """
        Initialise les structures de construction.

        Postconditions :
            Aucun état ni aucune transition.
            Le compteur d'états est initialisé à 0.

        Complexité temporelle : O(1).
        Complexité spatiale : O(1).
        """

        self.states: Set[int] = set()

        self.transitions: ThompsonTransitions = {}

        self.symbols: Set[str] = set()

        self.counter = 0


    def _new_state(self) -> int:
        """
        Crée un nouvel état.

        Postconditions :
            Renvoie un identifiant unique.
            L'état est ajouté aux structures.
            Le compteur est incrémenté.

        Complexité temporelle : O(1) amorti.
        Complexité spatiale supplémentaire : O(1).
        """

        state = self.counter

        self.counter += 1

        self.states.add(state)

        self.transitions[state] = {}

        return state


    def _add_transition(
        self,
        source: int,
        symbol: str,
        target: int,
    ) -> None:
        """
        Ajoute une transition au fragment.

        Préconditions :
            source et target sont des états existants.
            symbol est une lettre ou la chaîne vide.

        Postconditions :
            La transition est ajoutée.
            Si symbol est non vide, il est ajouté
            à l'alphabet.

        Complexité temporelle : O(1) amorti.
        Complexité spatiale supplémentaire : O(1).
        """

        self.transitions[source].setdefault(
            symbol,
            set(),
        ).add(target)

        if symbol != "":

            self.symbols.add(symbol)


    def build(self, expression: Regex) -> ThompsonFragment:
        """
        Construit récursivement un fragment de Thompson.

        Précondition :
            expression est un AST valide.

        Postconditions :
            Renvoie le couple (état initial, état final).
            Le fragment reconnaît le langage de expression.
            Ses états sont distincts des états des autres
            fragments construits précédemment.

        Complexité temporelle : O(N).
        Complexité spatiale : O(N).
        Pile récursive : O(h).

        N : nombre de noeuds de l'AST déployé.
        h : hauteur de l'AST.
        """

        # Cas 1 : langage vide

        if isinstance(expression, Empty):

            initial = self._new_state()
            final = self._new_state()

            return initial, final


        # Cas 2 : mot vide

        if isinstance(expression, Epsilon):

            initial = self._new_state()
            final = self._new_state()

            self._add_transition(initial, "", final)

            return initial, final


        # Cas 3 : symbole

        if isinstance(expression, Symbol):

            initial = self._new_state()
            final = self._new_state()

            self._add_transition(
                initial,
                expression.value,
                final,
            )

            return initial, final


        # Cas 4 : union

        if isinstance(expression, Union):

            left_initial, left_final = self.build(
                expression.left
            )

            right_initial, right_final = self.build(
                expression.right
            )

            initial = self._new_state()
            final = self._new_state()

            self._add_transition(initial, "", left_initial)
            self._add_transition(initial, "", right_initial)

            self._add_transition(left_final, "", final)
            self._add_transition(right_final, "", final)

            return initial, final


        # Cas 5 : concaténation

        if isinstance(expression, Concat):

            left_initial, left_final = self.build(
                expression.left
            )

            right_initial, right_final = self.build(
                expression.right
            )

            self._add_transition(
                left_final,
                "",
                right_initial,
            )

            return left_initial, right_final


        # Cas 6 : étoile de Kleene

        if isinstance(expression, Star):

            operand_initial, operand_final = self.build(
                expression.operand
            )

            initial = self._new_state()
            final = self._new_state()

            self._add_transition(initial, "", operand_initial)
            self._add_transition(initial, "", final)

            self._add_transition(operand_final, "", operand_initial)
            self._add_transition(operand_final, "", final)

            return initial, final

        raise TypeError("Expression régulière inconnue.")


class ThompsonMixin:
    """
    Construction d'automates finis non déterministes
    par l'algorithme de Thompson.
    """

    @classmethod
    def from_regex_ast(
        cls,
        expression: Regex,
        *,
        input_symbols: Optional[AbstractSet[str]] = None,
    ):
        """
        Construit un automate à partir d'un AST.

        Paramètres :
            expression : AST de l'expression régulière.
            input_symbols : alphabet de l'automate.
                Si None, déduit l'alphabet de l'AST.

        Préconditions :
            expression est un AST valide.
            L'alphabet fourni contient tous les symboles
            présents dans l'AST et ne contient pas epsilon.

        Postconditions :
            Renvoie un nouvel epsilon-NFA reconnaissant
            le langage de l'expression.
            L'automate possède un unique état final.
            L'AST initial reste inchangé.

        Complexité temporelle : O(N + k).
        Complexité spatiale : O(N + k).

        N : nombre de noeuds de l'AST déployé.
        k : taille de l'alphabet fourni.

        Hors traitements internes du constructeur NFA.
        """

        builder = _ThompsonBuilder()

        initial, final = builder.build(expression)

        if input_symbols is None:

            alphabet = builder.symbols

        else:

            alphabet = set(input_symbols)

            if not builder.symbols.issubset(alphabet):

                raise ValueError(
                    "L'alphabet ne contient pas tous "
                    "les symboles de l'expression."
                )

        if "" in alphabet:

            raise ValueError(
                "Epsilon ne doit pas appartenir à l'alphabet."
            )

        return cls(
            states=builder.states,
            input_symbols=alphabet,
            transitions=builder.transitions,
            initial_state=initial,
            final_states={final},
        )


    @classmethod
    def from_regex(
        cls,
        regex: str,
        *,
        input_symbols: Optional[AbstractSet[str]] = None,
    ):
        """
        Construit un automate par l'algorithme de Thompson.

        Paramètres :
            regex : expression régulière textuelle.
            input_symbols : alphabet facultatif.

        Préconditions :
            regex respecte la syntaxe de notre parser.
            L'alphabet fourni contient tous les symboles
            de l'expression.

        Postconditions :
            Renvoie un nouvel epsilon-NFA reconnaissant
            le langage de regex.
            Lève RegexParseError si la syntaxe est invalide.

        Complexité temporelle : O(m + k).
        Complexité spatiale : O(m + k).

        m : longueur de l'expression régulière.
        k : taille de l'alphabet fourni.

        Hors traitements internes du constructeur NFA.
        """

        expression = parse_regex(regex)

        return cls.from_regex_ast(
            expression,
            input_symbols=input_symbols,
        )


    @classmethod
    def from_regex_native(
        cls,
        regex: str,
        *,
        input_symbols: Optional[AbstractSet[str]] = None,
    ):
        """
        Construit un automate en utilisant l'implémentation
        native d'automata-lib.

        Paramètres :
            regex : expression régulière textuelle.
            input_symbols : alphabet facultatif.

        Précondition :
            regex respecte la syntaxe native.

        Postcondition :
            Renvoie un nouvel automate de la classe cls
            reconnaissant le langage de regex.
        """

        native = NFA.from_regex(
            regex,
            input_symbols=input_symbols,
        )

        return cls(**native.input_parameters)