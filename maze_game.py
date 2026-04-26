import pygame
import random
import sys

# ==========================================================
# Building and Running Mazes
# Assignment implementation using northWall and eastWall arrays
# ==========================================================

ROWS = 12
COLS = 16
CELL_SIZE = 38
MARGIN = 30
TOP_BAR = 80

WIDTH = COLS * CELL_SIZE + MARGIN * 2
HEIGHT = ROWS * CELL_SIZE + MARGIN * 2 + TOP_BAR

# Colors
WHITE = (255, 255, 255)
BLACK = (25, 25, 25)
LIGHT_GRAY = (235, 235, 235)
DARK_GRAY = (70, 70, 70)
RED = (220, 50, 50)
BLUE = (60, 120, 220)
GREEN = (40, 170, 90)
PURPLE = (145, 90, 200)

# Wall arrays required by the assignment
northWall = []
eastWall = []

# Start and end rows are chosen randomly on the left and right edges
start_row = 0
end_row = ROWS - 1

# Generation state
generation_visited = set()
generation_stack = []
generation_current = None

# Solving state
solve_visited = set()
solve_stack = []
dead_ends = set()
solution_path = []

# Bonus feature counter: how many extra walls were removed to create cycles
extra_walls_removed = 0

mode = "ready"  # ready, generating, generated, solving, solved, no_solution


def reset_maze():
    """Create a new full grid with all walls intact."""
    global northWall, eastWall
    global start_row, end_row
    global generation_visited, generation_stack, generation_current
    global solve_visited, solve_stack, dead_ends, solution_path, mode
    global extra_walls_removed

    # northWall[r][c] represents the horizontal wall above cell (r, c).
    # The extra row at index ROWS represents the bottom boundary of the maze.
    northWall = [[1 for _ in range(COLS)] for _ in range(ROWS + 1)]

    # eastWall[r][c] represents a vertical wall.
    # eastWall[r][0] is the left boundary.
    # eastWall[r][COLS] is the right boundary.
    eastWall = [[1 for _ in range(COLS + 1)] for _ in range(ROWS)]

    start_row = random.randrange(ROWS)
    end_row = random.randrange(ROWS)

    # Opening at the left edge and right edge
    eastWall[start_row][0] = 0
    eastWall[end_row][COLS] = 0

    generation_visited = set()
    generation_stack = []
    generation_current = None

    solve_visited = set()
    solve_stack = []
    dead_ends = set()
    solution_path = []

    extra_walls_removed = 0
    mode = "ready"


def start_generation():
    """Begin the randomized DFS maze generation process."""
    global generation_current, generation_visited, generation_stack, mode

    reset_maze()
    generation_current = (random.randrange(ROWS), random.randrange(COLS))
    generation_visited.add(generation_current)
    generation_stack = []
    mode = "generating"


def start_solver():
    """Begin solving the generated maze using backtracking."""
    global solve_visited, solve_stack, dead_ends, solution_path, mode

    solve_visited = set()
    solve_stack = [(start_row, 0)]
    solve_visited.add((start_row, 0))
    dead_ends = set()
    solution_path = []
    mode = "solving"


def remove_wall(cell_a, cell_b):
    """Remove the wall between two adjacent cells."""
    r1, c1 = cell_a
    r2, c2 = cell_b

    # Moving east or west removes a vertical wall from eastWall.
    if r1 == r2:
        if c2 == c1 + 1:      # b is to the right of a
            eastWall[r1][c1 + 1] = 0
        elif c2 == c1 - 1:    # b is to the left of a
            eastWall[r1][c1] = 0

    # Moving north or south removes a horizontal wall from northWall.
    elif c1 == c2:
        if r2 == r1 + 1:      # b is below a
            northWall[r1 + 1][c1] = 0
        elif r2 == r1 - 1:    # b is above a
            northWall[r1][c1] = 0


def inside_maze(row, col):
    """Check whether a cell is inside the maze."""
    return 0 <= row < ROWS and 0 <= col < COLS


