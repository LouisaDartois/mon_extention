from .mixins.visualisation import VisualisationMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionsMixin
from automata.fa.nfa import NFA

class ExtendedNFA(
    AnalyseMixin,
    GrammaireMixin,
    VisualisationMixin,
    ConversionsMixin,
    NFA
):
    pass