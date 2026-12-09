"""Couche commune aux automates finis étendus."""

from automata.fa.fa import FA
from .mixins.conversion import ConversionMixin
from .mixins.analyse import AnalyseMixin
from .mixins.export import ExportMixin


class ExtendedFA(AnalyseMixin, ExportMixin, ConversionMixin, FA):
    """Automate fini étendu : assemble les mixins avec la classe FA."""
