import pytest
import random

from src.player.mcts_player import MCTSPlayer
from src.player.player_color import PlayerColor
from src.twixt_board.twixt_board_factory import TwixBoardFactory


def test_mcts_player_basic_move():
    # create a small model board and test board for player
    model = TwixBoardFactory.create_model("board", 6)
    test_board = TwixBoardFactory.create_test(model)

    player = MCTSPlayer(PlayerColor.RED, test_board, params={"iterations": 20, "exploration_constant": 1.0})

    mv = player.get_move()
    assert mv is not None
    assert hasattr(mv, 'position')


if __name__ == '__main__':
    pytest.main([__file__])
