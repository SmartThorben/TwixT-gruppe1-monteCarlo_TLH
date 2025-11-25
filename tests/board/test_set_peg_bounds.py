from src.board.board import Board


def test_set_peg_out_of_bounds_positive():
    """Steine außerhalb des Boards (zu groß) müssen abgelehnt werden."""
    b = Board(10)

    # 10 ist bereits außerhalb, gültig wäre 0–9
    assert b.set_peg(10, 5, True) is False
    assert b.set_peg(5, 10, False) is False
    assert b.set_peg(11, 11, True) is False


def test_set_peg_out_of_bounds_negative():
    """Steine mit negativen Koordinaten müssen abgelehnt werden."""
    b = Board(10)

    assert b.set_peg(-1, 5, True) is False
    assert b.set_peg(5, -1, False) is False
    assert b.set_peg(-3, -3, True) is False


def test_set_peg_on_forbidden_corner():
    """Vier verbotene Ecken dürfen niemals gesetzt werden."""
    b = Board(10)

    forbidden = [(0, 0), (0, 9), (9, 0), (9, 9)]
    for x, y in forbidden:
        assert b.set_peg(x, y, True) is False
        assert b.set_peg(x, y, False) is False


def test_set_peg_valid_inside_board():
    """Ein erlaubter, freier Punkt im Board soll funktionieren."""
    b = Board(10)

    assert b.set_peg(4, 4, True) is True
    assert b.pegs[4][4] is True


def test_set_peg_on_occupied_field():
    """Ein bereits belegtes Feld darf nicht erneut belegt werden."""
    b = Board(10)

    assert b.set_peg(3, 3, True) is True
    assert b.set_peg(3, 3, False) is False
    assert b.set_peg(3, 3, True) is False


def test_set_peg_on_opponents_target():
    """
    Rot darf nicht auf schwarzen Zielreihen setzen,
    Schwarz nicht auf roten Zielreihen.
    """
    b = Board(10)

    # rot -> y = 0 oder y = 9 verboten für schwarz
    assert b.set_peg(5, 0, False) is False
    assert b.set_peg(5, 9, False) is False

    # schwarz -> x = 0 oder x = 9 verboten für rot
    assert b.set_peg(0, 5, True) is False
    assert b.set_peg(9, 5, True) is False
