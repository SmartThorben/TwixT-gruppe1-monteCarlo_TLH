from .abstract_twixt_test_board import TwixtTestBoard
from .twixt_board_adapter_state import TwixtBoardAdapterState
from .twixt_board_data_structures import peg_sets, position
from ..board import TestBoard
from ..player.player_color import PlayerColor


class TwixtTestBoardAdapter(TwixtBoardAdapterState, TwixtTestBoard):
    def __init__(self, test_board: TestBoard):
        super().__init__(test_board)
        self._test_board = test_board

    def sync(self) -> None:
        self._test_board.sync()

    def link_partner_candidates(self, peg: position, color: PlayerColor) -> set[position]:
        x, y = peg
        return set(self._test_board.link_partner_candidates(x, y, color.as_bool))

    @property
    def empty_holes(self) -> peg_sets:
        return {PlayerColor.from_bool(is_red): pegs for is_red, pegs in self._board.free_positions.items()}

    def set_peg(self, peg: position, color: PlayerColor) -> bool:
        x, y = peg
        return self._test_board.set_peg(x, y, color.as_bool)

    def remove_peg(self, peg: position, color: PlayerColor) -> bool:
        x, y = peg
        return self._test_board.remove_peg(x, y, color.as_bool)

    def add_link(self, peg1: position, peg2: position, color: PlayerColor) -> bool:
        (x1, y1) = peg1
        (x2, y2) = peg2
        return self._test_board.add_link(x1, y1, x2, y2, color.as_bool)

    def remove_link(self, peg1: position, peg2: position, color: PlayerColor) -> bool:
        (x1, y1) = peg1
        (x2, y2) = peg2
        return self._test_board.remove_link(x1, y1, x2, y2, color.as_bool)