def unvisited_neighbors(cell):
    """Return all neighboring cells that were not visited during generation."""
    row, col = cell
    possible = [
        (row - 1, col),
        (row + 1, col),
        (row, col - 1),
        (row, col + 1),
    ]

    return [
        neighbor
        for neighbor in possible
        if inside_maze(neighbor[0], neighbor[1])
        and neighbor not in generation_visited
    ]


def add_bonus_cycles():
    """
    Bonus feature:
    Randomly remove a few extra internal walls after the perfect maze is generated.
    This creates loops/cycles and makes the maze more challenging.
    The outer boundary walls are not removed.
    """
    removed = 0

    # Randomly remove some internal horizontal walls.
    # r starts from 1 so the top outer boundary is not removed.
    for r in range(1, ROWS):
        for c in range(COLS):
            if northWall[r][c] == 1 and random.randint(1, 20) == 1:
                northWall[r][c] = 0
                removed += 1

    # Randomly remove some internal vertical walls.
    # c starts from 1 and ends before COLS so left/right outer boundaries are safe.
    for r in range(ROWS):
        for c in range(1, COLS):
            if eastWall[r][c] == 1 and random.randint(1, 20) == 1:
                eastWall[r][c] = 0
                removed += 1

    return removed


def generation_step():
    """Perform one visible step of the maze generation algorithm."""
    global generation_current, mode, extra_walls_removed

    if generation_current is None:
        return

    candidates = unvisited_neighbors(generation_current)

    if candidates:
        next_cell = random.choice(candidates)
        remove_wall(generation_current, next_cell)
        generation_stack.append(generation_current)
        generation_current = next_cell
        generation_visited.add(generation_current)
    else:
        if generation_stack:
            generation_current = generation_stack.pop()
        else:
            generation_current = None
            extra_walls_removed = add_bonus_cycles()
            mode = "generated"


def open_neighbors(cell):
    """Return all neighbors reachable from the current cell through open walls."""
    row, col = cell
    neighbors = []

    # North: there must be no north wall above the current cell.
    if row > 0 and northWall[row][col] == 0:
        neighbors.append((row - 1, col))

    # South: there must be no north wall above the cell below.
    if row < ROWS - 1 and northWall[row + 1][col] == 0:
        neighbors.append((row + 1, col))

    # West: there must be no vertical wall on the left side.
    if col > 0 and eastWall[row][col] == 0:
        neighbors.append((row, col - 1))

    # East: there must be no vertical wall on the right side.
    if col < COLS - 1 and eastWall[row][col + 1] == 0:
        neighbors.append((row, col + 1))

    random.shuffle(neighbors)
    return neighbors


def solver_step():
    """Perform one visible step of the maze solving backtracking algorithm."""
    global mode, solution_path

    if not solve_stack:
        mode = "no_solution"
        return

    current = solve_stack[-1]
    goal = (end_row, COLS - 1)

    if current == goal:
        solution_path = solve_stack.copy()
        mode = "solved"
        return

    candidates = [
        neighbor
        for neighbor in open_neighbors(current)
        if neighbor not in solve_visited
    ]

    if candidates:
        next_cell = candidates[0]
        solve_stack.append(next_cell)
        solve_visited.add(next_cell)
    else:
        dead_ends.add(current)
        solve_stack.pop()


def cell_top_left(row, col):
    """Return the top-left pixel position of a cell."""
    x = MARGIN + col * CELL_SIZE
    y = TOP_BAR + MARGIN + row * CELL_SIZE
    return x, y


def cell_center(row, col):
    """Return the center pixel position of a cell."""
    x, y = cell_top_left(row, col)
    return x + CELL_SIZE // 2, y + CELL_SIZE // 2


def draw_cell(screen, row, col, color, padding=4):
    """Draw a colored square inside a maze cell."""
    x, y = cell_top_left(row, col)
    rect = pygame.Rect(
        x + padding,
        y + padding,
        CELL_SIZE - padding * 2,
        CELL_SIZE - padding * 2,
    )
    pygame.draw.rect(screen, color, rect)


def draw_path(screen, path, color, width=5):
    """Draw a path by connecting the centers of cells."""
    if len(path) < 2:
        return

    points = [cell_center(r, c) for r, c in path]

    for i in range(len(points) - 1):
        pygame.draw.line(screen, color, points[i], points[i + 1], width)

    for point in points:
        pygame.draw.circle(screen, color, point, 5)


