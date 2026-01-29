from dataclasses import dataclass


@dataclass
class PlayerMeasurements:
    """
    Collection of measurements within a play from one player
    """

    total_move_time: int
    first_peg_position: tuple[int, int] | None
    no_of_moves: int
    node_count: int = 0  # Anzahl expandierter Knoten
