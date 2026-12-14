import pygame
from model import GameModel, AStar, CycleSafety
from view import GameView


class GameController:

    def __init__(self, width, height, cell_size, step_delay):
        self.model = GameModel(width, height)
        self.view = GameView(self.model, cell_size)
        self.pathfinder = AStar(self.model.board)
        self.safety = CycleSafety(
            self.model.board,
            self.model.hamiltonian_cycle,
            self.pathfinder,
        )
        self.clock = pygame.time.Clock()
        self.running = True
        self.step_delay = step_delay
        self.time_since_step = 0

    def choose_next_move(self, head, food_pos, snake_body, astar, safety, next_ham_step):
        """
        Selects the next cell for the snake.
        """
        path = astar.find_path(head, food_pos, snake_body)
        if len(path) >= 2 and self._is_safe_path(path, food_pos, snake_body, safety):
            return path[1]

        blocked = set(snake_body[:-1]) if snake_body else set()
        try:
            ham_step = next_ham_step(head)
        except ValueError:
            ham_step = None
        if (
            ham_step is not None
            and safety.board.is_within_bounds(ham_step)
            and ham_step not in blocked
        ):
            return ham_step

        for nxt in (
            (head[0] + 1, head[1]),
            (head[0] - 1, head[1]),
            (head[0], head[1] + 1),
            (head[0], head[1] - 1),
        ):
            if safety.board.is_within_bounds(nxt) and nxt not in blocked:
                return nxt

        return head

    @staticmethod
    def _is_safe_path(path, food_pos, snake_body, safety):
        cycle_idx = safety.cycle_idx
        cycle_size = safety.n
        if not snake_body or cycle_size <= 1 or any(cell not in cycle_idx for cell in snake_body):
            return False

        previous_distance = 0
        head_idx = cycle_idx[snake_body[0]]
        for segment in snake_body[1:]:
            distance = (head_idx - cycle_idx[segment]) % cycle_size
            if distance <= previous_distance:
                return False
            previous_distance = distance

        simulated_body = list(snake_body)
        for candidate in path[1:]:
            current_head_idx = cycle_idx[simulated_body[0]]
            candidate_idx = cycle_idx.get(candidate)
            if candidate_idx is None:
                return False

            forward_distance = (candidate_idx - current_head_idx) % cycle_size
            tail_distance = (
                (cycle_idx[simulated_body[-1]] - current_head_idx) % cycle_size
                if len(simulated_body) > 1
                else cycle_size
            )
            if forward_distance == 0 or forward_distance >= tail_distance:
                return False

            will_eat = candidate == food_pos
            blocked = set(simulated_body if will_eat else simulated_body[:-1])
            if candidate in blocked or not safety.board.is_within_bounds(candidate):
                return False

            simulated_body = [candidate] + (
                simulated_body if will_eat else simulated_body[:-1]
            )

        return True

    def update(self, dt):
        if self.model.game_over or self.model.won:
            return

        self.time_since_step = self.time_since_step + dt
        if self.time_since_step >= self.step_delay:
            self.time_since_step = 0
            snake_body = self.model.snake.body
            if not snake_body:
                return
            head = snake_body[0]
            food_pos = self.model.food.position
            next_pos = self.choose_next_move(head, food_pos, snake_body, self.pathfinder, self.safety, self.model.next_ham_step)
            self.model.step(next_pos)

    def run(self):
        while self.running:
            dt = self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.update(dt)
            self.view.render()

        pygame.quit()