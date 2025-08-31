Simple Reflex Vacuum Cleaner Simulation

This project is a visual simulation of a simple reflex vacuum cleaner agent — a basic artificial intelligence (AI) concept used to demonstrate how agents perceive and act in an environment.

What Does It Do?

The program creates a 2D grid environment where some cells are dirty (brown) and others are clean (white).

A vacuum agent (blue) moves randomly across the grid.

If it lands on a dirty cell, it cleans it and increases its score.

The simulation runs for a fixed number of steps and visually shows:

Current step

Agent's score

Remaining dirty cells

Why Is This Important in AI?

This simulation is based on the Simple Reflex Agent model from Artificial Intelligence theory. It demonstrates:

Agent-Environment Interaction:
The vacuum acts based only on its current perception (dirty/clean) without memory or planning.

Perception-Action Loop:
It senses its cell, decides whether to clean or move, and updates the environment.

Performance Measurement:
The agent is scored based on how much dirt it cleans, introducing a performance metric — a key AI concept.

Limitations of Simple Reflex Agents:

They lack memory or learning.

They cannot optimize movement.

They may leave some dirt uncleaned due to randomness.

This is often the first step in understanding intelligent agents, leading to more advanced AI approaches like model-based agents, goal-based agents, and learning agents.

How to Run

Install the required library:

pip install matplotlib


Run the simulation:

python vacuum_simulation.py


Watch the animation — each step updates the grid until the simulation ends.

Example Output

Brown cells: Dirt

White cells: Clean area

Blue cell: Agent's current position

Title shows:

Current step number

Score (cleaned cells)

Remaining dirt

At the end, you get a final report of:

Final Score

Steps Taken

Dirt Remaining

Future Improvements

Make the agent smarter (model-based) to avoid unnecessary moves.

Add path tracking to visualize its movement.

Implement learning so it improves over time.