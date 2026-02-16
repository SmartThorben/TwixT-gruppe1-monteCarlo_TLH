from ..evaluation.abstract_ordering import Ordering
from ..network.network_utils import NetworkUtils
from ..player.player_color import PlayerColor
from ..twixt_board.twixt_board_data_structures import position_set


class LastMoveProximityOrdering(Ordering):
    """
    Ordering strategy that prioritizes pegs based on:
    1. Knight Move distance to the last move (Knight Moves = highest priority)
    2. Distance to the last move (closer is better)
    3. Direction towards the goal/start line (y-direction for RED, x-direction for BLACK)
    
    Knight Moves are prioritized because they are the only moves that can create links in TwixT.
    Knight Move offsets: (±2, ±1) and (±1, ±2)
    
    For RED player: Direction is y-axis (moving towards y=0 or y=boardsize-1)
    For BLACK player: Direction is x-axis (moving towards x=0 or x=boardsize-1)
    """
    KNIGHTS_DISTANCES = [
        (1, 2), (2, 1), (-1, 2), (-2, 1),
        (1, -2), (2, -1), (-1, -2), (-2, -1)
    ]
    
    KNIGHT_MOVE_BONUS = 5  # Weight for prioritizing Knight Moves (smaller than DIRECTION_BONUS)
    DIRECTION_BONUS_FACTOR = 1  # Weight for direction bonus in scoring

    def __init__(self, board_size: int):
        self.board_size = board_size
    
    @property
    def name(self):
        return "Last Move Proximity"
    
    def sort(self, free_list: position_set, color: PlayerColor | None, last_move: tuple[int, int] | None = None, net=None) -> list[tuple[int, int]]:
        """
        Sort free pegs by proximity to last move and direction towards goal.
        
        Prioritization:
        1. Knight Moves to last move (highest priority - can create links)
        2. Proximity to last move (closer is better)
        3. Direction towards goal/start line
        
        Args:
            free_list: List of free peg positions (x, y)
            color: The color of the player (RED or BLACK)
            last_move: The position of the last move (x, y), or None if no last move
        
        Returns:
            Sorted list of free peg positions
        """
        if last_move is None or color is None:
            return list(free_list)
            
        sorted_pegs = sorted(free_list, key=lambda peg: self.score(peg, last_move, color))
        return sorted_pegs
    
    def score(self, peg: tuple[int, int], last_move: tuple[int, int], color: PlayerColor) -> tuple[float, int, int]:
        """
        Calculate composite score for a peg. Lower scores are better.
        
        The score combines:
        1. Distance to last move (Chebyshev distance) - closer is better
        2. Knight Move status - Knight Moves are prioritized as they can create links
        3. Direction towards goal/start line
        
        All factors are combined into a single composite score.
        """
        x, y = peg
        last_x, last_y = last_move
        
        # Distance to last move (Chebyshev distance)
        distance = max(abs(x - last_x), abs(y - last_y))
        
        # Check if this is a Knight Move (prioritized because only Knight moves can create links)
        is_knight_move = self._is_knight_move(peg, last_move)
        knight_bonus = -self.KNIGHT_MOVE_BONUS if is_knight_move else 0  # Negative = better score
        
        # Direction bonus based on player color
        if color == PlayerColor.RED:
            # RED wants to move in y direction (towards goal at y=0 or y=boardsize-1)
            direction_bonus = min(y, self.board_size - 1 - y)
        else: 
            # BLACK wants to move in x direction (towards goal at x=0 or x=boardsize-1)
            direction_bonus = min(x, self.board_size - 1 - x)
        
        # Composite score: distance + knight_bonus + direction_bonus
        # - Closer pegs have lower distance (better)
        # - Knight moves get bonus (lower = better)
        # - Pegs in good direction get bonus (lower = better)
        composite_score = distance + knight_bonus + (direction_bonus * self.DIRECTION_BONUS_FACTOR)
        
        return (composite_score, x, y)
    
    def _is_knight_move(self, peg: tuple[int, int], last_move: tuple[int, int]) -> bool:
        """
        Check if peg is in Knight Move distance from last_move.
        Knight Moves: (±1, ±2) or (±2, ±1)
        """
        dx = peg[0] - last_move[0]
        dy = peg[1] - last_move[1]
        return (dx, dy) in NetworkUtils._KNIGHTS_DISTANCES
