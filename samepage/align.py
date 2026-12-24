"""Match each English paragraph with its Spanish translation.

Right now ``compare`` only lines pages up when both have the same number of
blocks. On the others it cannot say which paragraph belongs with which, so a
wrong form number can slip through.
"""

from collections.abc import Sequence

from samepage.extract import Block

GAP = -0.6  # cost of leaving one block without a partner


def similarity(english: Block, spanish: Block) -> float:
    """Score how likely two blocks are to be translations of each other.

    Higher is better. Use only clues that do not depend on the language, such as
    shared facts (see ``samepage.facts.find_facts``) and length.
    """
    raise NotImplementedError


def align(english: Sequence[Block], spanish: Sequence[Block]) -> list[tuple[int, int]]:
    """Return (english index, spanish index) for every matched pair, in page order.

    A block may be left out when nothing on the other page matches it. Pairs never
    cross: if English 3 goes with Spanish 5, English 4 cannot go with Spanish 2.
    """
    raise NotImplementedError
