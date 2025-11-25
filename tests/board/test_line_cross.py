from src.board.board import Board


# ------------------------------------------------------------
# 1) KNIGHT-MOVES — gleichfarbig — schneiden → VERBOTEN
# ------------------------------------------------------------
def test_knight_moves_cross_same_color():
    """
    Zwei echte Knight-Move-Linien gleicher Farbe,
    die sich im Inneren schneiden → VERBOTEN.
    A→B = (2,2) → (4,3)
    C→D = (3,1) → (1,3)
    Diese schneiden sich garantiert.
    """
    b = Board(10)

    # Linie 1 (rot)
    b.set_peg(2, 2, True)
    b.set_peg(4, 3, True)
    assert b.add_link(2, 2, 4, 3, True)

    # Linie 2 (rot)
    b.set_peg(3, 1, True)
    b.set_peg(1, 3, True)

    # MUSS VERBOTEN SEIN
    assert b.add_link(3, 1, 1, 3, True) is False


# ------------------------------------------------------------
# 2) KNIGHT-MOVES — unterschiedliche Farbe — schneiden → VERBOTEN
# ------------------------------------------------------------
def test_knight_moves_cross_different_color():
    """
    Zwei Knight-Move-Linien verschiedener Farbe,
    die sich schneiden → TROTZDEM VERBOTEN.
    """
    b = Board(10)

    # Linie rot
    b.set_peg(2, 2, True)
    b.set_peg(4, 3, True)
    assert b.add_link(2, 2, 4, 3, True)

    # Linie schwarz
    b.set_peg(3, 1, False)
    b.set_peg(1, 3, False)

    # MUSS VERBOTEN SEIN
    assert b.add_link(3, 1, 1, 3, False) is False


# ------------------------------------------------------------
# 3) Kein Schnitt — erlaubte Knight-Moves
# ------------------------------------------------------------
def test_knight_moves_no_cross():
    """
    Zwei Knight-Move-Linien ohne Schnitt → ERLAUBT.
    """
    b = Board(10)

    # Linie 1
    b.set_peg(2, 2, True)
    b.set_peg(4, 3, True)
    assert b.add_link(2, 2, 4, 3, True)

    # Linie 2 (weit weg)
    b.set_peg(7, 7, True)
    b.set_peg(8, 5, True)

    assert b.add_link(7, 7, 8, 5, True) is True


# ------------------------------------------------------------
# 4) Endpunktberührung → KEIN Schnitt
# ------------------------------------------------------------
def test_knight_endpoints_touch_allowed():
    """
    Endpunktberührung gilt NICHT als Schnitt (TwixT-Regel).
    """
    b = Board(10)

    b.set_peg(2, 2, True)
    b.set_peg(4, 3, True)
    assert b.add_link(2, 2, 4, 3, True)

    b.set_peg(4, 3, True)
    b.set_peg(6, 4, True)

    # Endpunkt berührt direkt: erlaubt
    assert b.add_link(4, 3, 6, 4, True) is True


# ------------------------------------------------------------
# 5) Parallele Knight-Move-Linien → KEIN Schnitt
# ------------------------------------------------------------
def test_knight_parallel_no_cross():
    """
    Zwei parallele Knight-Moves → KEIN Schnitt.
    """
    b = Board(10)

    b.set_peg(1, 1, True)
    b.set_peg(2, 3, True)
    assert b.add_link(1, 1, 2, 3, True)

    b.set_peg(3, 1, True)
    b.set_peg(4, 3, True)

    assert b.add_link(3, 1, 4, 3, True)


# ------------------------------------------------------------
# 6) Klassischer X-Cross — mit Knight-Moves
# ------------------------------------------------------------
def test_knight_moves_big_x_cross():
    """
    Größeres X-Muster aus Knight-Moves → klarer Schnitt → VERBOTEN.
    """
    b = Board(10)

    # Diagonale 1
    b.set_peg(1, 1, True)
    b.set_peg(3, 2, True)
    assert b.add_link(1, 1, 3, 2, True)

    # Diagonale 2
    b.set_peg(3, 1, True)
    b.set_peg(1, 2, True)

    # Schnittpunkt in der Mitte
    assert b.add_link(3, 1, 1, 2, True) is False
