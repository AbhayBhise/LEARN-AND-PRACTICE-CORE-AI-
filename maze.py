import tkinter as tk
from tkinter import ttk
from collections import deque
import heapq
import math

# ---------------- Maze Definitions ----------------
mazes = {
    "Easy": [
        ["S",0,0,1,0,0,0,1,0,0],
        [0,1,0,0,1,0,1,0,1,0],
        [0,0,0,0,1,0,0,0,1,0],
        [1,1,0,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,1,1,0],
        [0,1,1,1,1,1,0,0,0,0],
        [0,1,0,0,0,0,0,1,1,0],
        [0,0,0,1,1,1,0,0,1,0],
        [1,0,0,0,0,0,1,0,1,0],
        [0,0,1,1,1,0,0,0,0,"G"]
    ],
    "Medium": [
        ["S",0,1,0,1,0,1,0,0,0],
        [0,1,1,0,1,0,1,0,1,0],
        [0,0,0,0,1,0,0,1,1,0],
        [1,1,0,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,1,1,0],
        [0,1,1,1,1,1,0,0,0,0],
        [0,1,0,0,0,0,0,1,1,0],
        [0,0,0,1,1,1,0,0,1,0],
        [1,0,0,0,0,0,1,0,1,0],
        [0,0,1,1,1,0,0,0,0,"G"]
    ],
    "Hard": [
        ["S",0,0,1,0,1,0,1,0,1],
        [1,0,1,0,1,0,1,0,1,0],
        [0,0,0,0,0,1,0,1,0,1],
        [1,1,1,1,0,1,0,1,0,1],
        [0,0,0,0,0,0,0,0,0,1],
        [1,0,1,1,1,1,1,1,0,1],
        [0,0,0,0,0,0,0,1,0,1],
        [1,1,1,1,1,1,0,1,0,1],
        [0,0,0,0,0,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,0,"G"]
    ]
}

