from .mixins.visualisation import VisualisationMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionsMixin
from automata.fa.dfa import DFA

class ExtendedDFA(
    AnalyseMixin,
    GrammaireMixin,
    VisualisationMixin,
    ConversionsMixin,
    DFA
):
    pass