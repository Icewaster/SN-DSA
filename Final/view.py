import pygame


class GameView:

    def __init__(self, model, cell_size):
        self.model = model
        self.cell_size = cell_size

        self.window_width = self.model.board.width * self.cell_size
        self.window_height = self.model.board.height * self.cell_size

        pygame.init()
        self.screen = pygame.display.set_mode(
            (self.window_width, self.window_height)
        )
        pygame.display.set_caption("Snake")

    def draw_grid(self):
        grid_color = (60, 60, 60)

        for x in range(0, self.window_width, self.cell_size):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, self.window_height))

        for y in range(0, self.window_height, self.cell_size):
            pygame.draw.line(self.screen, grid_color, (0, y), (self.window_width, y))

    def render(self):
        self.screen.fill((15, 15, 15))
        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        pygame.display.flip()

    def draw_food(self):
        if self.model.food.position is None:
            return
        fx, fy = self.model.food.position
        rect = pygame.Rect(
            fx * self.cell_size + 4,
            fy * self.cell_size + 4,
            self.cell_size - 8,
            self.cell_size - 8,
        )
        pygame.draw.rect(self.screen, (220, 60, 60), rect)

    def draw_snake(self):
        for idx, (sx, sy) in enumerate(self.model.snake.body):
            color = (80, 220, 120) if idx == 0 else (40, 160, 85)
            rect = pygame.Rect(
                sx * self.cell_size + 2,
                sy * self.cell_size + 2,
                self.cell_size - 4,
                self.cell_size - 4,
            )
            pygame.draw.rect(self.screen, color, rect)