"""
remove_link_click_handler which saves the nearest clicked link
into the state.
Function is used for removing links by the human player.
"""
class remove_link_click_handler:
    def __init__(self, state):
        self._state = state

    def handle(self, grid, state, event):
        self._state = state
        self._grid = grid
        player = self._state["current_player"]
        if event.ydata != None and event.ydata > 0 and event.xdata != None and event.xdata > 0:
            if player in self._state.keys() and "links" in  self._state[player].keys() and "linksGraph" in  self._state[player].keys():
                if player in self._state.keys():
                    cpos = self._grid.find_min((event.xdata, event.ydata))
                    if self._state["phase"] == 1 and "links" in self._state[player].keys() and cpos is not None:
                        c_con = None
                        for link in self._state[player]["links"]:
                            if 0.5 > abs(self._grid.distance(link[0], cpos) + self._grid.distance(link[1],cpos) - self._grid.distance(link[0], link[1])):
                                c_con = link
                        if c_con != None:
                            self._state["current_link"] = c_con

