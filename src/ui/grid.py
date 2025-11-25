from matplotlib import pyplot as plt
import math
import numpy as np

class grid:
    def __init__(self,fig, ax, count=23):
        self.fig = fig
        self.ax = ax
        self.count = count
        self.x = np.arange(0.,self.count+1,1)
        self.y = np.arange(0.,self.count+1,1)
        self._set_ticks()
        self._draw_borders()
        self._draw_grid()

    """
    Changes labels for x-axes coord + 1 and for the y-axes it uses chars.
    """
    def _set_ticks(self):
        self.ax.tick_params(axis="both", which="both", length=0)
        self.ax.get_yaxis().set_ticks(range(0, self.count + 1), [i for i in range(1, self.count + 2)])
        self.ax.get_xaxis().set_ticks(range(0, self.count + 1), [chr(ord('@')+i) for i in range(1, self.count + 2)])

    """
    Draw borders for the players
    """
    def _draw_borders(self):
        plt.axhline(y=self.count - 0.5, color="r", linestyle="-")
        plt.axhline(y=0.5, color="r", linestyle="-")
        plt.axvline(x=self.count - 0.5, color="black", linestyle="-")
        plt.axvline(x=0.5, color="black", linestyle="-")
        # remove spines
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["bottom"].set_visible(False)
        self.ax.spines["left"].set_visible(False)

    """
    Draws the grid/dots, removing the corners
    """
    def _draw_grid(self):
        x, y = np.meshgrid(self.x, self.y)
        x[0][0] = None
        y[0][0] = None
        x[0][self.count]=None
        y[0][self.count]=None
        x[self.count][self.count] = None
        y[self.count][self.count] = None
        x[self.count][0] = None
        y[self.count][0] = None
        self._grid = plt.plot(x, y, marker='.', color="black", linestyle='none')
        self._x = x
        self._y = y

    """
    Get nearest point to a position by rounding
    """
    def find_min(self,pos):
        res_pos = (round(pos[0]), round(pos[1]))
        m = (self._x==res_pos[0]) & (self._y == res_pos[1])
        if(np.any(m)):
            return res_pos
        return None

    """
    Get distance between two points
    """
    def distance(self,point1, point2):
        return abs(math.sqrt(math.pow(point1[0] - point2[0], 2) + math.pow((point1[1] - point2[1]), 2)))