from abc import ABC

from ..player.player_color import PlayerColor
from ..player.player_configuration import PlayerConfiguration
from ..player.player_factory import PlayerFactory
from ..twixt_board.abstract_twixt_board_observer import TwixtBoardObserver
from ..twixt_board.abstract_twixt_model_board import TwixtModelBoard
from ..twixt_board.twixt_board_factory import TwixtBoardFactory
from ..ui.UI import UI


class SetupController(TwixtBoardObserver, ABC):
    """
    Handles setup and initialization of the game.
    Manages observer relationships between ModelBoard, UI, and Players.
    """

    def __init__(self):
        self._board: TwixtModelBoard = None
        self._ui: UI = None
        self.red_player = None
        self.black_player = None
        self._player_config: PlayerConfiguration = None
        self._player_factory = PlayerFactory()

    # --------------------------------------------------------
    # BOARD SETUP
    # --------------------------------------------------------

    def setup_board(self, size: int = 24, board_type:str = "board") -> None:
        """Create the ModelBoard"""
        self._board = TwixtBoardFactory.create_model(board_type,size)#ModelBoard(size)

    # --------------------------------------------------------
    # PLAYER SETUP
    # --------------------------------------------------------

    def create_players(self, player_config: PlayerConfiguration, board: TwixtModelBoard) -> None:
        """Create players based on configuration"""
        self._player_config = player_config
        player_entries = self._player_factory.create_players(player_config, board)

        for player, (player_color, _) in player_entries.items():
            if player_color == PlayerColor.RED:
                self.red_player = player
            elif player_color == PlayerColor.BLACK:
                self.black_player = player

    # --------------------------------------------------------
    # UI SETUP
    # --------------------------------------------------------

    def setup_ui(self, ui: UI) -> None:
        """Create and setup UI"""
        self._ui = ui

    # --------------------------------------------------------
    # OBSERVATION SETUP
    # --------------------------------------------------------

    def setup_observers(self) -> None:
        """Register PlayController as observer of ModelBoard"""
        self._board.register_observer(self)