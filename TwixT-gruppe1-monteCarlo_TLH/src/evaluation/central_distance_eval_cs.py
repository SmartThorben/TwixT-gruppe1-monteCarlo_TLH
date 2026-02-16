from .abstract_evaluation_function import EvaluationFunction
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class CentralDistanceEval(EvaluationFunction):
    """
    evaluates position on board using distance to board center red is maximizing, black minimizing player
    """
    def __init__(self, color: PlayerColor, name:str = ""):
        if name == "":
            name ="central_distance"

        super().__init__(color,name)

        self._center:float = -1
        self._test_board:TwixtTestBoard | None = None
        self._diff = self._diff_red_maximizer if color == PlayerColor.RED else self._diff_black_maximizer



    @EvaluationFunction.test_board.setter
    def test_board(self,board:TwixtTestBoard):
        self._test_board = board
        self._center = (board.size-1)/2

    def eval(self) -> float:
        if self._test_board is None:
            raise ValueError("You need to set the instances board facade first")

        total_red_dist,total_black_dist = self._red_black_distances()

        # smaller distances are better,
        return self._diff(total_red_dist,total_black_dist)

    @staticmethod
    def _diff_red_maximizer(total_red_dist:int,total_black_dist:int)->float:
        return   total_black_dist - total_red_dist

    @staticmethod
    def _diff_black_maximizer(total_red_dist:int,total_black_dist:int)->float:
        return total_red_dist - total_black_dist

    def _red_black_distances(self) -> tuple[int,int]:
        red_distance = 0
        black_distance = 0
        for peg in self._test_board.set_pegs[PlayerColor.RED]:
            red_distance += self._get_center_distance(peg[0], peg[1], PlayerColor.RED)

        for peg in self._test_board.set_pegs[PlayerColor.BLACK]:
            black_distance += self._get_center_distance(peg[0], peg[1],PlayerColor.BLACK)

        return red_distance, black_distance

    def _get_center_distance(self,x:int,y:int,color:PlayerColor)->float:
        """calculates central distance of peg position (x,y)"""
        dx = x-self._center
        dy = y-self._center
        return dx*dx + dy*dy