# ---------------- GUI Application ----------------
class MazeSolverGUI:
    CELL_SIZE = 44
    DELAY_MS = 420  # animation delay in ms (adjust to slow/fast)

    COLORS = {
        "wall": "#222222",
        "free": "#ffffff",
        "start": "#2ecc71",
        "goal": "#e74c3c",
        "visited": "#f1c40f",
        "frontier": "#ff8c00",
        "path": "#1f77ff",
        "preview": "#00cfe6",
        "gridline": "#dcdcdc",
        "bg": "#f4f5f7"
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver Visualizer")
        # Full screen (zoomed) - cross-platform friendly
        try:
            self.root.state("zoomed")
        except:
            try:
                self.root.attributes("-fullscreen", True)
            except:
                pass

        # Variables
        self.algorithm = tk.StringVar(value="BFS")
        self.maze_name = tk.StringVar(value="Easy")
        self.heuristic_name = tk.StringVar(value="Manhattan")
        self.paused = False
        self.frontier_click_regions = []  # (x0,y0,x1,y1, payload)
        self.selected_preview = []
        self.search_generator = None
        self.steps = 0

        # Top control bar
        top = tk.Frame(root, bg=self.COLORS["bg"], pady=6)
        top.pack(side="top", fill="x")

        tk.Label(top, text="Maze:", bg=self.COLORS["bg"]).pack(side="left", padx=(8,2))
        ttk.Combobox(top, textvariable=self.maze_name, values=list(mazes.keys()), width=8, state="readonly").pack(side="left")
        tk.Label(top, text="Algorithm:", bg=self.COLORS["bg"]).pack(side="left", padx=(12,2))
        ttk.Combobox(top, textvariable=self.algorithm, values=["BFS","DFS","A*"], width=8, state="readonly").pack(side="left")
        tk.Label(top, text="Heuristic:", bg=self.COLORS["bg"]).pack(side="left", padx=(12,2))
        self.heuristic_combo = ttk.Combobox(top, textvariable=self.heuristic_name,
                                            values=["Manhattan","Euclidean","Diagonal (Chebyshev)"],
                                            width=22, state="readonly")
        self.heuristic_combo.pack(side="left")
        # heuristic combo only relevant for A*
        self.heuristic_combo.config(state="disabled")

        tk.Button(top, text="Start", command=self.start_search).pack(side="left", padx=10)
        self.pause_btn = tk.Button(top, text="Pause", command=self.toggle_pause, state="disabled")
        self.pause_btn.pack(side="left")
        tk.Button(top, text="Reset", command=self.reset_maze).pack(side="left", padx=8)

        self.info_bar = tk.Label(top, text="Steps: 0 | Path: 0", bg=self.COLORS["bg"])
        self.info_bar.pack(side="left", padx=18)

        # Main frame: left = maze, right = info panel
        main = tk.Frame(root, bg=self.COLORS["bg"])
        main.pack(fill="both", expand=True, padx=12, pady=8)

        # Left: Maze canvas (keeps fixed logical size; scroll if window is small)
        self.canvas = tk.Canvas(main, bg="white", highlightthickness=1, highlightbackground="#999")
        self.canvas.pack(side="left", padx=8, pady=8)

        # Right panel for frontier, explanation, A* table etc.
        right = tk.Frame(main, width=420, bg=self.COLORS["bg"])
        right.pack(side="left", fill="y", padx=(12,20))

        # Algorithm description (static + dynamic)
        desc_frame = tk.LabelFrame(right, text="Algorithm Info", bg=self.COLORS["bg"])
        desc_frame.pack(fill="x", padx=6, pady=6)
        self.alg_desc = tk.Label(desc_frame, justify="left", anchor="w", bg=self.COLORS["bg"], wraplength=380,
                                 text=self.algorithm_description_text())
        self.alg_desc.pack(fill="x", padx=6, pady=6)
        # live status
        self.current_action = tk.Label(desc_frame, justify="left", anchor="w", bg=self.COLORS["bg"], fg="#333",
                                       text="Currently: (idle)")
        self.current_action.pack(fill="x", padx=6, pady=(0,6))

        # Structure label
        self.structure_label = tk.Label(right, text="Structure: —", bg=self.COLORS["bg"], font=("Segoe UI", 10, "bold"), anchor="w")
        self.structure_label.pack(fill="x", padx=6, pady=(6,2))

        # Frontier mini-canvas (visual & clickable)
        self.frontier_canvas = tk.Canvas(right, width=380, height=320, bg="#fbfbfc", highlightthickness=1, highlightbackground="#ccc")
        self.frontier_canvas.pack(padx=6, pady=(0,8))
        self.frontier_canvas.bind("<Button-1>", self.on_frontier_click)

        # A* specific table (show f,g,h) - only visible when A* selected
        astar_frame = tk.LabelFrame(right, text="A* Frontier (f,g,h)", bg=self.COLORS["bg"])
        astar_frame.pack(fill="both", expand=False, padx=6, pady=6)
        self.astar_tree = ttk.Treeview(astar_frame, columns=("node","f","g","h"), show="headings", height=6)
        self.astar_tree.heading("node", text="Node (r,c)")
        self.astar_tree.heading("f", text="f")
        self.astar_tree.heading("g", text="g")
        self.astar_tree.heading("h", text="h")
        self.astar_tree.column("node", width=120)
        self.astar_tree.column("f", width=70, anchor="center")
        self.astar_tree.column("g", width=70, anchor="center")
        self.astar_tree.column("h", width=70, anchor="center")
        self.astar_tree.pack(fill="x", padx=4, pady=6)
        # hide astar frame initially
        astar_frame.pack_forget()
        self.astar_frame = astar_frame

        # Legend
        self.legend = tk.Label(right, text="Legend:\n• Orange = frontier (on grid)\n• Yellow = explored\n• Blue = final path\n• Cyan = preview path", justify="left", bg=self.COLORS["bg"])
        self.legend.pack(padx=6, pady=6, anchor="w")

        # Footer: small controls info
        self.footer = tk.Label(right, text="Tip: Click a frontier entry to preview its path. Use Pause to inspect state.", bg=self.COLORS["bg"])
        self.footer.pack(padx=6, pady=6, anchor="w")

        # prepare maze
        self.reset_maze()

        # update algorithm description when selection changes
        self.algorithm.trace_add("write", lambda *args: self.on_algorithm_change())

    # ---------------- Helpers ----------------
    def on_algorithm_change(self):
        algo = self.algorithm.get()
        # show/hide heuristic combo & A* panel
        if algo == "A*":
            self.heuristic_combo.config(state="readonly")
            self.astar_frame.pack(fill="both", padx=6, pady=6)
            self.structure_label.config(text="Structure: Priority Queue (A*)")
        else:
            self.heuristic_combo.config(state="disabled")
            self.astar_frame.pack_forget()
            self.structure_label.config(text=("Structure: Queue (FIFO)" if algo=="BFS" else "Structure: Stack (LIFO)"))
        # update description text
        self.alg_desc.config(text=self.algorithm_description_text())

    def algorithm_description_text(self):
        algo = self.algorithm.get()
        if algo == "BFS":
            return ("Breadth-First Search (BFS):\nExplores the search space level-by-level starting from the start node. "
                    "Uses a queue (FIFO). Guarantees the shortest path on an unweighted grid.")
        elif algo == "DFS":
            return ("Depth-First Search (DFS):\nExplores as deep as possible along each branch before backtracking. "
                    "Uses a stack (LIFO). Not guaranteed to find the shortest path.")
        else:
            return ("A* Search:\nA* uses a priority queue ordered by f(n) = g(n) + h(n). "
                    "g(n) is the cost from the start to n; h(n) is a heuristic estimate from n to the goal. "
                    "Use a suitable heuristic (Manhattan/Euclidean/Chebyshev) based on allowed moves.")

    def reset_maze(self):
        # state
        self.maze = [row.copy() for row in mazes[self.maze_name.get()]]
        self.rows = len(self.maze); self.cols = len(self.maze[0])
        self.rects = [[None]*self.cols for _ in range(self.rows)]
        self.steps = 0
        self.search_generator = None
        self.paused = False
        self.pause_btn.config(text="Pause", state="disabled")
        self.frontier_click_regions.clear()
        self.clear_preview()
        # draw canvas sized to maze
        w = self.cols * self.CELL_SIZE
        h = self.rows * self.CELL_SIZE
        self.canvas.config(width=w, height=h)
        self.draw_maze()
        self.info_bar.config(text="Steps: 0 | Path: 0")
        self.current_action.config(text="Currently: (idle)")
        self.frontier_canvas.delete("all")
        # hide astar frame if needed
        if self.algorithm.get() != "A*":
            self.astar_frame.pack_forget()

    def draw_maze(self):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                x0 = c*self.CELL_SIZE; y0 = r*self.CELL_SIZE
                x1 = x0 + self.CELL_SIZE; y1 = y0 + self.CELL_SIZE
                val = self.maze[r][c]
                if val == "S":
                    color = self.COLORS["start"]
                elif val == "G":
                    color = self.COLORS["goal"]
                elif val == 1:
                    color = self.COLORS["wall"]
                else:
                    color = self.COLORS["free"]
                rect = self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=self.COLORS["gridline"])
                self.rects[r][c] = rect
        self.root.update()

    def find_start_goal(self):
        start = goal = None
        for r in range(self.rows):
            for c in range(self.cols):
                if self.maze[r][c] == "S": start = (r,c)
                elif self.maze[r][c] == "G": goal = (r,c)
        return start, goal

    def neighbors(self, r, c):
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.maze[nr][nc] != 1:
                yield (nr, nc)

    # ---------------- Heuristics ----------------
    def heuristic(self, a, b):
        (r1,c1), (r2,c2) = a, b
        name = self.heuristic_name.get()
        if name == "Euclidean":
            return math.hypot(r2-r1, c2-c1)
        elif name == "Diagonal (Chebyshev)":
            return max(abs(r2-r1), abs(c2-c1))
        else:
            return abs(r2-r1) + abs(c2-c1)

    # ---------------- Controls ----------------
    def start_search(self):
        self.reset_maze()
        algo = self.algorithm.get()
        if algo == "BFS":
            self.structure_label.config(text="Structure: Queue (FIFO)")
            self.current_action.config(text="Currently: Starting BFS")
            self.search_generator = self.bfs()
        elif algo == "DFS":
            self.structure_label.config(text="Structure: Stack (LIFO)")
            self.current_action.config(text="Currently: Starting DFS")
            self.search_generator = self.dfs()
        else:
            self.structure_label.config(text="Structure: Priority Queue (A*)")
            self.current_action.config(text="Currently: Starting A*")
            self.search_generator = self.astar()

        self.pause_btn.config(state="normal")
        self.paused = False
        self.pause_btn.config(text="Pause")
        self.steps = 0
        self.schedule_step()

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.config(text=("Resume" if self.paused else "Pause"))
        if not self.paused:
            self.schedule_step()

    def schedule_step(self):
        if not self.paused and self.search_generator:
            self.root.after(self.DELAY_MS, self.step_search)

    def step_search(self):
        if self.paused or not self.search_generator:
            return
        try:
            done, path, frontier_display, explored = next(self.search_generator)
            self.steps += 1
            self.info_bar.config(text=f"Steps: {self.steps} | Path: {len(path)}")
            self.current_action.config(text=self.describe_action(frontier_display, explored))
            # render frontier on maze and side panel
            self.render_frontier(frontier_display, explored)
            if not done:
                self.schedule_step()
            else:
                # show final path
                self.show_final_path(path)
                self.current_action.config(text="Currently: Goal reached!")
                self.pause_btn.config(state="disabled")
        except StopIteration:
            self.pause_btn.config(state="disabled")
            return

    # ---------------- Descriptive text ----------------
    def describe_action(self, frontier_display, explored):
        algo = self.algorithm.get()
        if algo == "A*":
            # show top of priority queue if any
            if frontier_display:
                top = frontier_display[0]
                n = top["node"]
                return f"Currently: frontier top {n} with f={round(top.get('f',0),2)} (g={top.get('g',0)}, h={round(top.get('h',0),2)})"
            else:
                return "Currently: frontier empty"
        else:
            if frontier_display:
                # name first frontier element
                n = frontier_display[0]["node"]
                return f"Currently: next frontier item {n}"
            else:
                return "Currently: frontier empty"

    # ---------------- Frontier rendering ----------------
    def render_frontier(self, items, explored):
        # clear preview highlights from previous selection but keep final path/visited as is
        # First, restore free cells that are not explored/path/preview/start/goal/wall
        for r in range(self.rows):
            for c in range(self.cols):
                val = self.maze[r][c]
                if val in ("S","G",1): continue
                fill = self.canvas.itemcget(self.rects[r][c], "fill")
                # if it's currently frontier color, reset it to free; visited & path & preview we preserve here
                if fill == self.COLORS["frontier"]:
                    self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["free"])

        # mark visited (explored/closed) in yellow
        for (r,c) in explored:
            if self.maze[r][c] not in ("S","G",1):
                self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["visited"])

        # mark frontier nodes on the maze
        for d in items:
            r,c = d["node"]
            if self.maze[r][c] in ("S","G",1): continue
            current = self.canvas.itemcget(self.rects[r][c], "fill")
            # do not override preview or final path
            if current not in (self.COLORS["path"], self.COLORS["preview"]):
                self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["frontier"])

        # draw frontier list graphically on right side canvas
        self.frontier_canvas.delete("all")
        self.frontier_click_regions.clear()
        margin = 8
        box = 18
        y = margin
        algo = self.algorithm.get()
        title = "Frontier (showing next items)"
        self.frontier_canvas.create_text(margin, y, anchor="nw", text=title, font=("Segoe UI", 10, "bold"))
        y += 22
        max_show = 14
        for i, d in enumerate(items[:max_show]):
            node = d["node"]
            # orange square and label
            self.frontier_canvas.create_rectangle(margin, y, margin+box, y+box, fill=self.COLORS["frontier"], outline="#777")
            lbl = f"{i:>2}: {node}"
            if algo == "A*":
                f = round(d.get("f",0),2); g = d.get("g",0); h = round(d.get("h",0),2)
                txt = f"{lbl}   f={f}  g={g}  h={h}"
            else:
                txt = f"{lbl}"
            self.frontier_canvas.create_text(margin+box+8, y+2, anchor="nw", text=txt, font=("Consolas", 10))
            # store clickable rect region referencing the payload
            x0 = margin; x1 = 380; y0 = y; y1 = y+box
            self.frontier_click_regions.append((x0,y0,x1,y1,d))
            y += box + 6

        # update A* table if visible
        if self.algorithm.get() == "A*":
            # clear tree
            for it in self.astar_tree.get_children():
                self.astar_tree.delete(it)
            for d in items[:50]:
                node = str(d["node"])
                f = round(d.get("f", 0), 3)
                g = d.get("g", 0)
                h = round(d.get("h", 0), 3)
                self.astar_tree.insert("", "end", values=(node, f, g, h))

    def on_frontier_click(self, event):
        # click handling: find which region
        for (x0,y0,x1,y1,payload) in self.frontier_click_regions:
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                path = payload.get("path", [])
                self.preview_path(path)
                break

    def preview_path(self, path):
        # clear existing preview highlights (restore those cells to frontier/free)
        self.clear_preview()
        for (r,c) in path:
            if self.maze[r][c] in ("S","G",1): continue
            current = self.canvas.itemcget(self.rects[r][c], "fill")
            if current == self.COLORS["path"]:
                continue
            # color preview
            self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["preview"])
            self.selected_preview.append((r,c))

    def clear_preview(self):
        for (r,c) in self.selected_preview:
            if self.maze[r][c] in ("S","G",1): continue
            # restore to visited color if visited else free; it's ok to be conservative
            fill = self.canvas.itemcget(self.rects[r][c], "fill")
            # default: free; render_frontier will recolor frontier/explored appropriately next
            self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["free"])
        self.selected_preview.clear()

    def mark_cell(self, r, c, key):
        self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS[key])

    def show_final_path(self, path):
        self.clear_preview()
        for (r,c) in path:
            if self.maze[r][c] in ("S","G",1): continue
            self.canvas.itemconfig(self.rects[r][c], fill=self.COLORS["path"])
        self.root.update()

    # ---------------- Search Generators ----------------
    def bfs(self):
        start, goal = self.find_start_goal()
        queue = deque()
        queue.append((start, [start]))
        visited = set([start])
        while queue:
            (r,c), path = queue.popleft()
            if (r,c) != start and self.maze[r][c] not in ("S","G"):
                self.mark_cell(r,c,"visited")
            # build frontier display
            display = [{"node": pos, "path": pth} for (pos,pth) in list(queue)]
            yield (False, path, display, visited)
            if (r,c) == goal:
                self.show_final_path(path)
                yield (True, path, display, visited)
                return
            for nr,nc in self.neighbors(r,c):
                if (nr,nc) not in visited:
                    visited.add((nr,nc))
                    queue.append(((nr,nc), path+[(nr,nc)]))

    def dfs(self):
        start, goal = self.find_start_goal()
        stack = [(start, [start])]
        visited = set([start])
        while stack:
            (r,c), path = stack.pop()
            if (r,c) != start and self.maze[r][c] not in ("S","G"):
                self.mark_cell(r,c,"visited")
            display = [{"node": pos, "path": pth} for (pos,pth) in list(stack)]
            yield (False, path, display, visited)
            if (r,c) == goal:
                self.show_final_path(path)
                yield (True, path, display, visited)
                return
            for nr,nc in reversed(list(self.neighbors(r,c))):
                if (nr,nc) not in visited:
                    visited.add((nr,nc))
                    stack.append(((nr,nc), path+[(nr,nc)]))

    def astar(self):
        start, goal = self.find_start_goal()
        open_heap = []
        counter = 0
        g0 = 0
        h0 = self.heuristic(start, goal)
        heapq.heappush(open_heap, (g0+h0, counter, g0, start, [start]))
        closed = set()
        while open_heap:
            f, _, g, (r,c), path = heapq.heappop(open_heap)
            if (r,c) in closed:
                continue
            closed.add((r,c))
            if (r,c) != start and self.maze[r][c] not in ("S","G"):
                self.mark_cell(r,c,"visited")
            # take a readable snapshot of heap without popping it (for display)
            snapshot = []
            for (ff, __, gg, node, pth) in open_heap:
                rr, cc = node
                hh = ff - gg
                snapshot.append({"node": (rr,cc), "path": pth, "g": gg, "h": hh, "f": ff})
            snapshot.sort(key=lambda d: (d["f"], d["g"]))
            yield (False, path, snapshot, closed)
            if (r,c) == goal:
                self.show_final_path(path)
                yield (True, path, snapshot, closed)
                return
            for nr,nc in self.neighbors(r,c):
                if (nr,nc) in closed:
                    continue
                g_new = g + 1
                h_new = self.heuristic((nr,nc), goal)
                f_new = g_new + h_new
                counter += 1
                heapq.heappush(open_heap, (f_new, counter, g_new, (nr,nc), path+[(nr,nc)]))

# ---------------- Run App ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = MazeSolverGUI(root)
    root.mainloop()
