from .ast import (
    Regex,
    Empty,
    Epsilon,
    Symbol,
    Union,
    Concat,
    Star,
)


class RegexParseError(ValueError):
    """
    Exception signalant une expression régulière
    syntaxiquement incorrecte.
    """

    pass


class RegexParser:
    """
    Analyseur syntaxique récursif descendant
    d'expressions régulières.

    Respecte les priorités suivantes :
        étoile > concaténation > union.
    """

    def __init__(self, expression: str):
        """
        Initialise le parser.

        Précondition :
            expression est une chaîne de caractères.

        Postcondition :
            La position de lecture est initialisée à 0.

        Complexité temporelle : O(1).
        Complexité spatiale auxiliaire : O(1).
        """

        if not isinstance(expression, str):

            raise TypeError(
                "L'expression doit être une chaîne."
            )

        self.expression = expression
        self.position = 0


    def _peek(self):
        """
        Renvoie le caractère courant sans avancer.

        Renvoie None si la fin est atteinte.

        Complexité temporelle : O(1).
        Complexité spatiale : O(1).
        """

        if self.position >= len(self.expression):

            return None

        return self.expression[self.position]


    def _consume(self) -> str:
        """
        Consomme et renvoie le caractère courant.

        Précondition :
            La fin de l'expression n'est pas atteinte.

        Postcondition :
            La position est incrémentée de 1.

        Complexité temporelle : O(1).
        Complexité spatiale : O(1).
        """

        character = self._peek()

        if character is None:

            raise RegexParseError(
                "Fin inattendue de l'expression."
            )

        self.position += 1

        return character


    def _parse_atom(self) -> Regex:
        """
        Analyse un symbole, le langage vide
        ou une expression parenthésée.

        Postcondition :
            Renvoie l'AST de l'atome analysé.
            La position désigne le caractère suivant.
        """

        character = self._consume()

        if character == "(":

            expression = self._parse_union()

            if self._peek() != ")":

                raise RegexParseError(
                    f"Parenthèse fermante attendue "
                    f"à la position {self.position}."
                )

            self._consume()

            return expression

        if character == "∅":

            return Empty()

        if character in "|)*+?{}[].&^\\$" or character.isspace():

            raise RegexParseError(
                f"Caractère inattendu : {character!r} "
                f"à la position {self.position - 1}."
            )

        return Symbol(character)


    def _parse_star(self) -> Regex:
        """
        Analyse un atome éventuellement suivi
        d'une ou plusieurs étoiles de Kleene.

        Postcondition :
            Renvoie l'AST de l'expression analysée.
            La position désigne le caractère suivant.
        """

        expression = self._parse_atom()

        while self._peek() == "*":

            self._consume()

            expression = Star(expression)

        return expression


    def _parse_concat(self) -> Regex:
        """
        Analyse une suite de facteurs concaténés.

        Postcondition :
            Renvoie l'AST de la concaténation.
            Renvoie Epsilon si la suite est vide.
        """

        expression = None

        while self._peek() not in (None, "|", ")"):

            factor = self._parse_star()

            if expression is None:

                expression = factor

            else:

                expression = Concat(
                    expression,
                    factor,
                )

        if expression is None:

            return Epsilon()

        return expression


    def _parse_union(self) -> Regex:
        """
        Analyse une union de concaténations.

        Postcondition :
            Renvoie l'AST de l'union analysée.
            La position désigne le caractère suivant.
        """

        expression = self._parse_concat()

        while self._peek() == "|":

            self._consume()

            right = self._parse_concat()

            expression = Union(
                expression,
                right,
            )

        return expression


    def parse(self) -> Regex:
        """
        Analyse entièrement l'expression régulière.

        Précondition :
            Le parser vient d'être initialisé.

        Postconditions :
            Renvoie l'AST de l'expression.
            Tous les caractères ont été consommés.
            Lève RegexParseError si la syntaxe est invalide.

        Complexité temporelle : O(m).
        Complexité spatiale : O(m).

        m : longueur de l'expression.
        """

        expression = self._parse_union()

        if self._peek() is not None:

            raise RegexParseError(
                f"Caractère inattendu "
                f"à la position {self.position}."
            )

        return expression


def parse_regex(expression: str) -> Regex:
    """
    Convertit une expression régulière textuelle en AST.

    Précondition :
        expression est une chaîne de caractères.

    Postconditions :
        Renvoie un AST représentant l'expression.
        Lève RegexParseError si la syntaxe est invalide.

    Complexité temporelle : O(m).
    Complexité spatiale : O(m).

    m : longueur de l'expression.
    """

    parser = RegexParser(expression)

    return parser.parse()