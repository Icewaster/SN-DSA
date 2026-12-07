import random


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
        


class GameModel:

    def __init__(self, width, height):
        self.board = Board(width, height)