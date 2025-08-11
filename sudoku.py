# sudoku_tk.py
import tkinter as tk
from tkinter import messagebox
import random
import copy

# ----------------------------
# Generator & Solver (fast)
# ----------------------------
def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num or board[i][col] == num:
            return False
    sr, sc = 3 * (row // 3), 3 * (col // 3)
    for r in range(sr, sr + 3):
        for c in range(sc, sc + 3):
            if board[r][c] == num:
                return False
    return True

def solve_board(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                nums = list(range(1, 10))
                for n in nums:
                    if is_valid(board, r, c, n):
                        board[r][c] = n
                        if solve_board(board):
                            return True
                        board[r][c] = 0
                return False
    return True

def solve_board_randomized(board):
    # same as solve_board but tries numbers in random order for generation
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                nums = list(range(1, 10))
                random.shuffle(nums)
                for n in nums:
                    if is_valid(board, r, c, n):
                        board[r][c] = n
                        if solve_board_randomized(board):
                            return True
                        board[r][c] = 0
                return False
    return True

def generate_full_board():
    board = [[0]*9 for _ in range(9)]
    solve_board_randomized(board)
    return board

def generate_puzzle(difficulty='easy'):
    board = generate_full_board()
    # number of cells to remove for difficulty (higher = harder)
    remove_map = {'easy': 35, 'medium': 45, 'hard': 55}
    remove = remove_map.get(difficulty, 35)
    attempts = remove
    while attempts > 0:
        r = random.randint(0,8)
        c = random.randint(0,8)
        if board[r][c] != 0:
            board[r][c] = 0
            attempts -= 1
    return board

# ----------------------------
# Tkinter UI
# ----------------------------
class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SkillCraft Sudoku")
        self.root.configure(bg="#0f1724")
        self.root.resizable(False, False)

        self.font = ("Segoe UI", 14)
        self.cells = [[None]*9 for _ in range(9)]
        self.fixed = [[False]*9 for _ in range(9)]
        self.puzzle = None
        self.solution = None

        self.create_header()
        self.create_board()
        self.create_controls()
        self.new_game('easy')

    # header
    def create_header(self):
        title = tk.Label(self.root, text="🧩 SkillCraft Sudoku", font=("Segoe UI", 20, "bold"),
                         fg="#e6eef8", bg="#0f1724")
        title.grid(row=0, column=0, columnspan=9, pady=(12,6))

    # board layout
    def create_board(self):
        board_frame = tk.Frame(self.root, bg="#0f1724")
        board_frame.grid(row=1, column=0, columnspan=9, padx=12, pady=6)

        vcmd = (self.root.register(self.validate_entry), '%P')

        for r in range(9):
            for c in range(9):
                e = tk.Entry(board_frame, width=2, font=self.font, justify='center',
                             bd=0, relief='flat', validate='key', validatecommand=vcmd,
                             disabledforeground='#ffd86b')
                e.grid(row=r, column=c, ipadx=10, ipady=10, padx=(0 if c%3 else 3), pady=(0 if r%3 else 3))
                e.bind("<FocusIn>", lambda ev, rr=r, cc=c: self.on_focus(rr, cc))
                e.bind("<KeyRelease>", lambda ev, rr=r, cc=c: self.on_key(rr, cc))
                self.cells[r][c] = e

        # draw light borders by changing background of containing frame cells (we used padding above)
        # style prefilled cells and normal cells via config when puzzle loaded

    # controls (difficulty, actions)
    def create_controls(self):
        ctrl_frame = tk.Frame(self.root, bg="#0f1724")
        ctrl_frame.grid(row=2, column=0, columnspan=9, pady=(8,14))

        # Difficulty buttons
        tk.Button(ctrl_frame, text="Easy", width=10, bg="#2dd4bf", fg="#042b2b", font=("Segoe UI", 11, "bold"),
                  command=lambda: self.new_game('easy')).grid(row=0, column=0, padx=6)
        tk.Button(ctrl_frame, text="Medium", width=10, bg="#f59e0b", fg="#4b2300", font=("Segoe UI", 11, "bold"),
                  command=lambda: self.new_game('medium')).grid(row=0, column=1, padx=6)
        tk.Button(ctrl_frame, text="Hard", width=10, bg="#ef4444", fg="#3b0b0b", font=("Segoe UI", 11, "bold"),
                  command=lambda: self.new_game('hard')).grid(row=0, column=2, padx=6)

        # Action buttons
        tk.Button(ctrl_frame, text="Check", width=10, bg="#60a5fa", fg="#04233b", font=("Segoe UI", 11, "bold"),
                  command=self.check_progress).grid(row=0, column=3, padx=12)
        tk.Button(ctrl_frame, text="Solve", width=10, bg="#10b981", fg="#022a1b", font=("Segoe UI", 11, "bold"),
                  command=self.show_solution).grid(row=0, column=4, padx=6)
        tk.Button(ctrl_frame, text="Clear", width=10, bg="#ef9a9a", fg="#3b0b0b", font=("Segoe UI", 11, "bold"),
                  command=self.clear_user_entries).grid(row=0, column=5, padx=6)

    # input validation: allow only '' or single digit 1-9
    def validate_entry(self, P):
        if P == "":
            return True
        if len(P) > 1:
            return False
        return P in "123456789"

    # focus highlight
    def on_focus(self, r, c):
        # remove prev highlights
        for i in range(9):
            for j in range(9):
                if not self.fixed[i][j]:
                    self.cells[i][j].config(bg="#071022")
        # highlight row & col & box
        for k in range(9):
            if not self.fixed[r][k]:
                self.cells[r][k].config(bg="#063b2e")
            if not self.fixed[k][c]:
                self.cells[k][c].config(bg="#063b2e")
        br = 3 * (r // 3); bc = 3 * (c // 3)
        for i in range(br, br+3):
            for j in range(bc, bc+3):
                if not self.fixed[i][j]:
                    self.cells[i][j].config(bg="#075e44")
        # center cell accent
        if not self.fixed[r][c]:
            self.cells[r][c].config(bg="#0ea5a4")

    # when user types, keep bg and value consistent
    def on_key(self, r, c):
        val = self.cells[r][c].get()
        if val == "":
            self.cells[r][c].config(fg="#ffffff")
        else:
            self.cells[r][c].config(fg="#d1fae5")

    # fill board entries from puzzle
    def load_puzzle(self, puzzle, solution):
        self.puzzle = copy.deepcopy(puzzle)
        self.solution = copy.deepcopy(solution)
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                cell.config(state='normal')
                if puzzle[r][c] != 0:
                    cell.delete(0, tk.END)
                    cell.insert(0, str(puzzle[r][c]))
                    cell.config(state='disabled', disabledbackground="#071226", disabledforeground="#ffd86b", fg="#ffd86b",
                                bg="#071226")
                    self.fixed[r][c] = True
                else:
                    cell.delete(0, tk.END)
                    cell.config(state='normal', bg="#071022", fg="#ffffff")
                    self.fixed[r][c] = False

    # create a new game
    def new_game(self, difficulty):
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        puzzle = generate_puzzle(difficulty)
        full = generate_full_board()  # generator creates solved board but our generate_puzzle already used full; regenerate to ensure solution
        # ensure solution corresponds to puzzle: create solution by solving puzzle copy
        solved_copy = copy.deepcopy(puzzle)
        if not solve_board(solved_copy):
            # if by chance puzzle is unsolvable (rare), fallback to full board
            solved_copy = full
        self.load_puzzle(puzzle, solved_copy)
        self.root.config(cursor="")
        messagebox.showinfo("New Game", f"New {difficulty.title()} puzzle generated!")

    # get current board as int matrix
    def get_current_board(self):
        board = [[0]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                s = self.cells[r][c].get()
                board[r][c] = int(s) if s.isdigit() else 0
        return board

    # check progress without revealing full solution
    def check_progress(self):
        if self.solution is None:
            return
        current = self.get_current_board()
        wrong = []
        filled = 0
        for r in range(9):
            for c in range(9):
                if current[r][c] != 0:
                    filled += 1
                    if current[r][c] != self.solution[r][c]:
                        wrong.append((r,c))
        if not wrong and filled == 81:
            messagebox.showinfo("Awesome!", "Perfect! You solved the puzzle 🎉")
            return
        # mark wrong cells temporarily
        if not wrong:
            messagebox.showinfo("Nice", "So far so good — no mistakes detected!")
            return
        for (r,c) in wrong:
            self.cells[r][c].config(bg="#7f1d1d", fg="#fff1f0")
        self.root.after(900, lambda: [self.cells[r][c].config(bg="#071022", fg="#ffffff") for (r,c) in wrong])
        messagebox.showwarning("Check", f"You have {len(wrong)} wrong entries. Wrong cells flashed in red.")

    # clear only user-entered cells (keep clues)
    def clear_user_entries(self):
        for r in range(9):
            for c in range(9):
                if not self.fixed[r][c]:
                    self.cells[r][c].delete(0, tk.END)
                    self.cells[r][c].config(bg="#071022", fg="#ffffff")

    # show full solution in the grid
    def show_solution(self):
        if self.solution is None:
            return
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                cell.config(state='normal')
                cell.delete(0, tk.END)
                cell.insert(0, str(self.solution[r][c]))
                cell.config(fg="#d1fae5", bg="#063b2e")
        messagebox.showinfo("Solved", "Solution displayed. Start a new game to play again.")

# ----------------------------
# Run app
# ----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuApp(root)
    root.mainloop()
