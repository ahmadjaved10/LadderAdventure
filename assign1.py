import heapq as pq
from tkinter import messagebox, ttk, Tk, StringVar, Canvas
from collections import deque, defaultdict as dd

class WordTransformationGame:
    def __init__(self, master_window):
        self.window = master_window
        self.window.title("Word Challenge")
        self.window.geometry("800x600")
        
        # Game initialization
        self.lexicon = self.load_word_base()
        self.pattern_groups = self.create_pattern_groups()
        self.configure_game_state()
        self.initialize_opening_interface()

    def configure_game_state(self):
        """Reset all game state variables"""
        self.current_word = ""
        self.target_word = ""
        self.remaining_moves = 0
        self.forbidden_words = set()
        self.word_chain = []
        self.difficulty = "medium"

    def load_word_base(self, filename="dictionary.txt"):
        """Load valid words from dictionary file"""
        try:
            with open(filename) as file:
                return {word.strip().lower() for word in file if 3 <= len(word.strip()) <= 6}
        except FileNotFoundError:
            messagebox.showerror("Error", "Dictionary file not found!")
            return set()

    def create_pattern_groups(self):
        """Create word pattern groups for neighbor lookup"""
        pattern_dict = dd(list)
        for term in self.lexicon:
            for i in range(len(term)):
                pattern = term[:i] + '_' + term[i+1:]
                pattern_dict[pattern].append(term)
        return pattern_dict

    def initialize_opening_interface(self):
        """Create initial welcome screen"""
        for widget in self.window.winfo_children():
            widget.destroy()

        container = ttk.Frame(self.window, padding=20)
        container.pack(expand=True)

        # Interface components
        ttk.Label(container, text="WORD CHALLENGE", 
                 font=("Helvetica", 24, "bold")).grid(row=0, column=0, pady=20)
        
        self.setup_mode_selection(container)
        self.setup_difficulty_settings(container)
        ttk.Button(container, text="Begin New Game", 
                  command=self.prepare_new_game).grid(row=9, column=0, pady=20)

    def setup_mode_selection(self, parent):
        """Create game mode radio buttons"""
        ttk.Label(parent, text="Select Game Mode:", 
                font=("Helvetica", 12)).grid(row=1, column=0, pady=10)
        
        self.mode_choice = StringVar()
        challenges = [
            ("Beginner", "cat", "dog"),
            ("Intermediate", "stone", "money"),
            ("Expert", "cold", "warm")
        ]
        
        for i, (mode, start, end) in enumerate(challenges):
            ttk.Radiobutton(
                parent,
                text=f"{mode}: {start.upper()} → {end.upper()}",
                variable=self.mode_choice,
                value=f"{start},{end},{'cord' if mode == 'Expert' else ''}"
            ).grid(row=2+i, column=0, sticky="w", pady=5)

    def setup_difficulty_settings(self, parent):
        """Create difficulty selection"""
        ttk.Label(parent, text="Select Difficulty Level:", 
                font=("Helvetica", 12)).grid(row=5, column=0, pady=10)
        
        self.difficulty_setting = StringVar(value="medium")
        difficulties = [("Easy", "easy"), ("Medium", "medium"), ("Hard", "hard")]
        
        for i, (label, value) in enumerate(difficulties):
            ttk.Radiobutton(
                parent,
                text=label,
                variable=self.difficulty_setting,
                value=value
            ).grid(row=6+i, column=0, sticky="w", pady=5)

    def prepare_new_game(self):
        """Initialize new game session"""
        if not self.mode_choice.get():
            messagebox.showwarning("Selection Missing", "Please choose a game mode!")
            return
            
        mode_data = self.mode_choice.get().split(',')
        self.current_word, self.target_word, blocked = mode_data
        self.forbidden_words = set(blocked.split(',')) if blocked else set()
        self.difficulty = self.difficulty_setting.get()
        self.word_chain = [self.current_word]

        # Set moves based on difficulty
        difficulty_moves = {"easy": 10, "medium": 8, "hard": 6}
        self.remaining_moves = difficulty_moves.get(self.difficulty, 8)

        self.create_game_interface()

    def create_game_interface(self):
        """Create main game interface"""
        for widget in self.window.winfo_children():
            widget.destroy()

        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill="both", expand=True)

        # Game header
        header = ttk.Frame(main_frame)
        header.pack(fill="x")

        ttk.Label(header, 
                text=f"Transform: {self.current_word.upper()} → {self.target_word.upper()}",
                font=("Helvetica", 14, "bold")).pack(side="left")

        self.moves_display = ttk.Label(header, 
                                     text=f"Moves Remaining: {self.remaining_moves}",
                                     font=("Helvetica", 12))
        self.moves_display.pack(side="right", padx=20)

        ttk.Label(header, 
                text=f"Difficulty: {self.difficulty.capitalize()}", 
                font=("Helvetica", 12)).pack(side="right", padx=20)

        # Game visualization
        self.game_board = Canvas(main_frame, bg="white", height=300)
        self.game_board.pack(fill="both", expand=True, pady=20)
        self.refresh_display()

        # Player input section
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill="x")

        self.player_input = StringVar()
        ttk.Entry(input_frame, textvariable=self.player_input, width=15,
                font=("Helvetica", 12)).pack(side="left", padx=5)

        ttk.Button(input_frame, text="Make Move", 
                  command=self.process_move).pack(side="left", padx=5)

        # Hint system
        hint_frame = ttk.Frame(main_frame)
        hint_frame.pack(fill="x", pady=10)

        self.hint_method = StringVar(value="bfs")
        ttk.Combobox(hint_frame, textvariable=self.hint_method,
                    values=["BFS", "UCS", "A*"], state="readonly").pack(side="left", padx=5)

        ttk.Button(hint_frame, text="Show Hint", 
                  command=self.provide_hint).pack(side="left", padx=5)

    def refresh_display(self):
        """Update the visual path display"""
        self.game_board.delete("all")
        x, y = 50, 150
        for idx, word in enumerate(self.word_chain):
            node_color = "#4CAF50" if word == self.target_word else \
                       "#FF5252" if word in self.forbidden_words else "#03A9F4"
            
            self.game_board.create_oval(x-30, y-15, x+30, y+15, fill=node_color, outline="")
            self.game_board.create_text(x, y, text=word.upper(), 
                                      font=("Helvetica", 10, "bold"), fill="white")
            if idx > 0:
                self.game_board.create_line(x-60, y, x-30, y, arrow="last", width=2)
            x += 60

    def process_move(self):
        """Handle player's move attempt"""
        attempt = self.player_input.get().lower().strip()
        self.player_input.set("")

        if not attempt:
            return

        if not self.validate_attempt(attempt):
            self.handle_invalid_move(attempt)
            return

        self.update_game_state(attempt)

    def validate_attempt(self, word):
        """Check if move is valid"""
        return (word in self.lexicon and
                len(word) == len(self.current_word) and
                sum(c1 != c2 for c1, c2 in zip(word, self.current_word)) == 1 and
                word not in self.forbidden_words)

    def handle_invalid_move(self, attempt):
        """Process invalid move attempts"""
        messagebox.showerror("Invalid Move", 
                           "Must change exactly one letter!\nUse valid dictionary word.")
        if attempt in self.lexicon:
            self.remaining_moves -= 1
            self.moves_display.config(text=f"Moves Remaining: {self.remaining_moves}")
            if self.remaining_moves <= 0:
                self.end_game(False)

    def update_game_state(self, new_word):
        """Update game state after valid move"""
        self.word_chain.append(new_word)
        self.current_word = new_word
        self.remaining_moves -= 1
        self.moves_display.config(text=f"Moves Remaining: {self.remaining_moves}")
        self.refresh_display()

        if self.current_word == self.target_word:
            self.end_game(True)
        elif self.remaining_moves <= 0:
            self.end_game(False)

    def provide_hint(self):
        """Provide pathfinding hint to player"""
        if self.remaining_moves <= 0:
            messagebox.showwarning("No Moves Left", "You're out of moves!")
            return

        algorithm = self.hint_method.get().lower()
        pathfinder = {
            "bfs": self.find_shortest_path,
            "ucs": self.search_cost_based,
            "a*": self.search_heuristic_based
        }.get(algorithm, self.find_shortest_path)

        solution_path = pathfinder()
        
        if solution_path and len(solution_path) > 1:
            hint_word = solution_path[1]
            messagebox.showinfo("Strategy Hint", 
                              f"Suggested Move: {hint_word.upper()}\n({algorithm.upper()} Method)")
            self.remaining_moves -= 1
            self.moves_display.config(text=f"Moves Remaining: {self.remaining_moves}")
            if self.remaining_moves <= 0:
                self.end_game(False)
        else:
            messagebox.showwarning("No Path", "No valid transformation path exists!")

    def find_shortest_path(self):
        """Breadth-First Search implementation"""
        visited = set()
        queue = deque([(self.current_word, [self.current_word])])

        while queue:
            word, path = queue.popleft()
            if word == self.target_word:
                return path
            if word in visited:
                continue
            visited.add(word)

            for i in range(len(word)):
                pattern = word[:i] + '_' + word[i+1:]
                for neighbor in self.pattern_groups[pattern]:
                    if neighbor not in visited and neighbor != word and neighbor not in self.forbidden_words:
                        queue.append((neighbor, path + [neighbor]))
        return []

    def search_cost_based(self):
        """Uniform Cost Search implementation"""
        heap = [(0, self.current_word, [self.current_word])]
        visited = set()

        while heap:
            cost, word, path = pq.heappop(heap)
            if word == self.target_word:
                return path
            if word in visited:
                continue
            visited.add(word)

            for i in range(len(word)):
                pattern = word[:i] + '_' + word[i+1:]
                for neighbor in self.pattern_groups[pattern]:
                    if neighbor not in visited and neighbor != word and neighbor not in self.forbidden_words:
                        pq.heappush(heap, (cost + 1, neighbor, path + [neighbor]))
        return []

    def search_heuristic_based(self):
        """A* Search implementation"""
        def heuristic(word):
            return sum(c1 != c2 for c1, c2 in zip(word, self.target_word))

        heap = [(heuristic(self.current_word), 0, self.current_word, [self.current_word])]
        visited = set()

        while heap:
            est, cost, word, path = pq.heappop(heap)
            if word == self.target_word:
                return path
            if word in visited:
                continue
            visited.add(word)

            for i in range(len(word)):
                pattern = word[:i] + '_' + word[i+1:]
                for neighbor in self.pattern_groups[pattern]:
                    if neighbor not in visited and neighbor != word and neighbor not in self.forbidden_words:
                        new_cost = cost + 1
                        pq.heappush(heap, (heuristic(neighbor) + new_cost, 
                                      new_cost, neighbor, path + [neighbor]))
        return []

    def end_game(self, victory):
        """Handle game conclusion"""
        if victory:
            title = "Congratulations!"
            message = f"Successful Path:\n{' → '.join(self.word_chain)}"
        else:
            title = "Game Over!"
            optimal_path = self.find_shortest_path()
            message = "Better luck next time!\n"
            message += f"Shortest Path: {' → '.join(optimal_path)}" if optimal_path else "No solution exists"

        messagebox.showinfo(title, message)
        self.configure_game_state()
        self.initialize_opening_interface()

if __name__ == "__main__":
    root = Tk()
    game = WordTransformationGame(root)
    root.mainloop()