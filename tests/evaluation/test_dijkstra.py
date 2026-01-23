import pytest
from src.evaluation.dijkstra_distance_evaluation import DijkstraDistanceEvaluation
from src.network.combined_network_board import CombinedNetworkBoard
from src.board.model_board import ModelBoard
from src.board.test_board import TestBoard
from src.player.player_color import PlayerColor
from src.rules.twixt_rules import TwixtRules
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


# ------------------------------------------------------------
# 1. BASIS: LEERES BOARD
# ------------------------------------------------------------

def test_dijkstra_empty_board_symmetry():
    tb_red = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra_red = DijkstraDistanceEvaluation(PlayerColor.RED, "dijkstra red")
    dijkstra_red.test_board = tb_red

    tb_black = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra_black = DijkstraDistanceEvaluation(PlayerColor.BLACK, "dijkstra black")
    dijkstra_black.test_board = tb_black

    red_score = dijkstra_red.eval()
    black_score = dijkstra_black.eval()

    assert red_score == 0
    assert black_score == 0


# ------------------------------------------------------------
# 2. KOSTENFUNKTION
# ------------------------------------------------------------

def test_cost_function():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    assert dijkstra._cost((5, 5), True) == 1  # leer

    test_board.set_peg((5, 5), PlayerColor.RED)
    assert dijkstra._cost((5, 5), True) == 0  # eigener Stein
    assert dijkstra._cost((5, 5), False) == DijkstraDistanceEvaluation.COST_INF  # gegnerischer Stein


# ------------------------------------------------------------
# 3. START- UND ZIELKANTEN
# ------------------------------------------------------------

def test_start_goal_positions():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    red_start = dijkstra._start_positions(True)
    red_goal = dijkstra._goal_positions(True)

    assert all(y == 0 for _, y in red_start)
    assert all(y == test_board.size - 1 for _, y in red_goal)

    dijkstra_black = DijkstraDistanceEvaluation(PlayerColor.BLACK)
    dijkstra_black.test_board = test_board
    black_start = dijkstra_black._start_positions(False)
    black_goal = dijkstra_black._goal_positions(False)

    assert all(x == 0 for x, _ in black_start)
    assert all(x == test_board.size - 1 for x, _ in black_goal)

# ------------------------------------------------------------
# 4. KNIGHT-MOVE-NACHBARN
# ------------------------------------------------------------

def test_neighbors_knight_moves():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    neighbors = list(dijkstra._neighbors((5, 5)))
    assert len(neighbors) == 8
    for x, y in neighbors:
        assert TwixtRules.in_bounds(24,x, y)


# ------------------------------------------------------------
# 5. DIJKSTRA: STEIN VERBESSERT DISTANZ
# ------------------------------------------------------------

def test_dijkstra_improves_with_own_peg():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    base = dijkstra._dijkstra_distance(True)

    test_board.set_peg((5, 0), PlayerColor.RED)
    test_board.set_peg((7, 2), PlayerColor.RED)
    test_board.add_link((5, 0), (7, 2), PlayerColor.RED)
    improved = dijkstra._dijkstra_distance(True)

    assert improved < base


# ------------------------------------------------------------
# 6. DIJKSTRA: BLOCKADE VERSCHLECHTERT DISTANZ
# ------------------------------------------------------------

def test_dijkstra_worse_with_block():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    test_board.set_peg((5, 0), PlayerColor.RED)
    test_board.set_peg((6, 2), PlayerColor.RED)
    test_board.add_link((5, 0), (6, 2), PlayerColor.RED)

    base = dijkstra._dijkstra_distance(True)
    # Schwarz blockiert Rot
    for x in range(0, 24):
        test_board.set_peg((x, 7), PlayerColor.BLACK)
        test_board.set_peg((x, 8), PlayerColor.BLACK)

    blocked = dijkstra._dijkstra_distance(True)

    assert blocked > base


# ------------------------------------------------------------
# 7. EVALUATE: FAST-GEWINN
# ------------------------------------------------------------

def test_evaluate_near_win():
    test_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))
    dijkstra = DijkstraDistanceEvaluation(PlayerColor.RED)
    dijkstra.test_board = test_board

    # Rot baut fast eine vertikale Linie
    for y in range(0, 23):
        test_board.set_peg((10, y), PlayerColor.RED)
    val = dijkstra.eval()
    assert val > 0  # Rot ist klar im Vorteil


# ------------------------------------------------------------
# 8. APPLY / UNDO KONSISTENZ
# ------------------------------------------------------------

def test_apply_undo_consistency():
    tb = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))

    # Set a peg
    peg =(5,5)
    tb.set_peg(peg, PlayerColor.RED)
    assert (peg in tb.set_pegs[PlayerColor.RED]) == True
    assert (peg  in tb.empty_holes[PlayerColor.RED]) == False

    # Remove a peg
    tb.remove_peg((5, 5), PlayerColor.RED)
    assert (peg  in tb.set_pegs[PlayerColor.RED]) == False
    assert (peg  in tb.empty_holes[PlayerColor.RED]) == True


# ------------------------------------------------------------
# 9. MOVE-GENERIERUNG
# ------------------------------------------------------------

def test_move_generation_basic():
    tb = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network",24))

    # Get available empty positions for Red
    free_positions = tb.empty_holes[PlayerColor.RED]
    assert len(free_positions) > 0