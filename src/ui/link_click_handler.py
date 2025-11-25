"""
link_click_handler which saves the link
into the state, by picking two different points (start, end) on the board.
Function is used for adding links by the human player.
"""
class link_click_handler:
    def __init__(self):
        self._state = None
        self._start_point = None
        self._end_point = None
        self._state = None
        self._event = None

    def handle(self, event, state, player, grid):
        self._event = event
        self._state = state
        pos = (self._event.xdata, self._event.ydata)
        cpos = grid.find_min(pos)
        if cpos in self._state[player]["pegs"] and self._start_point is None:
            self._start_point = cpos
            self._state["tempSelection"].set_data([cpos[0]],[cpos[1]])
            self._state["tempSelection"].figure.canvas.draw()
        elif cpos in self._state[player]["pegs"] and self._start_point == cpos:
            self._start_point = None
            self._state["tempSelection"].set_data([], [])
            self._state["tempSelection"].figure.canvas.draw()
        elif self._start_point is not None and cpos != self._start_point and self._end_point is None and cpos in self._state[player]["pegs"]:
            self._end_point = cpos
        if  self._start_point != None and self._end_point != None:
            self._state["current_link"] = [self._start_point, self._end_point]
            self.reset()

    def reset(self):
        self._state["tempSelection"].set_data([], [])
        self._state["tempSelection"].figure.canvas.draw()
        self._start_point = None
        self._end_point = None
        self._event = None

