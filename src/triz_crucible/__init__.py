"""TRIZ 39x39 Contradiction Decoder, IFR Compiler, Metis Protocol, MVE & Atlas Linker."""

from .engine import compile_ifr, decode_contradiction, reduce_to_mve, run_metis_protocol, verify_atlas_links
from .models import (
    AtlasLinkReport,
    ContradictionResolution,
    IfrResult,
    InventivePrinciple,
    MetisProtocolResult,
    MveSliceResult,
    SeparationAxis,
)
from .triz_data import CURATED_MATRIX_CELLS, TRIZ_39_PARAMETERS, TRIZ_40_PRINCIPLES

__all__ = [
    "CURATED_MATRIX_CELLS",
    "TRIZ_39_PARAMETERS",
    "TRIZ_40_PRINCIPLES",
    "AtlasLinkReport",
    "ContradictionResolution",
    "IfrResult",
    "InventivePrinciple",
    "MetisProtocolResult",
    "MveSliceResult",
    "SeparationAxis",
    "compile_ifr",
    "decode_contradiction",
    "reduce_to_mve",
    "run_metis_protocol",
    "verify_atlas_links",
]

__version__ = "1.0.2"
