"""
A reference written for a list of references in five citation styles. The
values are escaped and the names of journals and books are in italics, so the
result can be put on the page as such.
"""
from .apa import join_authors, to_apa
from .chicago import to_chicago
from .common import end_sentence, page_range
from .harvard import to_harvard
from .ieee import to_ieee
from .mla import to_mla

# (id, name shown above the citation, function), in alphabetical order
STYLES = [
    ("apa", "APA", to_apa),
    ("chicago", "Chicago", to_chicago),
    ("harvard", "Harvard", to_harvard),
    ("ieee", "IEEE", to_ieee),
    ("mla", "MLA", to_mla),
]

__all__ = ["STYLES", "end_sentence", "join_authors", "page_range", "to_apa", "to_chicago",
           "to_citations", "to_harvard", "to_ieee", "to_mla"]


def to_citations(reference):
    """[(id, name, citation)] for every style"""
    return [(style_id, name, style(reference)) for style_id, name, style in STYLES]
