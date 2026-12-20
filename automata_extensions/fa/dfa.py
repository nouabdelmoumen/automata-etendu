from automata.fa.dfa import DFA

from .fa import ExtendedFA
from .dfa_mixins.completeness import CompletenessMixin
from .dfa_mixins.complement import ComplementMixin
from .dfa_mixins.product import ProductMixin
from .dfa_mixins.difference import DifferenceMixin
from .dfa_mixins.union import UnionMixin
from .dfa_mixins.inclusion import InclusionMixin
from .dfa_mixins.isomorphism import IsomorphismMixin
from .dfa_mixins.prefix import PrefixMixin
from .dfa_mixins.minimization import MinimizationMixin
from .dfa_mixins.execution import ExecutionMixin
from .dfa_mixins.quotient_dfa import QuotientDFAMixin
from .dfa_mixins.animation import AnimationMixin
from .dfa_mixins.residual import ResidualMixin
from .dfa_mixins.syntactic_monoid import SyntacticMonoidMixin

class ExtendedDFA(
    CompletenessMixin,
    ComplementMixin,
    ProductMixin,
    DifferenceMixin,
    UnionMixin,
    InclusionMixin,
    IsomorphismMixin,
    PrefixMixin,
    MinimizationMixin,
    ExtendedFA,
    ExecutionMixin,
    QuotientDFAMixin,
    AnimationMixin,
    ResidualMixin,
    SyntacticMonoidMixin,
    DFA,
):
    """Extension des automates finis déterministes."""

    pass