# -*- coding: utf-8 -*-
"""SPECCUT 콘텐츠 묶음."""
from .common import CONFIG, BRANDS, CURATIONS, ALL_FILTERS, FILTER_LABEL, DISCLOSURE
from .art_earbuds import ARTICLE as ART_EARBUDS
from .art_appliance import ARTICLE as ART_APPLIANCE
from .art_desk import ARTICLE as ART_DESK

ARTICLES = [ART_EARBUDS, ART_APPLIANCE, ART_DESK]

__all__ = [
    "CONFIG", "BRANDS", "CURATIONS", "ALL_FILTERS", "FILTER_LABEL", "DISCLOSURE", "ARTICLES",
]
