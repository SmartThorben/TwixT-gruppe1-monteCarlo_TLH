import heapq

from .abstract_evaluation_function import EvaluationFunction
from ..network.network_utils import NetworkUtils
from ..player.player_color import PlayerColor
from ..rules.twixt_rules import TwixtRules
from ..twixt_board.twixt_board_data_structures import position


class DijkstraDistanceEvaluation(EvaluationFunction):
    # --------------------------------------------------------
    # DIJKSTRA-EVALUATION
    # --------------------------------------------------------
    COST_INF = float(10000)

    def __init__(self, maximizing_player_color: PlayerColor, name: str = "dijkstra"):
        super().__init__(maximizing_player_color, name)

    def _start_positions(self, color: bool):
        # Roter Spieler (True) verbindet oben (y==0) mit unten (y==size-1).
        # Schwarzer Spieler (False) verbindet links (x==0) mit rechts (x==size-1).
        if color:
            return [(x, 0) for x in range(1, self._test_board.size - 1)]
        else:
            return [(0, y) for y in range(1, self._test_board.size - 1)]

    def _goal_positions(self, color: bool):
        if color:
            return [(x, self._test_board.size - 1) for x in range(1, self._test_board.size - 1)]
        else:
            return [(self._test_board.size - 1, y) for y in range(1, self._test_board.size - 1)]

    def _cost(self, pos: position, color: bool) -> float:
        #peg = self._test_board._test_board.pegs[pos[0]][pos[1]]
        has_color = pos in self._test_board.set_pegs[PlayerColor.from_bool(color)]
        if has_color:
            return 0.0
        empty = self._test_board.empty_holes
        is_empty = pos in (empty[PlayerColor.RED] | empty[PlayerColor.BLACK])
        if is_empty:
            return 1.0
        return self.COST_INF

    def _neighbors(self, pos):
        for dx, dy in NetworkUtils._KNIGHTS_DISTANCES:
            x2, y2 = pos[0] + dx, pos[1] + dy
            if TwixtRules.in_bounds(self._test_board.size, x2, y2):
                yield (x2, y2)

    def _dijkstra_distance(self, color: bool) -> float:
        pq = []
        dist = {}

        # Startknoten: Distanz = 0
        for pos in self._start_positions(color):
            dist[pos] = 0.0
            heapq.heappush(pq, (0.0, pos))

        goal_positions = set(self._goal_positions(color))

        while pq:
            d, pos = heapq.heappop(pq)

            if pos in goal_positions:
                return d

            if d > dist.get(pos, self.COST_INF):
                continue

            for nb in self._neighbors(pos):
                step_cost = self._cost(nb, color)
                if step_cost == self.COST_INF:
                    continue
                new_cost = d + step_cost
                if new_cost < dist.get(nb, self.COST_INF):
                    dist[nb] = new_cost
                    heapq.heappush(pq, (new_cost, nb))

        return self.COST_INF

    def eval(self) -> float:
        my_dist = self._dijkstra_distance(self._maximizing_player_color.as_bool)
        opp_dist = self._dijkstra_distance(self._maximizing_player_color.other_player.as_bool)

        return opp_dist - my_dist
