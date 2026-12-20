from .mixins.visualisation import VisualisationMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionsMixin
from automata.fa.gnfa import GNFA
class ExtendedGNFA(
    AnalyseMixin,
    GrammaireMixin,
    VisualisationMixin,
    ConversionsMixin,
    GNFA
):
    pass