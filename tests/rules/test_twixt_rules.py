import pytest
from src.rules.twixt_rules import TwixtRules


def test_in_bounds():
    size = 5
    assert TwixtRules.in_bounds(size, 0, 0)
    assert TwixtRules.in_bounds(size, 4, 4)
    assert not TwixtRules.in_bounds(size, -1, 0)
    assert not TwixtRules.in_bounds(size, 0, 5)


def test_is_opponent_target_row():
    size = 6

    # rot darf NICHT links/rechts (col 0 oder col size-1)
    assert TwixtRules.is_opponent_target_row(size, 0, 3, True) is True
    assert TwixtRules.is_opponent_target_row(size, size - 1, 3, True) is True

    # rot darf oben/unten (row 0 oder row size-1)
    assert TwixtRules.is_opponent_target_row(size, 3, 0, True) is False
    assert TwixtRules.is_opponent_target_row(size, 3, size - 1, True) is False


def test_is_knight_move():
    assert TwixtRules.is_knight_move(0, 0, 1, 2)
    assert TwixtRules.is_knight_move(0, 0, 2, 1)
    assert not TwixtRules.is_knight_move(0, 0, 2, 2)
    assert not TwixtRules.is_knight_move(0, 0, 0, 0)


def test_line_cross_proper_intersection():
    # Diagonalen im Quadrat schneiden sich
    assert TwixtRules.line_cross(0, 0, 4, 4, 0, 4, 4, 0)


def test_line_cross_endpoint_touch_is_not_cross():
    # teilen sich Endpunkt -> soll False sein
    assert not TwixtRules.line_cross(0, 0, 2, 2, 2, 2, 4, 0)


def test_correct_knight_move_bounds_and_distinct():
    size = 6
    assert TwixtRules.correct_knight_move(size, 0, 0, 1, 2)
    assert not TwixtRules.correct_knight_move(size, 0, 0, 0, 0)
    assert not TwixtRules.correct_knight_move(size, -1, 0, 1, 2)
