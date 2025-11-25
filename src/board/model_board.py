from .board import Board

class ModelBoard(Board):
    """
    Entity: Spiel
    Erweiterung des zentralen Bretts um Spielsteuerung.
    Verwaltet Spielzüge und benachrichtigt Observer.
    """

    def __init__(self, size: int = 24):
        super().__init__(size)
        self.observer = None

    # --------------------------------------------------------
    # 1. REGISTRIERUNG
    # --------------------------------------------------------

    def register_observer(self, observer) -> None:
        """Register PlayController as observer"""
        self.observer = observer

    # --------------------------------------------------------
    # 2. BEOBACHTER
    # --------------------------------------------------------

    def notify_observer(self) -> None:
        """Notify the observer (PlayController) of changes"""
        if self.observer:
            self.observer.update(self)

    # --------------------------------------------------------
    # 3. SPIELZUG
    # --------------------------------------------------------

    def do_move(
        self,
        x: int,
        y: int,
        color: bool,
        links_to_remove: list[tuple[int, int, int, int]] = None,
        links_to_add: list[tuple[int, int, int, int]] = None
    ) -> bool:
        """
        Führt einen vollständigen Spielzug aus:
        1. Verbindungen lösen
        2. Stein setzen
        3. Neue Verbindungen setzen
        4. Observer benachrichtigen
        """
        links_to_remove = links_to_remove or []
        links_to_add = links_to_add or []

        # 1. Verbindungen lösen
        for (x1, y1, x2, y2) in links_to_remove:
            self.remove_link(x1, y1, x2, y2, color)

        # 2. Stein setzen
        stone_success = self.set_peg(x, y, color)
        if not stone_success:
            return False

        # 3. Neue Verbindungen setzen
        link_success = True
        for (x1, y1, x2, y2) in links_to_add:
            link_success &= self.add_link(x1, y1, x2, y2, color)

        # 4. Observer benachrichtigen
        self.notify_observer()

        return link_success

    def check_won(self) -> dict[str, bool]:
        return {
            "red": self.check_win(True),
            "black": self.check_win(False)
        }

    # --------------------------------------------------------
    # 5. RESET
    # --------------------------------------------------------

    def reset(self) -> None:
        self.__init__(self.size)
        self.notify_observer()
