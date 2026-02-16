import pytest
from src.board.board import Board
from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard

# --------------------------------------------------------
# 1. BOARD TESTS
# --------------------------------------------------------

def test_board_peg_and_link():
    board = Board()

    # Setze zwei Spielsteine
    assert board.set_peg(5, 5, True)
    assert board.set_peg(7, 6, True)

    # Ungültig: doppelt setzen
    assert not board.set_peg(5, 5, True)

    # Gültige Verbindung
    assert board.add_link(5, 5, 7, 6, True)

    # Ungültig: doppelte Verbindung
    assert not board.add_link(5, 5, 7, 6, True)

    # Entfernen der Verbindung
    assert board.remove_link(5, 5, 7, 6, True)

    # Entfernen nicht vorhandener Verbindung
    assert not board.remove_link(5, 5, 7, 6, True)

@pytest.mark.parametrize("x1,y1,x2,y2",[(2, 1, 3, 3),
                          (3, 1, 2, 3),
                          (4, 1, 3, 3),
                          (3, 2, 1, 3),
                          (3, 2, 2, 4),
                          (3, 2, 4, 4),
                          (4, 2, 2, 3),
                          (4, 2, 3, 4),
                          (5, 2, 3, 3)])
def test_no_crossing_link_accepted(x1,y1,x2,y2):
    board = Board()
    first_link = (2, 2, 4, 3)
    a1,b1,a2,b2 = first_link

    board.set_peg(a1, b1, True)
    board.set_peg(a2, b2,True)
    board.add_link(a1, b1, a2,b2,True)

    board.set_peg(x1,y1,True)
    board.set_peg(x2,y2,True)

    assert not board.add_link(x1,y1,x2,y2,True)


# --------------------------------------------------------
# 2. MODELBOARD TESTS
# --------------------------------------------------------

def test_modelboard_move_and_win():
    model = ModelBoard()

    # Setze Spielsteine für Rot
    assert model.set_peg(5, 1, True)
    assert model.set_peg(7, 2, True)

    # Verbindung setzen
    assert model.do_move(5, 0, True, [], [(5,1,7,2)])

    # Noch kein Sieg
    result = model.check_won()
    assert result["red"] is False
    assert result["black"] is False

# --------------------------------------------------------
# 3. TESTBOARD TESTS
# --------------------------------------------------------

def test_testboard_sync_and_action():
    board = Board()
    board.set_peg(3, 3, False)
    board.set_peg(5, 4, False)
    board.add_link(3, 3, 5, 4, False)

    testboard = TestBoard(board)

    # TestBoard sollte synchronisiert sein
    assert testboard.pegs[3][3] is False
    assert testboard.pegs[5][4] is False
    assert (3, 3, 5, 4, False) in testboard.links

    # Lokale Änderung
    assert testboard.set_peg(6, 6, False)
    assert testboard.add_link(5, 4, 6, 6, False)

    # Resync
    testboard.sync()
    assert testboard.pegs[6][6] is None  # wurde überschrieben
    assert (5, 4, 6, 6, False) not in testboard.links