def draw_text(screen, font, text, x, y, color=BLACK):
    """Draw text on the screen."""
    image = font.render(text, True, color)
    screen.blit(image, (x, y))


def draw_maze(screen, font):
    """Draw the complete game screen."""
    screen.fill(WHITE)

    # Top instruction area
    draw_text(screen, font, "Building and Running Mazes", 20, 12, BLACK)
    draw_text(
        screen,
        font,
        "G = generate/eat walls   S = solve maze   R = reset   ESC = quit",
        20,
        40,
        DARK_GRAY,
    )

    if mode == "ready":
        status = "Ready: press G to generate a new maze."
    elif mode == "generating":
        status = "Generating: the mouse is eating walls using stack-based backtracking."
    elif mode == "generated":
        status = (
            f"Maze generated with bonus cycles: "
            f"{extra_walls_removed} extra walls removed. Press S to solve."
        )
    elif mode == "solving":
        status = "Solving: red path is the current search, blue cells are dead ends."
    elif mode == "solved":
        status = "Solved: green path is the final path from left opening to right opening."
    else:
        status = "No solution found."

    draw_text(screen, font, status, 20, 62, PURPLE)

    # Draw generation visited cells
    for row, col in generation_visited:
        draw_cell(screen, row, col, LIGHT_GRAY, padding=2)

    # Draw dead ends from solving
    for row, col in dead_ends:
        draw_cell(screen, row, col, BLUE, padding=7)

    # Draw current solving path
    if mode == "solving":
        draw_path(screen, solve_stack, RED, width=4)

    # Draw final solution path
    if mode == "solved":
        draw_path(screen, solution_path, GREEN, width=6)

    # Draw current generation mouse
    if generation_current is not None:
        pygame.draw.circle(screen, RED, cell_center(*generation_current), 8)

    # Draw horizontal walls from northWall
    for r in range(ROWS + 1):
        for c in range(COLS):
            if northWall[r][c] == 1:
                x1 = MARGIN + c * CELL_SIZE
                y1 = TOP_BAR + MARGIN + r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1
                pygame.draw.line(screen, BLACK, (x1, y1), (x2, y2), 4)

    # Draw vertical walls from eastWall
    for r in range(ROWS):
        for c in range(COLS + 1):
            if eastWall[r][c] == 1:
                x1 = MARGIN + c * CELL_SIZE
                y1 = TOP_BAR + MARGIN + r * CELL_SIZE
                x2 = x1
                y2 = y1 + CELL_SIZE
                pygame.draw.line(screen, BLACK, (x1, y1), (x2, y2), 4)

    # Start and end markers
    start = cell_center(start_row, 0)
    end = cell_center(end_row, COLS - 1)
    pygame.draw.circle(screen, RED, start, 7)
    pygame.draw.circle(screen, GREEN, end, 7)

    # Edge arrows showing entrance and exit
    pygame.draw.polygon(
        screen,
        RED,
        [
            (MARGIN - 20, start[1]),
            (MARGIN - 8, start[1] - 8),
            (MARGIN - 8, start[1] + 8),
        ],
    )

    pygame.draw.polygon(
        screen,
        GREEN,
        [
            (MARGIN + COLS * CELL_SIZE + 20, end[1]),
            (MARGIN + COLS * CELL_SIZE + 8, end[1] - 8),
            (MARGIN + COLS * CELL_SIZE + 8, end[1] + 8),
        ],
    )


def main():
    """Main game loop."""
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Building and Running Mazes")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    reset_maze()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                elif event.key == pygame.K_g:
                    start_generation()

                elif event.key == pygame.K_s:
                    if mode in ["generated", "solved", "no_solution"]:
                        start_solver()

                elif event.key == pygame.K_r:
                    reset_maze()

        # Animation speed: increase these values for faster animation.
        if mode == "generating":
            for _ in range(2):
                generation_step()

        if mode == "solving":
            for _ in range(2):
                solver_step()

        draw_maze(screen, font)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()