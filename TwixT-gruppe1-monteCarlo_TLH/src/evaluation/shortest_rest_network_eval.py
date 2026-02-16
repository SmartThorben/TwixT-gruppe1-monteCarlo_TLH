from collections import deque, defaultdict

from .abstract_evaluation_function import EvaluationFunction
from ..network.abstract_network import Network
from ..network.combined_network_test_board import CombinedNetworkTestBoard
from ..player.player_color import PlayerColor
from ..twixt_board.twixt_board_data_structures import position
from ..twixt_board.twixt_board_type import TwixtBoardType


class ShortestRestNetworkEval(EvaluationFunction):

    def __init__(self, maximizing_player_color: PlayerColor, name):
        super().__init__(maximizing_player_color,name)
        if Network.POSSIBLE != 1 or Network.LINKED != 0:
            raise ValueError(
                "This evaluation function is only working if the weight for a set link is 0 and for a possible link 1")

        # allow black as well as red to be the maximizer
        self._min_diff = self._min_diff_maximizer_red if maximizing_player_color == PlayerColor.RED else self._min_diff_maximizer_black

    @EvaluationFunction.test_board.setter
    def test_board(self, test_board: CombinedNetworkTestBoard):
        if test_board.board_type != TwixtBoardType.NETWORK:
            raise NotImplementedError("This evaluation functions works only with a network board")
        self._test_board = test_board

    def eval(self) -> float:
        """Evaluates the board position using as metrics how many missing but currently possible links are available
        for each player to connect the boarders
         """
        black_targets_dist = self._zero_one_bfs(PlayerColor.BLACK)
        red_targets_dist = self._zero_one_bfs(PlayerColor.RED)
        return self._min_diff(black_targets_dist, red_targets_dist)


    @staticmethod
    def _min_diff_maximizer_red(black_targets, red_targets):
        # the smaller, the better
        min_val_black = min(black_targets.values())
        min_val_red = min(red_targets.values())

        # one of the players has won, return best/worst value
        if min_val_black == 0:
           return -EvaluationFunction.WON_SCORE

        if min_val_red == 0:
           return EvaluationFunction.WON_SCORE

        if min_val_black == EvaluationFunction.MAX_SCORE and min_val_red == EvaluationFunction.MAX_SCORE:
            print(f"Draw both players cannot win any more red:{min_val_red}, black:{min_val_black}")

        return min_val_black - min_val_red

    @staticmethod
    def _min_diff_maximizer_black(black_targets, red_targets):
        # the smaller, the better
        min_val_black = min(black_targets.values())
        min_val_red = min(red_targets.values())

        # one of the players has won, return best/worst value
        if min_val_black == 0:
            return EvaluationFunction.WON_SCORE

        if min_val_red == 0:
            return -EvaluationFunction.WON_SCORE
        return min_val_red - min_val_black


    def _zero_one_bfs(self, color: PlayerColor) -> dict[position, float]:
        """ implements a 0-1-bsf shortest path search. Weights for set links in the network are assumed to be free i.e.
            0 and weights for possible links are 1. The speciality in the 01bfs algo is that links with weight 0 are
            prepended and with weight 1 are appended.
        """
        net = self._test_board.networks[color]
        # only set
        sources = self._test_board.sources[color]
        targets = self._test_board.targets[color]

        # as holes in sources are virtually connected to the source of the network with a placed link
        # we add them all to the queue and set their distance to zero

        distance = defaultdict(lambda: EvaluationFunction.MAX_SCORE)
        for peg in sources:
            distance[peg] = Network.LINKED

        queue = deque()
        queue.extend(sources)

        while queue:
            current = queue.popleft()
            for pos, weight in net[current].items():
                new = distance[current] + weight
                if new < distance[pos]:
                    distance[pos] = new
                    if pos in targets:
                        # only virtual link to real target so no neighbor search
                        continue
                    if weight == Network.LINKED:
                        queue.appendleft(pos)
                    else:
                        queue.append(pos)

        target_distances = {peg: distance[peg] for peg in targets}
        return target_distances
