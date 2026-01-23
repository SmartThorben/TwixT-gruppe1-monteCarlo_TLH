from .abstract_evaluation_function import EvaluationFunction
from .central_distance_eval_color_biased_cs import CentralDistanceEvalColorBiased
from .central_distance_eval_cs import CentralDistanceEval
from .dijkstra_distance_evaluation import DijkstraDistanceEvaluation
from .evaluation_strategy import EvaluationStrategy
from .no_evaluation import NoEvaluation
from .shortest_rest_network_eval import ShortestRestNetworkEval
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class EvaluationFactory:
    """creates different evaluation functions based on different evaluation strategy values."""

    @staticmethod
    def create(eval_strategy_name:str, player_color:PlayerColor, test_board: TwixtTestBoard)-> EvaluationFunction:
        try :
            eval_strategy = EvaluationStrategy(eval_strategy_name)
        except ValueError:
            eval_strategy = EvaluationStrategy.NO_EVALUATION


        match eval_strategy:
            case EvaluationStrategy.DUMMY:
                return CentralDistanceEval(player_color,eval_strategy_name)
            case EvaluationStrategy.CENTRAL_DISTANCE:
                return CentralDistanceEval(player_color,eval_strategy_name)
            case EvaluationStrategy.EGG:
                return CentralDistanceEvalColorBiased(player_color, eval_strategy_name)
            case EvaluationStrategy.SHORTEST_REST:
                return ShortestRestNetworkEval(player_color,eval_strategy_name)
            case EvaluationStrategy.DIJKSTRA:
                evaluation = DijkstraDistanceEvaluation(player_color,eval_strategy_name)
                evaluation.test_board = test_board
                return evaluation
            case EvaluationStrategy.NO_EVALUATION:
                return NoEvaluation()
            case _:
                raise Exception(f"Unknown evaluation strategy {eval_strategy}")