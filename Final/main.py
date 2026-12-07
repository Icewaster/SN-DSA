from controller import GameController

WIDTH = 15
HEIGHT = 16
CELL_SIZE = 30

def main():
    if WIDTH < 4 or HEIGHT < 4:
        print("Width and height both must be at least 4.")
        return 0
    if WIDTH % 2 == 1 and HEIGHT % 2 == 1:
        print("Width and height cannot both be odd.")
        return 0
    controller = GameController(WIDTH, HEIGHT, CELL_SIZE)
    controller.run()


if __name__ == "__main__":
    main()