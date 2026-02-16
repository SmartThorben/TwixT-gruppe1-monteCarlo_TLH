from typing import Dict, Tuple, Any

from .abstract_player import Player
from .ai_random_player import AIRandomPlayer
from .ai_rule_player_cs import AIRulePlayerCS
from .human_player import HumanPlayer
from .measured_player import MeasuredPlayer
from .minimax_player import MinimaxPlayer
from .mcts_player import MCTSPlayer
from .player_color import PlayerColor
from .player_configuration import PlayerConfiguration
from .player_type import PlayerType
from ..evaluation.evaluation_factory import EvaluationFactory
from ..evaluation.ordering_factory import OrderingFactory
from ..twixt_board.abstract_twixt_model_board import TwixtModelBoard
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard
from ..twixt_board.twixt_board_factory import TwixtBoardFactory

PlayerEntry = Tuple[PlayerColor, PlayerType]


class PlayerFactory:
    """Factory to create Player instances from PlayerConfiguration."""

    @staticmethod
    def create_player(color: PlayerColor, ptype: PlayerType, board: TwixtModelBoard, params: Dict[str, Any] = None) -> Player:
        """Create a single player instance.
        
        Args:
            color: Player color
            ptype: Player type
            board: Board instance for player initialization
            params: Optional parameters for player creation
            
        Returns:
            Player instance
        """
        if params is None:
            params = {}

        test_board: TwixtTestBoard = TwixtBoardFactory.create_test(board)
        eval_function = EvaluationFactory.create(params.get('eval_strategy'), color, test_board)
        ordering = OrderingFactory.create(params.get('ordering_strategy', "no ordering"), board.size)
        depth = params.get('depth', 3)

        match ptype:
            case PlayerType.HUMAN:
                return HumanPlayer(color, test_board)
            case PlayerType.RANDOM:
                return MeasuredPlayer(AIRandomPlayer(color, test_board ))
            case PlayerType.AIRULE:
                # If params request MCTS, create MCTSPlayer; otherwise default to Minimax
                if params.get('algorithm') == 'mcts':
                    return MeasuredPlayer(MCTSPlayer(color, test_board, params=params))
                # Get max depth from params, default to 3
                return MeasuredPlayer(MinimaxPlayer(color, test_board, eval_function, ordering, depth=depth))
            case PlayerType.AIRULECS:
                return MeasuredPlayer(AIRulePlayerCS(color, test_board, eval_function, ordering, depth))
            case _:
                raise ValueError(f"Unsupported player type: {ptype}")

    @staticmethod
    def create_players(config: PlayerConfiguration, board: TwixtModelBoard) -> Dict[Player, PlayerEntry]:
        """Create player instances from a PlayerConfiguration.
        
        Args:
            config: PlayerConfiguration instance
            board: Board instance for player initialization
            
        Returns:
            Dictionary mapping Player instances to their (color, type) tuples
        """
        entries: Dict[Player, PlayerEntry] = {}
        
        # Create red player
        red_player = PlayerFactory.create_player(
            PlayerColor.RED,
            config.red_player_type,
            board,
            config.red_player_params
        )
        entries[red_player] = (PlayerColor.RED, config.red_player_type)
        
        # Create black player
        black_player = PlayerFactory.create_player(
            PlayerColor.BLACK,
            config.black_player_type,
            board,
            config.black_player_params
        )
        entries[black_player] = (PlayerColor.BLACK, config.black_player_type)
        
        return entries