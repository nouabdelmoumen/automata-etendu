from dataclasses import dataclass
from typing import Optional


class Regex:
    """Classe de base des expressions régulières."""

    __slots__ = ()


@dataclass(frozen=True)
class Empty(Regex):
    """Représente le langage vide."""

    pass


@dataclass(frozen=True)
class Epsilon(Regex):
    """Représente le langage contenant le mot vide."""

    pass


@dataclass(frozen=True)
class Symbol(Regex):
    """Représente une lettre de l'alphabet."""

    value: str

    def __post_init__(self):

        if not isinstance(self.value, str):
            raise TypeError("Le symbole doit être une chaîne.")

        if len(self.value) != 1:
            raise ValueError("Le symbole doit être une lettre.")


@dataclass(frozen=True)
class Union(Regex):
    """Représente l'union de deux expressions."""

    left: Regex
    right: Regex


@dataclass(frozen=True)
class Concat(Regex):
    """Représente la concaténation de deux expressions."""

    left: Regex
    right: Regex


@dataclass(frozen=True)
class Star(Regex):
    """Représente l'étoile de Kleene."""

    operand: Regex


def union(left: Regex, right: Regex) -> Regex:
    """
    Construit l'union de deux expressions régulières.

    Précondition :
        left et right sont des expressions régulières.

    Postcondition :
        L(result) = L(left) union L(right).
    """

    if isinstance(left, Empty):
        return right

    if isinstance(right, Empty):
        return left

    if left is right:
        return left

    return Union(left, right)


def concat(left: Regex, right: Regex) -> Regex:
    """
    Construit la concaténation de deux expressions.

    Précondition :
        left et right sont des expressions régulières.

    Postcondition :
        L(result) = L(left)L(right).
    """

    if isinstance(left, Empty) or isinstance(right, Empty):
        return Empty()

    if isinstance(left, Epsilon):
        return right

    if isinstance(right, Epsilon):
        return left

    return Concat(left, right)


def star(operand: Regex) -> Regex:
    """
    Construit l'étoile de Kleene d'une expression.

    Précondition :
        operand est une expression régulière.

    Postcondition :
        L(result) = L(operand)*.
    """

    if isinstance(operand, (Empty, Epsilon)):
        return Epsilon()

    if isinstance(operand, Star):
        return operand

    return Star(operand)


def _precedence(expression: Regex) -> int:
    """
    Renvoie la priorité de l'expression.
    """

    if isinstance(expression, Union):
        return 1

    if isinstance(expression, Concat):
        return 2

    if isinstance(expression, Star):
        return 3

    return 4

def _render(
    expression: Regex,
    parent_precedence: int = 0
) -> str:
    """
    Convertit récursivement un AST en chaîne.

    Ajoute les parenthèses nécessaires en fonction
    de la priorité de l'opération parente.
    """

    precedence = _precedence(expression)

    if isinstance(expression, Empty):

        result = "∅"

    elif isinstance(expression, Epsilon):

        result = "()"

    elif isinstance(expression, Symbol):

        result = expression.value

    elif isinstance(expression, Union):

        result = (
            _render(expression.left, precedence)
            + "|"
            + _render(expression.right, precedence)
        )

    elif isinstance(expression, Concat):

        result = (
            _render(expression.left, precedence)
            + _render(expression.right, precedence)
        )

    elif isinstance(expression, Star):

        result = (
            _render(expression.operand, precedence + 1)
            + "*"
        )

    else:

        raise TypeError("Expression régulière inconnue.")

    if precedence < parent_precedence:

        return "(" + result + ")"

    return result

def regex_to_string(expression: Regex) -> Optional[str]:
    """
    Convertit une expression régulière en chaîne.

    Postcondition :
        Renvoie None pour Empty.
        Renvoie "()" pour Epsilon.
        Sinon, renvoie l'expression avec les
        parenthèses nécessaires.
    """

    if isinstance(expression, Empty):

        return None

    return _render(expression)

