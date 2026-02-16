from copy import deepcopy
from .board import Board


class TestBoard(Board):
    """
    Spielerindividuelles Testbrett für Minimax/Simulation.
    Nutzt die optimierten Sets aus Board:
    - peg_positions[color]
    - free_positions[color]

    Zusätzlich enthält diese Klasse Wrapper-Methoden, um die alte API
    (test_board_facade, ai_rule_player_cs, Evaluationsfunktionen)
    weiterhin zu unterstützen.
    """

    KNIGHTS_DISTANCES = [
        (1, 2), (2, 1), (-1, 2), (-2, 1),
        (1, -2), (2, -1), (-1, -2), (-2, -1)
    ]

    def __init__(self, board: Board):
        super().__init__(board.size)
        self.model_board: Board = board
        self.sync()

    # --------------------------------------------------------
    # SYNC
    # --------------------------------------------------------

    def sync(self) -> None:
        """Synchronisiert das TestBoard mit dem zentralen Board."""
        self.pegs = deepcopy(self.model_board.pegs)
        self.links = deepcopy(self.model_board.links)
        self.size = self.model_board.size

        self.peg_positions = {
            True: set(self.model_board.peg_positions[True]),
            False: set(self.model_board.peg_positions[False])
        }

        self.free_positions = {
            True: set(self.model_board.free_positions[True]),
            False: set(self.model_board.free_positions[False])
        }

    # --------------------------------------------------------
    # LEGACY API – für test_board_facade & KI
    # --------------------------------------------------------

    def get_free_positions(self, color: bool):
        return self.free_positions[color]

    def get_peg_positions(self, color: bool):
        return self.peg_positions[color]

    def link_partner_candidates(self, row: int, col: int, color: bool):
        return list(self.get_connected_candidates(row, col, color))

    def remove_peg(self, row: int, col: int, color: bool = None):
        """Kompatibel zur alten API (Farbe wird ignoriert)."""
        return super().remove_peg(row, col)

    # --------------------------------------------------------
    # MOVE GENERATION
    # --------------------------------------------------------

    def get_connected_candidates(self, row: int, col: int, color: bool):
        """Alle eigenen Pegs in Knight-Distanz."""
        for dx, dy in TestBoard.KNIGHTS_DISTANCES:
            x2, y2 = row + dx, col + dy
            if self.in_bounds(x2, y2) and self.pegs[x2][y2] == color:
                yield (x2, y2)

    def allow_connection(self, x1, y1, x2, y2, color):
        """Nutze exakt dieselbe Logik wie das echte Board."""
        return super().allow_connection(x1, y1, x2, y2, color)

    def get_next_moves(self, color: bool) -> list[dict]:
        moves = []
        free_positions = self.free_positions[color]
        my_pegs = self.peg_positions[color]

        # 1. Kandidaten sammeln
        candidate_moves = set()

        for (px, py) in my_pegs:
            for dx, dy in self.KNIGHTS_DISTANCES:
                x, y = px + dx, py + dy
                if (x, y) in free_positions:
                    candidate_moves.add((x, y))

        if not candidate_moves:
            candidate_moves = set(free_positions)

        # 2. Simulation
        for (row, col) in candidate_moves:

            if not self.set_peg(row, col, color):
                continue

            # Potenzielle Knight-Links
            potential_links = [
                (row, col, x2, y2)
                for (x2, y2) in self.get_connected_candidates(row, col, color)
            ]

            # Nur echte, erlaubte Links setzen
            applied_links = []
            for (x1, y1, x2, y2) in potential_links:
                if self.allow_connection(x1, y1, x2, y2, color):
                    if self.add_link(x1, y1, x2, y2, color):
                        applied_links.append((x1, y1, x2, y2))

            moves.append({
                "player_color": color,
                "position": (row, col),
                "links": applied_links
            })

            # Undo
            for (x1, y1, x2, y2) in applied_links:
                self.remove_link(x1, y1, x2, y2, color)

            self.remove_peg(row, col)

        return moves

    # --------------------------------------------------------
    # APPLY / UNDO
    # --------------------------------------------------------

    def apply_move(self, move: dict, color: bool) -> bool:
        (row, col) = move["position"]
        if not self.set_peg(row, col, color):
            return False

        for (x1, y1, x2, y2) in move["links"]:
            self.add_link(x1, y1, x2, y2, color)

        return True

    def undo_move(self, move: dict, color: bool) -> None:
        (row, col) = move["position"]

        for (x1, y1, x2, y2) in move["links"]:
            self.remove_link(x1, y1, x2, y2, color)

        self.remove_peg(row, col)