import random
import time
from tkinter import Tk, BOTH, Canvas


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class Line:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2

    def draw(self, canvas, fill_color):
        canvas.create_line(
            self.p1.x, self.p1.y,
            self.p2.x, self.p2.y,
            fill=fill_color, width=2,
        )


class Window:
    def __init__(self, width, height):
        self.__root = Tk()
        self.__root.title("Maze Solver")
        self.__canvas = Canvas(self.__root, width=width, height=height)
        self.__canvas.pack(fill=BOTH, expand=1)
        self.__running = False
        self.__root.protocol("WM_DELETE_WINDOW", self.close)

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def wait_for_close(self):
        self.__running = True
        while self.__running:
            self.redraw()

    def close(self):
        self.__running = False

    def draw_line(self, line, fill_color):
        line.draw(self.__canvas, fill_color)


class Cell:
    def __init__(self, win=None):
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.visited = False
        self.__x1 = -1
        self.__x2 = -1
        self.__y1 = -1
        self.__y2 = -1
        self.__win = win

    def _center(self):
        return Point(
            (self.__x1 + self.__x2) // 2,
            (self.__y1 + self.__y2) // 2,
        )

    def draw(self, x1, y1, x2, y2):
        self.__x1 = x1
        self.__y1 = y1
        self.__x2 = x2
        self.__y2 = y2
        if self.__win is None:
            return
        self.__win.draw_line(
            Line(Point(x1, y1), Point(x1, y2)),
            "black" if self.has_left_wall else "#d9d9d9",
        )
        self.__win.draw_line(
            Line(Point(x2, y1), Point(x2, y2)),
            "black" if self.has_right_wall else "#d9d9d9",
        )
        self.__win.draw_line(
            Line(Point(x1, y1), Point(x2, y1)),
            "black" if self.has_top_wall else "#d9d9d9",
        )
        self.__win.draw_line(
            Line(Point(x1, y2), Point(x2, y2)),
            "black" if self.has_bottom_wall else "#d9d9d9",
        )

    def draw_move(self, to_cell, undo=False):
        if self.__win is None:
            return
        color = "gray" if undo else "red"
        self.__win.draw_line(Line(self._center(), to_cell._center()), color)


class Maze:
    def __init__(
        self,
        x1,
        y1,
        num_rows,
        num_cols,
        cell_size_x,
        cell_size_y,
        win=None,
        seed=None,
    ):
        self.__x1 = x1
        self.__y1 = y1
        self.__num_rows = num_rows
        self.__num_cols = num_cols
        self.__cell_size_x = cell_size_x
        self.__cell_size_y = cell_size_y
        self.__win = win
        if seed is not None:
            random.seed(seed)
        self.__cells = []
        self.__create_cells()
        self.__break_entrance_and_exit()
        self.__break_walls_r(0, 0)
        self.__reset_cells_visited()

    def __create_cells(self):
        for i in range(self.__num_cols):
            col = []
            for j in range(self.__num_rows):
                col.append(Cell(self.__win))
            self.__cells.append(col)
        for i in range(self.__num_cols):
            for j in range(self.__num_rows):
                self.__draw_cell(i, j)

    def __draw_cell(self, i, j):
        x1 = self.__x1 + i * self.__cell_size_x
        y1 = self.__y1 + j * self.__cell_size_y
        x2 = x1 + self.__cell_size_x
        y2 = y1 + self.__cell_size_y
        self.__cells[i][j].draw(x1, y1, x2, y2)
        self.__animate()

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        self.__cells[-1][-1].has_bottom_wall = False
        self.__draw_cell(self.__num_cols - 1, self.__num_rows - 1)

    def __reset_cells_visited(self):
        for col in self.__cells:
            for cell in col:
                cell.visited = False

    def __break_walls_r(self, i, j):
        self.__cells[i][j].visited = True
        while True:
            neighbors = []
            if i > 0 and not self.__cells[i - 1][j].visited:
                neighbors.append((i - 1, j))
            if i < self.__num_cols - 1 and not self.__cells[i + 1][j].visited:
                neighbors.append((i + 1, j))
            if j > 0 and not self.__cells[i][j - 1].visited:
                neighbors.append((i, j - 1))
            if j < self.__num_rows - 1 and not self.__cells[i][j + 1].visited:
                neighbors.append((i, j + 1))
            if not neighbors:
                self.__draw_cell(i, j)
                return
            ni, nj = random.choice(neighbors)
            if ni < i:
                self.__cells[i][j].has_left_wall = False
                self.__cells[ni][nj].has_right_wall = False
            elif ni > i:
                self.__cells[i][j].has_right_wall = False
                self.__cells[ni][nj].has_left_wall = False
            elif nj < j:
                self.__cells[i][j].has_top_wall = False
                self.__cells[ni][nj].has_bottom_wall = False
            else:
                self.__cells[i][j].has_bottom_wall = False
                self.__cells[ni][nj].has_top_wall = False
            self.__draw_cell(i, j)
            self.__break_walls_r(ni, nj)

    def solve(self):
        return self._solve_r(0, 0)

    def _solve_r(self, i, j):
        self.__animate()
        self.__cells[i][j].visited = True
        if i == self.__num_cols - 1 and j == self.__num_rows - 1:
            return True
        directions = [
            (i - 1, j, "left"),
            (i + 1, j, "right"),
            (i, j - 1, "top"),
            (i, j + 1, "bottom"),
        ]
        for ni, nj, direction in directions:
            if ni < 0 or ni >= self.__num_cols:
                continue
            if nj < 0 or nj >= self.__num_rows:
                continue
            if self.__cells[ni][nj].visited:
                continue
            if direction == "left" and self.__cells[i][j].has_left_wall:
                continue
            if direction == "right" and self.__cells[i][j].has_right_wall:
                continue
            if direction == "top" and self.__cells[i][j].has_top_wall:
                continue
            if direction == "bottom" and self.__cells[i][j].has_bottom_wall:
                continue
            self.__cells[i][j].draw_move(self.__cells[ni][nj])
            if self._solve_r(ni, nj):
                return True
            self.__cells[i][j].draw_move(self.__cells[ni][nj], undo=True)
        return False

    def __animate(self):
        if self.__win is None:
            return
        self.__win.redraw()
        time.sleep(0.05)
