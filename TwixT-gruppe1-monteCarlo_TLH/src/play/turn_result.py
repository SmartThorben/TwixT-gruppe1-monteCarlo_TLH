from typing import Optional, NamedTuple

from ..player.player_color import PlayerColor


class TurnResult(NamedTuple):
    """
    Result of processing a single turn.
    
    Attributes:
        game_ended: Whether the game ended this turn
        winner: The winning player if game_ended and there's a winner, None otherwise
    """
    game_ended: bool
    winner: Optional[PlayerColor] = None
