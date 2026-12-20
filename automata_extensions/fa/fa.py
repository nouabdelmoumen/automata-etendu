from automata.fa.fa import FA

from .fa_mixins.graph import GraphMixin
from .fa_mixins.traversal import TraversalMixin
from .fa_mixins.accessibility import AccessibilityMixin
from .fa_mixins.subautomaton import SubautomatonMixin
from .fa_mixins.cycle import CycleMixin
from .fa_mixins.scc import SCCMixin
from .fa_mixins.determinism import DeterminismMixin
from .fa_mixins.reverse import ReverseMixin
from .fa_mixins.brzozowski import BrzozowskiMixin
from .fa_mixins.word import WordMixin
from .fa_mixins.execution import ConfigurationTraceMixin
from .fa_mixins.synchronization import SynchronizationMixin
from .fa_mixins.shortest import ShortestWordsMixin
from .fa_mixins.language_operations import LanguageOperationsMixin
from .fa_mixins.quotient_fa import QuotientFAMixin
from .fa_mixins.regex import RegexMixin
from .fa_mixins.regex_arden import ArdenMixin
from .fa_mixins.regex_optimum import RegexOptimumMixin
from .fa_mixins.visualisation import VisualisationMixin
from .fa_mixins.morphism import MorphismMixin

class ExtendedFA(
    GraphMixin,
    TraversalMixin,
    AccessibilityMixin,
    SubautomatonMixin,
    CycleMixin,
    SCCMixin,
    DeterminismMixin,
    ReverseMixin,
    BrzozowskiMixin,
    WordMixin,
    ConfigurationTraceMixin,
    SynchronizationMixin,
    ShortestWordsMixin,
    LanguageOperationsMixin,
    QuotientFAMixin,
    RegexMixin,
    ArdenMixin,
    RegexOptimumMixin,
    VisualisationMixin,
    MorphismMixin,
    FA,
):
    """Extension commune aux automates finis."""

    pass