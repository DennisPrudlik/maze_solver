from maze import Maze, Window


def main():
    win = Window(800, 600)
    maze = Maze(10, 10, 20, 30, 25, 28, win)
    maze.solve()
    win.wait_for_close()


if __name__ == "__main__":
    main()
