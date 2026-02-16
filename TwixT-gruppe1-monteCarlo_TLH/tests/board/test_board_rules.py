from src.board import Board  # ggf. Pfad anpassen

def test_set_peg_forbidden_corner():
    b = Board(size=6)
    assert b.set_peg(0, 0, True) is False

def test_set_peg_opponent_goal_edge():
    b = Board(size=6)
    # rot darf nicht links/rechts => col 0 / col 5
    assert b.set_peg(0, 2, True) is False
    # schwarz darf nicht oben/unten => row 0 / row 5
    assert b.set_peg(2, 0, False) is False

def test_add_link_knight_move_only():
    b = Board(size=6)
    assert b.set_peg(1, 1, True)
    assert b.set_peg(2, 2, True)
    assert b.add_link(1, 1, 2, 2, True) is False  # kein knight move

def test_add_link_ok():
    b = Board(size=6)
    assert b.set_peg(1, 1, True)
    assert b.set_peg(2, 3, True)
    assert b.add_link(1, 1, 2, 3, True) is True
