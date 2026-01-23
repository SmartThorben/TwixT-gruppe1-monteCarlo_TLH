from ..board import ModelBoard, TestBoard
from ..player.player_color import PlayerColor
from .twixt_board_data_structures import link_sets, peg_sets
from .twixt_board_type import TwixtBoardType


class TwixtBoardAdapterState:
    def __init__(self,board:ModelBoard | TestBoard):
        self._board = board

    @property
    def board_type(self) -> TwixtBoardType:
        return TwixtBoardType.BOARD

    def check_won(self, color: PlayerColor) -> bool:

        return self._board.check_win(color.as_bool)

    def move_possible(self, color: PlayerColor) -> bool:
        return self._board.move_possible(color.as_bool)

    @property
    def size(self) -> int:
        return self._board.size

    @property
    def set_pegs(self) -> peg_sets:
        return {PlayerColor.from_bool(is_red): pegs for is_red, pegs in self._board.peg_positions.items()}

    @property
    def links(self) -> link_sets:
        links = dict()
        links[PlayerColor.RED] = set()
        links[PlayerColor.BLACK] = set()
        for (x1, y1, x2, y2, is_red) in self._board.links:
            link = frozenset(((x1, y1), (x2, y2)))
            if is_red :
                links[PlayerColor.RED].add(link)
            else:
                links[PlayerColor.BLACK].add(link)
        return  links