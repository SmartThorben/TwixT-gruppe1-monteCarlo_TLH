from .abstract_network import Network
from .combined_network import CombinedNetwork
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_game_state import TwixtGameState
from ..twixt_board.twixt_board_data_structures import position


class CombinedNetworkBoard(CombinedNetwork,TwixtGameState):

    def __init__(self, size):
        super().__init__(size)

    def check_won(self, color: PlayerColor) -> bool:
        # for winning there needs to be at last one peg set in source and target
        source_pegs = self.set_pegs[color] & self._sources[color]
        if source_pegs:
            target_pegs = self.set_pegs[color] & self._targets[color]
            if target_pegs:
                return self._path_found(source_pegs, target_pegs, color)
        return False

    def move_possible(self, color: PlayerColor) -> bool:
        return bool(self._empty_holes[color])

    def _path_found(self, source_pegs: set[position], target_pegs: set[position], color: PlayerColor) -> bool:
        """ do dfs from source pegs to find an existing path """
        if source_pegs and target_pegs:
            visited = set()
            todo = list()
            net = self._networks[color]

            while source_pegs:
                todo.append(source_pegs.pop())
                while todo:
                    next_peg = todo.pop()
                    if next_peg in visited:
                        continue
                    visited.add(next_peg)
                    for neighbor, weight in net.get(next_peg, {}).items():
                        # look only at existing links
                        if weight == Network.LINKED:
                            if neighbor in target_pegs:
                                return True
                            todo.append(neighbor)
        return False
