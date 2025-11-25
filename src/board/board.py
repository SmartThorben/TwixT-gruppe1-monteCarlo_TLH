class Board:
    """
    Entity: Brett
    Zentrales Spielfeld des TwixT-Spiels.
    Verwaltet Spielsteine, Verbindungen und Spiellogik.
    Wird von ModelBoard und TestBoard verwendet oder erweitert.
    """

    def __init__(self, size: int = 24):
        self.size = size
        self.pegs = [[None for _ in range(size)] for _ in range(size)]  # None = leer, True = rot, False = schwarz
        self.links = []  # (x1, y1, x2, y2, color)

        self.forbidden = {(0, 0), (0, size - 1), (size - 1, 0), (size - 1, size - 1)}
        self.red_targets = {(x, y) for x in range(size) for y in [0, size - 1]}
        self.black_targets = {(x, y) for x in [0, size - 1] for y in range(size)}


    def in_bounds(self, col: int, row: int) -> bool:
        return 0 <= col < self.size and 0 <= row < self.size


    # --------------------------------------------------------
    # 1. SPIELSTEINE
    # --------------------------------------------------------

    def set_peg(self, row: int, col: int, color: bool) -> bool:
        if not self.in_bounds(row, col):
            return False
        if (row, col) in self.forbidden:
            return False
        if self.pegs[row][col] is not None:
            return False
        if color and (row, col) in self.black_targets:
            return False
        if not color and (row, col) in self.red_targets:
            return False
        self.pegs[row][col] = color
        return True

    def remove_peg(self, row: int, col: int) -> bool:
        if self.in_bounds(row, col) and self.pegs[row][col] is not None:
            self.pegs[row][col] = None
            return True
        return False

    # --------------------------------------------------------
    # 2. VERBINDUNGEN
    # --------------------------------------------------------

    def add_link(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        if not self.allow_connection(x1, y1, x2, y2, color):
            return False
        link = (x1, y1, x2, y2, color)
        reverse = (x2, y2, x1, y1, color)
        if link not in self.links and reverse not in self.links:
            self.links.append(link)
            return True
        return False

    def remove_link(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        link = (x1, y1, x2, y2, color)
        reverse = (x2, y2, x1, y1, color)
        if link in self.links:
            self.links.remove(link)
            return True
        elif reverse in self.links:
            self.links.remove(reverse)
            return True
        return False

    def allow_connection(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        if not self.in_bounds(x1, y1) or not self.in_bounds(x2, y2):
            return False
        if (x1, y1) in self.forbidden or (x2, y2) in self.forbidden:
            return False
        if self.pegs[x1][y1] != color or self.pegs[x2][y2] != color:
            return False
        if not self.is_knight_move(x1, y1, x2, y2):
            return False
        if (x1, y1, x2, y2, color) in self.links or (x2, y2, x1, y1, color) in self.links:
            return False
        for c in self.links:
            if self.line_cross(x1, y1, x2, y2, c[0], c[1], c[2], c[3]): #unabhängig von der Farbe
                return False
        return True

    def is_knight_move(self, x1: int, y1: int, x2: int, y2: int) -> bool:
        dx = abs(x1 - x2)
        dy = abs(y1 - y2)
        return (dx, dy) in [(1, 2), (2, 1)]
    
    def line_cross(self, x1, y1, x2, y2, x3, y3, x4, y4):
        """
        Robuste Segment-Schnittprüfung.
        Endpunktberührungen gelten NICHT als Schnitt.
        """

        # 1. Endpunktberührung NICHT als Kreuzung werten
        if (x1, y1) in [(x3, y3), (x4, y4)] or (x2, y2) in [(x3, y3), (x4, y4)]:
            return False

        def orient(a, b, c):
            return (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])

        A = (x1, y1)
        B = (x2, y2)
        C = (x3, y3)
        D = (x4, y4)

        o1 = orient(A, B, C)
        o2 = orient(A, B, D)
        o3 = orient(C, D, A)
        o4 = orient(C, D, B)

        # General Case
        if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and \
            ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)):
            return True

        # Collinear overlapping check
        if o1 == 0 and self._on_segment(A, B, C): return True
        if o2 == 0 and self._on_segment(A, B, D): return True
        if o3 == 0 and self._on_segment(C, D, A): return True
        if o4 == 0 and self._on_segment(C, D, B): return True

        return False


    def _on_segment(self, A, B, C):
        return min(A[0], B[0]) <= C[0] <= max(A[0], B[0]) and \
                min(A[1], B[1]) <= C[1] <= max(A[1], B[1])


    # --------------------------------------------------------
    # 3. SPIELENDE
    # --------------------------------------------------------

    def check_win(self, color: bool) -> bool:
        visited = set()
        stack = []

        targets = self.red_targets if color else self.black_targets
        start_edges = [
            (x, y) for x in range(self.size) for y in range(self.size)
            if self.pegs[x][y] == color and (x, y) in targets
        ]

        for pos in start_edges:
            if self.is_start(pos, color):
                stack.append(pos)

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            if self.is_goal(current, color):
                return True
            for neighbor in self.get_connected(current, color):
                if neighbor not in visited:
                    stack.append(neighbor)

        return False

    def is_start(self, pos: tuple[int, int], color: bool) -> bool:
        x, y = pos
        return y == 0 if color else x == 0

    def is_goal(self, pos: tuple[int, int], color: bool) -> bool:
        x, y = pos
        return y == self.size - 1 if color else x == self.size - 1

    def get_connected(self, pos: tuple[int, int], color: bool) -> list[tuple[int, int]]:
        x, y = pos
        connected = []
        for x1, y1, x2, y2, c in self.links:
            if c != color:
                continue
            if (x1, y1) == (x, y):
                connected.append((x2, y2))
            elif (x2, y2) == (x, y):
                connected.append((x1, y1))
        return connected

    # --------------------------------------------------------
    # 4. RESET UND KOPIE
    # --------------------------------------------------------

    def reset(self):
        self.__init__(self.size)


    def move_possible(self, is_red: bool) -> bool:
        """ checks whether setting a peg, and hence a move is possible for the given color (is_red) """
        if is_red:
            for position in self.red_targets:
                if position in self.forbidden:
                    continue
                (row, col) = position
                if self.pegs[row][col] is None:
                    return True
        else:
            for position in self.black_targets:
                if position in self.forbidden:
                    continue
                (row, col) = position
                if self.pegs[row][col] is None:
                    return True
        for row in range(1, self.size - 1):
            for col in range(1, self.size - 1):
                if self.pegs[row][col] is None:
                    return True
        return False