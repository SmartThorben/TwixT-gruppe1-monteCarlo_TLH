from .combined_network_board import CombinedNetworkBoard
from .combined_network_model_board import CombinedNetworkModelBoard
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard
from ..twixt_board.twixt_board_data_structures import position


class CombinedNetworkTestBoard(CombinedNetworkBoard,TwixtTestBoard):
    def __init__(self, board: CombinedNetworkModelBoard):
        super().__init__(board.size)
        self.model_board: CombinedNetworkModelBoard = board
        self.sync()

    def sync(self) -> None:
        self._networks = self.model_board.copy_networks()
        self._sources = self.model_board.copy_sources()
        self._targets = self.model_board.copy_targets()
        self._size = self.model_board.size
        self._set_pegs = self.model_board.copy_set_pegs()
        self._empty_holes = self.model_board.copy_empty_holes()
        self._links = self.model_board.copy_links()

    def link_partner_candidates(self, peg: position, color: PlayerColor) -> set[position]:
        """
        use set operations to find possible link candidates from intersection of the pegs adjacency list
        and set pegs
        """

        return self.set_pegs[color] & self.networks[color].get(peg, {}).keys()
