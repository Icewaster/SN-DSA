import random
import heapq
from collections import deque


class Board:

    def __init__(self, width, height):
        self.width = width
        self.height = height

    def is_within_bounds(self, pos):
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height

    def find_adj_mat(self):
        n = self.width * self.height
        adj = [[0] * n for _ in range(n)]
        for r in range(self.height):
            for c in range(self.width):
                u = r * self.width + c
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.height and 0 <= nc < self.width:
                        v = nr * self.width + nc
                        adj[u][v] = 1
                        adj[v][u] = 1

        return adj


class Food:

    def __init__(self, board):
        self.board = board
        self.position = (0, 0)

    def respawn(self, snake_body): 
        cells = [(x, y) for x in range(self.board.width) for y in range(self.board.height)]
        available_cells = []

        for cell in cells:
            if cell not in snake_body:
                available_cells.append(cell)

        if len(available_cells) == 0:
            self.position = None # flag for win condition
            return

        self.position = random.choice(available_cells)


class Snake:

    def __init__(self, board):
        self.board = board
        self.body = [(board.width // 2, board.height // 2)]
        self.direction = "east"
        self.len = len(self.body)

    def move(self, grow = False):

        head_x, head_y = self.body[0]

        if self.direction == "east":
            new_head = (head_x + 1, head_y)
        elif self.direction == "west":
            new_head = (head_x - 1, head_y)
        elif self.direction == "north":
            new_head = (head_x, head_y - 1)
        elif self.direction == "south":
            new_head = (head_x, head_y + 1)

        self.body.insert(0, new_head)

        if not grow:
            self.body.pop()

    def self_collision(self):
        return self.body[0] in self.body[1:]


class HamiltonianCycle:

    def __init__(self, board):
        self.board = board
        self.adjMat = board.find_adj_mat()

    def cal_ham_cycle(self, adjMat, path, turn, n):
        if turn == n:
            last_id = self._position_to_id(path[turn - 1])
            first_id = self._position_to_id(path[0])
            return adjMat[last_id][first_id] == 1

        for coord in range(1, n):
            candidate_pos = self._id_to_position(coord)
            if self._is_safe(path, candidate_pos, adjMat, turn):
                path[turn] = candidate_pos
                if self.cal_ham_cycle(adjMat, path, turn + 1, n):
                    return True
                path[turn] = -1

        return False

    def hamiltonian(self):
        n = len(self.adjMat)
        path = [-1] * n

        path[0] = (0, 0)

        if not self.cal_ham_cycle(self.adjMat, path, 1, n):
            return [-1]

        return path

    """
    Find the vertex id of a coordinate on the grid

    Inputs:
        pos: a tuple of integers (x, y)
    Returns:
        An integer representing the vertex id
    """
    def _position_to_id(self, pos):
        x, y = pos
        return y * self.board.width + x

    def _id_to_position(self, node_id):
        return (node_id % self.board.width, node_id // self.board.width)

    def _is_safe(self, path, position, adjMat, turn):
        if adjMat[self._position_to_id(path[turn - 1])][self._position_to_id(position)] == 0:
            return False
        return position not in path[:turn]


class AStar:

    def __init__(self, board):
        self.board = board

    @staticmethod
    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def find_path(self, start, goal, snake_body):
        if start == goal:
            return [start]
        if not self.board.is_within_bounds(start) or not self.board.is_within_bounds(goal):
            return []

        open_heap = [] # [(f_score, tentative_g, neighbor)] candidate grid cells waiting to be explored
        heapq.heappush(open_heap, (self.heuristic(start, goal), 0, start))
        came_from = {}
        g_score = {}
        g_score[start] = 0
        closed = set() # grid cells we have completed looking at

        blocked_cells = set(snake_body)
        tail = snake_body[-1] if snake_body else None

        while open_heap:
            _, cur_g, cur = heapq.heappop(open_heap)
            if cur in closed:
                continue
            if cur == goal:
                return self._reconstruct_path(came_from, cur)

            closed.add(cur) # this is possible because we have a monotonic heuristic on a uniform grid
            for neighbor in (
                (cur[0] + 1, cur[1]),
                (cur[0] - 1, cur[1]),
                (cur[0], cur[1] + 1),
                (cur[0], cur[1] - 1),
            ):
                if not self.board.is_within_bounds(neighbor) or neighbor in closed:
                    continue
                tent_g = cur_g + 1
                if neighbor == goal:
                    blocked = blocked_cells
                else:
                    blocked = blocked_cells - ({tail} if tail is not None else set())
                if neighbor in blocked:
                    continue
                if tent_g < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = cur
                    g_score[neighbor] = tent_g
                    f_score = tent_g + self.heuristic(neighbor, goal)
                    heapq.heappush(open_heap, (f_score, tent_g, neighbor))

        return []


    @staticmethod
    def _reconstruct_path(came_from, cur):
        res = [cur]
        while cur in came_from:
            cur = came_from[cur]
            res.append(cur)
        res.reverse()

        return res


class CycleSafety:

    def __init__(self, board, ham_cycle, astar, buffer = 2, ham_switch = 0.7):
        self.board = board
        self.ham_cycle = ham_cycle
        self.n = len(ham_cycle)
        self.cycle_idx = {cell: idx for idx, cell in enumerate(ham_cycle)}
        self.buffer = buffer
        self.ham_switch = ham_switch
        self.astar = astar

    def cycle_dist(self, a_idx, b_idx):
        return (b_idx - a_idx) % self.n

    def simulate_body(self, candidate, food_pos, snake_body):
        ate_food = candidate == food_pos
        if ate_food:
            return [candidate] + list(snake_body)
        return [candidate] + list(snake_body[:-1])

    def can_reach_tail(self, start, goal_tail, body_without_tail, astar):
        return start == goal_tail or len(astar.find_path(start, goal_tail, body_without_tail)) > 0

    def is_safe_move(self, candidate, food_pos, snake_body):
        if not snake_body or self.n == 0:
            return False
        if candidate not in self.cycle_idx:
            return False
        if len(snake_body) >= self.n * self.ham_switch:
            return False
        
        sim_body = self.simulate_body(candidate, food_pos, snake_body)
        sim_tail = sim_body[-1]
        if sim_tail not in self.cycle_idx:
            return False

        if self.cycle_dist(self.cycle_idx[candidate], self.cycle_idx[sim_tail]) < len(sim_body) + self.buffer:
            return False

        return self.can_reach_tail(candidate, sim_tail, sim_body[:-1], self.astar)
        



class GameModel:

    def __init__(self, width, height):
        self.board = Board(width, height)
        self.cycle_generator = HamiltonianCycle(self.board)
        self.hamiltonian_cycle = self.cycle_generator.hamiltonian()
        self.cycle_index = {
            pos: idx for idx, pos in enumerate(self.hamiltonian_cycle)
        }

        self.snake = Snake(self.board)
        self.food = Food(self.board)
        self.food.respawn(self.snake.body)

        self.score = 0
        self.game_over = False
        self.won = False

    def next_ham_step(self, cur_pos):
        if not self.hamiltonian_cycle or cur_pos not in self.cycle_index:
            raise ValueError(
                f"Position {cur_pos} is not in a valid Hamiltonian cycle."
            )
        return self.hamiltonian_cycle[(self.cycle_index[cur_pos] + 1) % len(self.hamiltonian_cycle)]

    @staticmethod
    def get_direction(cur_pos, next_pos):
        if cur_pos[0] < next_pos[0]:
            return "east"
        elif cur_pos[0] > next_pos[0]:
            return "west"
        elif cur_pos[1] < next_pos[1]:
            return "south"
        else:
            return "north"

    def step(self, next_pos = None):
        if self.game_over or self.won:
            return
        head = self.snake.body[0]
        if next_pos is None:
            next_pos = self.next_ham_step(head)

        self.snake.direction = self.get_direction(head, next_pos)
        will_eat = next_pos == self.food.position and self.food.position is not None

        self.snake.move(will_eat)
        new_head = self.snake.body[0]

        if not self.board.is_within_bounds(new_head) or self.snake.self_collision():
            self.game_over = True
            return

        if will_eat:
            self.score += 1
            self.food.respawn(self.snake.body)
            if self.food.position is None:
                self.won = True