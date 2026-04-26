Building and Running Mazes

This project generates and solves a rectangular maze using Python and Pygame.

The maze is represented using two arrays:

- `northWall[r][c]` stores whether the upper wall of a cell exists.
- `eastWall[r][c]` stores whether the vertical wall exists on the side of a cell.

The maze is generated using a stack-based backtracking algorithm. A virtual mouse starts from a random cell, chooses unvisited neighboring cells, removes walls between cells, and backtracks when it reaches a dead end.

After the maze is generated, the program solves it using another backtracking algorithm. The red path shows the current search, blue cells show dead ends, and the green path shows the final solution from the left opening to the right opening.

Controls

- `G` - Generate maze
- `S` - Solve maze
- `R` - Reset maze
- `ESC` - Quit

Bonus Feature

After the normal maze is generated, the program randomly removes a few extra internal walls using a 1-in-20 chance. This creates cycles in the maze and makes it more challenging than a perfect maze because simple wall-following methods may fail.

Requirements

- Python 3.13
- Pygame

How to Run

```powershell
.\.venv\Scripts\Activate.ps1
python maze_game.py
```
