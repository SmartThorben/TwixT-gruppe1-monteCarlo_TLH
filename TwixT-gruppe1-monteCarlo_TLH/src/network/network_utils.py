from ..twixt_board.twixt_board_data_structures import position


class NetworkUtils:
    # relative positions of the second peg, if a knights move away
    _KNIGHTS_DISTANCES = {(1, 2), (-1, 2), (1, -2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1)}

    # positions of the 2 pegs that might create a crossing link relative to the first peg of the link
    _CROSSING_LINKS = {
        (2, 1): {
            ((0, -1), (1, 1)), ((1, -1), (0, 1)), ((2, -1), (1, 1)), ((1, 0), (-1, 1)), ((1, 0), (0, 2)),
            ((1, 0), (2, 2)), ((2, 0), (0, 1)), ((2, 0), (1, 2)), ((3, 0), (1, 1))
    },
        (-2, 1): {
            ((0, -1), (-1, 1)), ((-1, -1), (0, 1)), ((-2, -1), (-1, 1)), ((-1, 0), (1, 1)), ((-1, 0), (0, 2)),
            ((-1, 0), (-2, 2)), ((-2, 0), (0, 1)), ((-2, 0), (-1, 2)), ((-3, 0), (-1, 1))
        },
        (-1, 2): {
            ((1, 0), (-1, 1)), ((1, 1), (-1, 0)), ((1, 2), (-1, 1)), ((0, 1), (-1, -1)), ((0, 1), (-2, 0)),
            ((0, 1), (-2, 2)), ((0, 2), (-1, 0)), ((0, 2), (-2, 1)), ((0, 3), (-1, 1))
        },
        (1, 2): {
            ((-1, 0), (1, 1)), ((-1, 1), (1, 0)), ((-1, 2), (1, 1)), ((0, 1), (1, -1)), ((0, 1), (2, 0)),
            ((0, 1), (2, 2)), ((0, 2), (1, 0)), ((0, 2), (2, 1)), ((0, 3), (1, 1))
        },
        (2, -1): {
            ((0, 1), (1, -1)), ((1, 1), (0, -1)), ((2, 1), (1, -1)), ((1, 0), (-1, -1)), ((1, 0), (0, -2)),
            ((1, 0), (2, -2)), ((2, 0), (0, -1)), ((2, 0), (1, -2)), ((3, 0), (1, -1))
        },
        (-2, -1): {
            ((0, 1), (-1, -1)), ((-1, 1), (0, -1)), ((-2, 1), (-1, -1)), ((-1, 0), (1, -1)), ((-1, 0), (0, -2)),
            ((-1, 0), (-2, -2)), ((-2, 0), (0, -1)), ((-2, 0), (-1, -2)), ((-3, 0), (-1, -1))
        },
        (-1, -2): {
            ((1, 0), (-1, -1)), ((1, -1), (-1, 0)), ((1, -2), (-1, -1)), ((0, -1), (-1, 1)), ((0, -1), (-2, 0)),
            ((0, -1), (-2, -2)), ((0, -2), (-1, 0)), ((0, -2), (-2, -1)), ((0, -3), (-1, -1))
        },
        (1, -2): {
            ((-1, 0), (1, -1)), ((-1, -1), (1, 0)), ((-1, -2), (1, -1)), ((0, -1), (1, 1)), ((0, -1), (2, 0)),
            ((0, -1), (2, -2)), ((0, -2), (1, 0)), ((0, -2), (2, -1)), ((0, -3), (1, -1))
        }
    }

    @classmethod
    def knights_distance_pegs(cls, peg: position) -> set[position]:
        r, c = peg
        return {(r + a, c + b) for a, b in cls._KNIGHTS_DISTANCES}

    @classmethod
    def have_knights_distance(cls, peg1: position, peg2: position) -> bool:
        r1, c1 = peg1
        r2, c2 = peg2
        return (r2 - r1, c2 - c1) in cls._KNIGHTS_DISTANCES

    @classmethod
    def crossing_links(cls, peg1: position, peg2: position) -> set[frozenset[position]]:
        """
        gets the two end pegs of a link and returns a list of 2 element sets that are the endpoints of all possibly
        crossing links. The size of the board or other rules for the pegs are not taken into account.
        """
        (x1, y1) = peg1
        (x2, y2) = peg2
        relative_position = (x2 - x1, y2 - y1)
        relative_crosses = cls._CROSSING_LINKS.get(relative_position, None)
        if relative_crosses is None:
            raise ValueError(f"The pegs {peg1} and {peg2} cannot have a link!")
        return {frozenset(((c1 + x1, r1 + y1), (c2 + x1, r2 + y1))) for ((c1, r1), (c2, r2)) in relative_crosses}
