from automata.fa.gnfa import GNFA
from .fa import ExtendedFA


class ExtendedGNFA(ExtendedFA, GNFA):
    """Extension des automates finis généralisés."""

    to_regex = GNFA.to_regex