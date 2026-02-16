from src.board.board import Board

def test_red_to_red_allowed():
    """Rot darf Rot verbinden."""
    b = Board(10)

    b.set_peg(2, 2, True)   # rot
    b.set_peg(3, 4, True)   # rot (Knight-Move)
    assert b.add_link(2, 2, 3, 4, True) is True


def test_black_to_black_allowed():
    """Schwarz darf Schwarz verbinden."""
    b = Board(10)

    b.set_peg(5, 5, False)  # schwarz
    b.set_peg(4, 7, False)  # schwarz (Knight-Move)
    assert b.add_link(5, 5, 4, 7, False) is True


def test_red_to_black_forbidden():
    """Rot darf keine schwarzen Steine verbinden."""
    b = Board(10)

    b.set_peg(2, 2, True)    # rot
    b.set_peg(3, 4, False)   # schwarz (Knight-Move)
    assert b.add_link(2, 2, 3, 4, True) is False


def test_black_to_red_forbidden():
    """Schwarz darf keine roten Steine verbinden."""
    b = Board(10)

    b.set_peg(6, 6, False)   # schwarz
    b.set_peg(8, 7, True)    # rot (Knight-Move)
    assert b.add_link(6, 6, 8, 7, False) is False


def test_link_with_empty_field_forbidden():
    """Verbindung mit mindestens einem leeren Feld ist verboten."""
    b = Board(10)

    b.set_peg(2, 2, True)
    # (3,4) ist leer
    assert b.add_link(2, 2, 3, 4, True) is False


def test_link_with_two_empty_fields_forbidden():
    """Verbindung zweier leerer Felder ist verboten."""
    b = Board(10)

    assert b.add_link(1, 1, 2, 3, True) is False
