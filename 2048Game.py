import tkinter as tk
import random
from tkinter import messagebox, simpledialog

SIZE = 4

COLORS = {
    0: ("#2b2d42", "#2b2d42"),
    2: ("#6a4c93", "#ffffff"),
    4: ("#7b2cbf", "#ffffff"),
    8: ("#9d4edd", "#ffffff"),
    16: ("#c77dff", "#ffffff"),
    32: ("#e0aaff", "#000000"),
    64: ("#ff4d6d", "#ffffff"),
    128: ("#ff758f", "#ffffff"),
    256: ("#ff8fa3", "#000000"),
    512: ("#4cc9f0", "#000000"),
    1024: ("#4895ef", "#ffffff"),
    2048: ("#4361ee", "#ffffff")
}

# -------- SAVE / LOAD BEST SCORE --------

def load_best():
    try:
        with open("best_score.txt", "r") as f:
            return int(f.read())
    except:
        return 0

def save_best(score):
    with open("best_score.txt", "w") as f:
        f.write(str(score))

# ---------------- GAME LOGIC ----------------

def new_game():
    g = [[0]*SIZE for _ in range(SIZE)]
    add_tile(g); add_tile(g)
    return g

def add_tile(g):
    empty = [(i,j) for i in range(SIZE) for j in range(SIZE) if g[i][j]==0]
    if empty:
        i,j = random.choice(empty)
        g[i][j] = 2

def compress(r):
    return [x for x in r if x!=0] + [0]*(SIZE-len([x for x in r if x!=0]))

def merge(r):
    score = 0
    for i in range(SIZE-1):
        if r[i]==r[i+1] and r[i]!=0:
            r[i]*=2; score+=r[i]; r[i+1]=0
    return r, score

def move_left(g):
    new, sc = [], 0
    for r in g:
        r = compress(r)
        r, s = merge(r)
        r = compress(r)
        new.append(r); sc += s
    return new, sc

def reverse(g): return [r[::-1] for r in g]
def transpose(g): return list(map(list, zip(*g)))

def move(g, d):
    if d=="Left": return move_left(g)
    if d=="Right":
        ng,s = move_left(reverse(g)); return reverse(ng), s
    if d=="Up":
        ng,s = move_left(transpose(g)); return transpose(ng), s
    if d=="Down":
        ng,s = move_left(reverse(transpose(g))); return transpose(reverse(ng)), s

def game_over(g):
    for i in range(SIZE):
        for j in range(SIZE):
            if g[i][j]==0: return False
            if j<3 and g[i][j]==g[i][j+1]: return False
            if i<3 and g[i][j]==g[i+1][j]: return False
    return True

# ---------------- ALGORITHMS ----------------

def evaluate(g):
    empty = sum(r.count(0) for r in g)
    return empty*100 + max(max(r) for r in g)

# Hill Climbing
def hill_move(g):
    best, best_dir = -1, None
    for d in ["Up","Down","Left","Right"]:
        ng,_ = move(g,d)
        if ng != g:
            val = evaluate(ng)
            if val > best:
                best, best_dir = val, d
    return best_dir

# Best-First Search
def best_first_move(g):
    moves = []
    for d in ["Up","Down","Left","Right"]:
        ng,_ = move(g,d)
        if ng != g:
            moves.append((evaluate(ng), d))
    if moves:
        moves.sort(reverse=True)
        return moves[0][1]
    return None

# ---------------- GUI ----------------

class Game:
    def __init__(self, root):
        self.root = root
        self.grid = new_game()
        self.score = 0
        self.best = load_best()   # ✅ load saved score

        choice = simpledialog.askstring(
            "Mode",
            "Choose Mode:\n1 - Play Yourself\n2 - Best-First Search AI\n3 - Hill Climbing AI"
        )
        self.mode = choice

        root.configure(bg="#1e1e2f")

        self.label = tk.Label(root, text="Score: 0  Best: 0",
                              font=("Arial",16),
                              fg="white", bg="#1e1e2f")
        self.label.pack()

        self.frame = tk.Frame(root, bg="#121420")
        self.frame.pack()

        self.cells = [[tk.Label(self.frame, width=4, height=2,
                        font=("Arial",20,"bold"))
                        for j in range(SIZE)] for i in range(SIZE)]

        for i in range(SIZE):
            for j in range(SIZE):
                self.cells[i][j].grid(row=i,column=j,padx=5,pady=5)

        self.update_ui()

        if self.mode == "1":
            root.bind("<Up>", lambda e:self.play("Up"))
            root.bind("<Down>", lambda e:self.play("Down"))
            root.bind("<Left>", lambda e:self.play("Left"))
            root.bind("<Right>", lambda e:self.play("Right"))
        else:
            self.ai()

    def update_ui(self):
        for i in range(SIZE):
            for j in range(SIZE):
                val = self.grid[i][j]
                bg, fg = COLORS.get(val, ("#333","#fff"))
                self.cells[i][j].config(text=str(val) if val else "", bg=bg, fg=fg)
        self.label.config(text=f"Score: {self.score}  Best: {self.best}")

    def play(self, d):
        ng, sc = move(self.grid, d)
        if ng != self.grid:
            self.grid = ng
            self.score += sc

            # ✅ update best score permanently
            if self.score > self.best:
                self.best = self.score
                save_best(self.best)

            add_tile(self.grid)
            self.update_ui()

            if game_over(self.grid):
                messagebox.showinfo("Game Over", f"Score: {self.score}")
                self.grid = new_game()
                self.score = 0
                self.update_ui()

    def ai(self):
        if game_over(self.grid):
            return

        if self.mode == "2":
            d = best_first_move(self.grid)
        else:
            d = hill_move(self.grid)

        if d:
            self.play(d)
            self.root.after(200, self.ai)

# ---------------- RUN ----------------

root = tk.Tk()
root.title("2048 AI Project")
Game(root)
root.mainloop() 