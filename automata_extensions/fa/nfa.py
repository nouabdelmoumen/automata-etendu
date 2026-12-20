from automata.fa.nfa import NFA
from .fa import ExtendedFA
from .nfa_mixins.epsilon import EpsilonMixin
from .nfa_mixins.determinization import DeterminizationMixin
from .nfa_mixins.elimination import EliminationMixin
from .nfa_mixins.quotient_nfa import QuotientNFAMixin
from .nfa_mixins.thompson import ThompsonMixin


class ExtendedNFA(
    EpsilonMixin,
    DeterminizationMixin,
    EliminationMixin,
    ExtendedFA,
    QuotientNFAMixin,
    ThompsonMixin,
    NFA,
):
    """Extension des automates finis non déterministes."""

    pass