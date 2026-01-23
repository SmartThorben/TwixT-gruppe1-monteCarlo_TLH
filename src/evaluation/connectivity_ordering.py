from src.evaluation.abstract_ordering import Ordering
from src.network.abstract_network import Network
from src.network.combined_network import CombinedNetwork
from src.player.player_color import PlayerColor
from src.twixt_board.twixt_board_data_structures import position_set, position


class ConnectivityOrdering(Ordering):
    def sort(self, free_list: position_set, color: PlayerColor | None, last_move: position | None = None,
             net_board: CombinedNetwork | None = None) -> list[position]:
        """
        sort free pegs according to:
        - being a knights_move to a set peg
        """

        if not isinstance(net_board, CombinedNetwork):
            raise TypeError("net_board must be of type CombinedNetwork")

        net = net_board.networks[color]

        preferred = list()
        # link partners for set pegs
        for peg in net_board.set_pegs[color]:
            neighbors = {neighbor for  neighbor, weight  in net[peg].items() if weight == Network.POSSIBLE }
            preferred.extend(neighbors)
        # rest
        rest = free_list - set(preferred)
        preferred.extend(rest)
        return preferred

    @property
    def name(self):
        return "connectivity ordering"

