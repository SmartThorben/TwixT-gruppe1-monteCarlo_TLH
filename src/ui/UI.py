from matplotlib import pyplot as plt
from . import grid
from . import simple_click_handler
from . import link_click_handler
from . import remove_link_click_handler
from src.board.model_board import ModelBoard
from matplotlib.collections import LineCollection
import matplotlib
matplotlib.use('TkAgg')

class UI:
    def __init__(self, play):
        self._play = play
        #default values
        self._height = 10
        self._width = 10
        self._created = False
        self._state = {"current_player": 1, "phase": 1, "ax": None, "current_link" : None, "current_pos" : None}
        self._link_click_handler = link_click_handler.link_click_handler()
        self.create()


    """
    Creates the plot, drawing grid and borders.
    """
    def create(self):
        if self._created:
            self._created = False
            plt.close()
        plt.rcParams['keymap.save'] = ()
        self._state = {"current_player": 1, "phase": 1, "ax": None, "current_link": None, "current_pos": None}
        self._fig = plt.figure(figsize=(self._width, self._height))
        self._ax = self._fig.add_subplot()
        self._state["ax"] = self._ax
        self._grid = grid(self._fig, self._ax, self._play._board.size-1)
        self._fig.canvas.mpl_connect('close_event', self._on_close)
        self._fig.canvas.mpl_connect('pick_event', self._next_phase)
        self._fig.canvas.mpl_connect("button_press_event", self._on_click)
        self._next_phase_button  = self._ax.text(0.8, -0.1, f'Next phase: {self._state["phase"]}',
                     transform=self._ax.transAxes, # Coordinates relative to the axes
                     fontsize=14,
                     picker=True,
                     bbox=dict(boxstyle="round,pad=0.5", alpha=0.5, picker=True))
        self._info_box = self._ax.text(0, -0.1, "Please remove a link by pressing it or skip to next phase.", transform=self._ax.transAxes, fontsize=10)
        self._init_state()
        plt.show(block=False)
        self._created = True

    """
    Reinits the UI State, clear or initializing list 
    holding current player pegsGraph and linksGraph information for plotting
    """
    def _init_state(self):
        colors = ["orange","red", "black"]
        self._state["prompt"] = False
        (self._state["tempSelection"],) = self._ax.plot([], [], "s", color=colors[0], markersize=10)
        for player in range(1,3):
            if player not in self._state.keys():
                self._state[player] = {}
            if "pegs" not in self._state[player].keys():
                self._state[player]["pegs"] = []
            if "pegsGraph" not in self._state[player].keys():
                (self._state[player]["pegsGraph"],) = self._ax.plot([], [], "s", color=colors[player])
            if "links" not in self._state[player].keys():
                self._state[player]["links"] = []
            if "linksGraph" not in self._state[player].keys():
                self._state[player]["linksGraph"] = self._state["ax"].add_collection(LineCollection([], colors=colors[player], linewidths=1))

    """
    OnClick event function, calling the right click handlers based on the current phase.
    """
    def _on_click(self, event):
        if self._created and self._state["prompt"]:
            if event.ydata != None and event.xdata != None and not self._grid.find_min((event.xdata, event.ydata)) == None:
                if self._state["phase"]  == 1:
                   remove_link_click_handler.remove_link_click_handler(self._state).handle(self._grid, self._state, event)
                   self._info_box.set_text("")
                if self._state["phase"]  == 2:
                    simple_click_handler.simple_click_handler(event, self._grid, self._state)
                    self._info_box.set_text("")
                if self._state["phase"]  == 3:
                    self._link_click_handler.handle(event, self._state, self._state["current_player"], self._grid)
                    self._info_box.set_text("")
                self._redraw()

    """
    OnClose event function, closes current plot and sets created to False.
    """
    def _on_close(self, event):
        plt.close()
        self._created = False

    """
    Updates the UI state based from a ModelBoard and redraws the graphs.
    """
    def update(self, board : ModelBoard):
        self.update_view(board)

    def update_view(self, board : ModelBoard):
        plt.pause(0.0016)
        if self._created:
            for player in range(1,3):
                self._state[player]["pegs"] = []
                self._state[player]["links"] = []
            for x in range(0, board.size):
                for y in range(0, board.size):
                    if(board.pegs[x][y] != None and True == board.pegs[x][y]):
                        self._state[1]["pegs"].append((x,y))
                    if (board.pegs[x][y] != None and False == board.pegs[x][y]):
                        self._state[2]["pegs"].append((x, y))
            for link in board.links:
                    p = 2
                    if link[4]:
                        p = 1
                    self._state[p]["links"].append([(link[0],link[1]),(link[2],link[3])])
            self._redraw()


    """
    Called if a user interaction is required/awaited.
    This function will block until a human player performs a complete move (reaching phase 4).
    """
    def prompt_human_move(self):
        self._state["prompt"] = True
        while self._state["phase"] < 4 and self._created:
            self._next_phase_button.set_text(f'Next phase: {self._state["phase"]}')
            self._next_phase_button.figure.canvas.draw()
            plt.waitforbuttonpress()
            match self._state["phase"]:
                case 1:
                    if(self._state["current_link"] != None and self._play.save_remove_link(self._state["current_link"])):
                        self._state[self._state["current_player"]]["links"].remove(self._state["current_link"])
                        self._state["current_link"] = None
                        self._redraw()
                    elif self._state["current_link"] != None:
                        self._info_box.set_text("Link could not be removed!")
                case 3:
                    if (self._state["current_link"] != None):
                        if self._play.save_add_link(self._state["current_link"]):
                            self._state[self._state["current_player"]]["links"].append(self._state["current_link"])
                            self._state["current_link"] = None
                            self._redraw()
                        else:
                            self._info_box.set_text("Invalid link!")
                case 4:
                    print("End of round.")
        self._state["prompt"] = False

    """
    Increases the phase counter by one if a the next phase button was pressed.
    For phase 2 it checks the return value of human_input_controller and prevents the behaviour if not set.
    """
    def _next_phase(self, event):
        if not self._state["prompt"]:
            return
        match self._state["phase"]:
            case 3:
                self._info_box.set_text("Please remove a link by pressing it or skip to next phase.")
            case 1:
                self._info_box.set_text("Please place your peg onto the board.")
            case 2:
                self._info_box.set_text("Please add a link by pressing two different pegs or skip to next phase.")

        if self._state["phase"] < 4:
            if self._state["phase"] == 2:
                if(self._state["current_pos"] == None):
                    self._info_box.set_text("Peg must be placed!")
                    return
                if (self._state["current_pos"] != None and not self._play.save_set_peg(self._state["current_pos"])):
                    self._info_box.set_text("Peg can not be saved at that position, choose another position!")
                    return

            self._state["phase"] = self._state["phase"] + 1
        if self._state["phase"] >= 4:
            self._play.move_done()
            #if not (self._play.move_done()):
                #self._info_box.set_text("Invalid move!")
        self._state["current_link"] = None
        self._state["current_pos"] = None
        self._state["tempSelection"].set_data([], [])
        self._state["tempSelection"].figure.canvas.draw()


    """
    Redraw pegs and links on the board.
    """
    def _redraw(self):
        for player in range(1, 3):
            self._state[player]["pegsGraph"].set_data([x for (x, y) in self._state[player]["pegs"]],
                                                      [y for (x, y) in self._state[player]["pegs"]])
            self._state[player]["pegsGraph"].figure.canvas.draw()
            self._state[player]["linksGraph"].set_segments(self._state[player]["links"])
            self._state[player]["linksGraph"].figure.canvas.draw()

    """
    Resets current_link, current_pos, phase and switches the player.
    """
    def next_player(self):
        self._state["current_link"] = None
        self._state["current_pos"] = None
        self._state["current_player"] = 1 if self._state["current_player"] == 2 else 2
        self._state["phase"] = 1

    def nextPlayer(self):
        self.next_player()

    """
    Changes the info text.
    """
    def game_over(self, text):
        self._info_box.set_text(text)
        plt.waitforbuttonpress(5)
