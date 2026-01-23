from ..board import ModelBoard, TestBoard
from ..network.combined_network_model_board import CombinedNetworkModelBoard
from ..network.combined_network_test_board import CombinedNetworkTestBoard
from .abstract_twixt_model_board import TwixtModelBoard
from .abstract_twixt_test_board import TwixtTestBoard
from .twixt_board_type import TwixtBoardType
from .twixt_model_board_adapter import TwixtModelBoardAdapter
from .twixt_test_board_adapter import TwixtTestBoardAdapter


class TwixtBoardFactory:
    @staticmethod
    def create_model(board_type_name: str, size: int) -> TwixtModelBoard:
        try:
            board_type = TwixtBoardType(board_type_name)
        except KeyError:
            raise ValueError(f"Invalid board type: {board_type_name} in model board creation")

        board = None
        match board_type:
            case TwixtBoardType.BOARD:
                board = TwixtModelBoardAdapter(ModelBoard(size))
            case TwixtBoardType.NETWORK:
                board = CombinedNetworkModelBoard(size)
            case _:
                raise ValueError(f"board type: {board_type} not implemented in the board factory")

        return board

    @staticmethod
    def create_test(twixt_model_board: TwixtModelBoard) -> TwixtTestBoard:

        board = None
        match twixt_model_board.board_type:
            case TwixtBoardType.BOARD:
                if isinstance(twixt_model_board, TwixtModelBoardAdapter):
                    test_board = TestBoard(twixt_model_board.model_board)
                    board = TwixtTestBoardAdapter(test_board)
                else:
                    raise ValueError("You need to provide TwixtModelBoardAdapter Instance as parameter")
            case TwixtBoardType.NETWORK:
                if isinstance(twixt_model_board, CombinedNetworkModelBoard):
                    board = CombinedNetworkTestBoard(twixt_model_board)
                else:
                    raise ValueError("You need to provide CombinedNetworkModelBoard Instance as parameter")
            case _:
                raise ValueError(f"board type: {twixt_model_board.board_type} not implemented in the board factory")

        return board
