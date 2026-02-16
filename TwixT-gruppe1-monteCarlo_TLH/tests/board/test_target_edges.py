from src.board.board import Board

def test_red_can_place_on_red_targets():
    """Rot DARF auf obere und untere rote Zielreihen (y = 0 und y = size-1), außer in den Ecken."""
    b = Board(10)

    # obere rote Reihe, aber ohne Ecke (0,0) und (9,0)
    for x in range(10):
        if (x, 0) in b.forbidden:
            assert b.set_peg(x, 0, True) is False
        else:
            assert b.set_peg(x, 0, True) is True

    b = Board(10)

    # untere rote Reihe, aber ohne Ecke (0,9) und (9,9)
    for x in range(10):
        if (x, 9) in b.forbidden:
            assert b.set_peg(x, 9, True) is False
        else:
            assert b.set_peg(x, 9, True) is True


def test_red_cannot_place_on_black_targets():
    """Rot darf NICHT auf schwarze Zielreihen (x = 0 oder x = size-1)."""
    b = Board(10)

    for y in range(10):
        assert b.set_peg(0, y, True) is False
        assert b.set_peg(9, y, True) is False


def test_black_can_place_on_black_targets():
    """Schwarz DARF auf die schwarzen Zielreihen (x = 0 und x = size-1), außer in den Ecken."""
    b = Board(10)

    # linke schwarze Spalte
    for y in range(10):
        if (0, y) in b.forbidden:
            assert b.set_peg(0, y, False) is False
        else:
            assert b.set_peg(0, y, False) is True

    b = Board(10)

    # rechte schwarze Spalte
    for y in range(10):
        if (9, y) in b.forbidden:
            assert b.set_peg(9, y, False) is False
        else:
            assert b.set_peg(9, y, False) is True


def test_black_cannot_place_on_red_targets():
    """Schwarz darf NICHT auf die roten Zielreihen (y = 0 oder y = size-1)."""
    b = Board(10)

    for x in range(10):
        assert b.set_peg(x, 0, False) is False
        assert b.set_peg(x, 9, False) is False
