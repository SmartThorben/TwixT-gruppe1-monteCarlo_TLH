from dataclasses import dataclass, field


@dataclass
class Move:
    """ Contains all information about a move.

     That is:
     The color of the player, that owns the move (player_color) and the position of the peg (position_of_peg)that is
     placed are mandatory, a list of links, that are to be removed before the placement of the peg (links_to_remove)
     is optional as well as a list of links to add (links_to_add) after the positioning of the peg.
     """
    player_color_char: str  # As defined by the Board, "R" is red, "B" is black
    position_of_peg: tuple[int, int]
    links_to_remove: list[tuple[int, int, int, int]] = field(default_factory=list)
    links_to_add: list[tuple[int, int, int, int]] = field(default_factory=list)
