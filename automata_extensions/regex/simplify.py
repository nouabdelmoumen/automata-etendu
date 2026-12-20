from .ast import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
    union,
    concat,
    star,
)


def ast_size(expression: Regex) -> int:
    """
    Calcule le nombre de noeuds de l'AST déployé.

    Précondition :
        expression est un AST valide.

    Postcondition :
        Renvoie le nombre de noeuds de l'expression.

    Complexité temporelle : O(N).
    Complexité spatiale auxiliaire : O(h).

    N : nombre de noeuds de l'AST déployé.
    h : hauteur de l'AST.
    """

    if isinstance(expression, (Empty, Epsilon, Symbol)):
        return 1

    if isinstance(expression, (Union, Concat)):

        return (
            1
            + ast_size(expression.left)
            + ast_size(expression.right)
        )

    if isinstance(expression, Star):

        return 1 + ast_size(expression.operand)

    raise TypeError("Expression régulière inconnue.")


def _simplify_union(
    left: Regex,
    right: Regex,
) -> Regex:
    """
    Simplifie une union dont les opérandes
    ont déjà été simplifiés.
    """

    # Idempotence : R U R = R

    if left == right:
        return left

    # R* U R = R*
    # R* U epsilon = R*

    if isinstance(left, Star):

        if (
            left.operand == right
            or isinstance(right, Epsilon)
        ):
            return left

    # R U R* = R*
    # epsilon U R* = R*

    if isinstance(right, Star):

        if (
            right.operand == left
            or isinstance(left, Epsilon)
        ):
            return right

    # Factorisation

    if isinstance(left, Concat) and isinstance(right, Concat):

        # AB U AC = A(B U C)

        if left.left == right.left:

            return concat(
                left.left,
                _simplify_union(
                    left.right,
                    right.right,
                ),
            )

        # BA U CA = (B U C)A

        if left.right == right.right:

            return concat(
                _simplify_union(
                    left.left,
                    right.left,
                ),
                left.right,
            )

    return union(left, right)


def _simplify_concat(
    left: Regex,
    right: Regex,
) -> Regex:
    """
    Simplifie une concaténation dont les
    opérandes ont déjà été simplifiés.
    """

    # R* R* = R*

    if isinstance(left, Star) and left == right:

        return left

    return concat(left, right)


def _simplify_star(operand: Regex) -> Regex:
    """
    Simplifie une étoile dont l'opérande
    a déjà été simplifié.
    """

    # (epsilon U R)* = R*

    if isinstance(operand, Union):

        if isinstance(operand.left, Epsilon):

            return star(operand.right)

        if isinstance(operand.right, Epsilon):

            return star(operand.left)

    return star(operand)


def _simplify_once(expression: Regex) -> Regex:
    """
    Effectue un parcours récursif ascendant de l'AST
    et applique les règles de simplification.
    """

    if isinstance(expression, (Empty, Epsilon, Symbol)):

        return expression

    if isinstance(expression, Union):

        left = _simplify_once(expression.left)
        right = _simplify_once(expression.right)

        return _simplify_union(left, right)

    if isinstance(expression, Concat):

        left = _simplify_once(expression.left)
        right = _simplify_once(expression.right)

        return _simplify_concat(left, right)

    if isinstance(expression, Star):

        operand = _simplify_once(expression.operand)

        return _simplify_star(operand)

    raise TypeError("Expression régulière inconnue.")


def simplify(expression: Regex) -> Regex:
    """
    Simplifie un AST jusqu'à stabilisation.

    Précondition :
        expression est un AST valide.

    Postcondition :
        Renvoie un AST représentant le même langage.
        L'expression initiale reste inchangée.

    Variant :
        Nombre de noeuds de l'AST déployé.

    Chaque réécriture effective diminue ce nombre.
    """

    current = expression

    while True:

        simplified = _simplify_once(current)

        if simplified == current:

            return simplified

        current = simplified