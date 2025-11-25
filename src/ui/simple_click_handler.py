"""
simple_click_handler which saves the clicked grid position
into the state.
Function is used for setting pegs by the human player.
"""



class simple_click_handler:
    def __init__(self, event, grid, state):
        self._event = event
        self._grid = grid
        self._state = state
        self._cpos = None
        self._handle()
    
    def _handle(self):
        pos = (self._event.xdata, self._event.ydata)
        self._cpos = self._grid.find_min(pos)
        if self._state["current_pos"] != None:
            self._state[self._state["current_player"]]["pegs"].remove(self._state["current_pos"])
        self._state["current_pos"] = self._cpos
        self._state[self._state["current_player"]]["pegs"].append(self._state["current_pos"])
