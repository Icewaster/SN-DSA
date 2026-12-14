from controller import GameController

WIDTH = 6
HEIGHT = 7
CELL_SIZE = 30
STEP_DELAY = 80 # in ms

def main():
    if WIDTH < 4 or HEIGHT < 4:
        raise ValueError("Width and height both must be at least 4.")
    if WIDTH % 2 == 1 and HEIGHT % 2 == 1:
        raise ValueError("Width and height cannot both be odd.")
    game = GameController(WIDTH, HEIGHT, CELL_SIZE, STEP_DELAY)
    game.run()


if __name__ == "__main__":
    main()