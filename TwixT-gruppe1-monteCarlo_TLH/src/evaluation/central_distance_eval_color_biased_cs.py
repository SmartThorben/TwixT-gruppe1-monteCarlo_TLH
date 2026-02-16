from .central_distance_eval_cs import CentralDistanceEval
from ..player.player_color import PlayerColor


class CentralDistanceEvalColorBiased(CentralDistanceEval):
    """
    evaluates position on board using distance to board center biased red is maximizing, black minimizing player
    """
    def __init__(self, color:PlayerColor, name=""):
        if name == "":
            name = "central_distance color biased"
        super().__init__(color,name)

    def _get_center_distance(self, x: int, y: int, color:PlayerColor) -> float:
        """calculates central distance of peg position (x,y)"""
        bias = 0.3
        dx = x - self._center
        dy = y - self._center
        if color == PlayerColor.RED:
            dy *= bias
        else:
            dx *= bias
        return dx * dx + dy * dy
