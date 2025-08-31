import random
import time
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

class Environment:
    def __init__(self, rows, cols):
        self.grid = [[random.randint(0, 1) for _ in range(cols)] for _ in range(rows)]
        self.rows = rows
        self.cols = cols

    def is_dirty(self, r, c):
        return self.grid[r][c] == 1

    def clean(self, r, c):
        self.grid[r][c] = 0

    def remaining_dirt(self):
        return sum(sum(row) for row in self.grid)

class SimpleReflexVacuumAgent:
    def __init__(self, env):
        self.r = random.randint(0, env.rows - 1)
        self.c = random.randint(0, env.cols - 1)
        self.env = env
        self.score = 0
        self.steps_taken = 0

    def step(self):
        self.steps_taken += 1
        if self.env.is_dirty(self.r, self.c):
            self.env.clean(self.r, self.c)
            self.score += 1
        else:
            directions = [(0,1), (0,-1), (1,0), (-1,0)]
            dr, dc = random.choice(directions)
            self.r = max(0, min(self.env.rows - 1, self.r + dr))
            self.c = max(0, min(self.env.cols - 1, self.c + dc))

def animate_simulation(rows=5, cols=5, steps=30, delay=0.6):
    env = Environment(rows, cols)
    agent = SimpleReflexVacuumAgent(env)

    cmap = ListedColormap(["white", "brown", "blue"])  # 0=Clean, 1=Dirty, 2=Agent

    for step in range(steps):
        grid_copy = [row[:] for row in env.grid]
        grid_copy[agent.r][agent.c] = 2  # Mark agent position
        plt.imshow(grid_copy, cmap=cmap)
        plt.title(
            f"Step: {step+1}/{steps}\n"
            f"Score: {agent.score} | Remaining Dirt: {env.remaining_dirt()}"
        )
        plt.axis('off')
        plt.show(block=False)
        plt.pause(delay)
        plt.clf()
        agent.step()

    plt.close()
    print(f"Final Score: {agent.score}")
    print(f"Steps Taken: {agent.steps_taken}")
    print(f"Dirt Remaining: {env.remaining_dirt()}")

animate_simulation(rows=5, cols=5, steps=30, delay=0.6)
