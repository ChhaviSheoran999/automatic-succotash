import tkinter as tk
from tkinter import messagebox
import random
import json

# ----------------- Load Words with Hints -----------------
def load_words():
    """
    Load words and hints from words.txt with format:
        word : hint
    If the file is missing or no valid entries found, return a default dict.
    """
    words_with_hints = {}
    try:
        with open("words.txt", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Accept both "word:hint" and "word : hint"
                if ":" in line:
                    parts = line.split(":", 1)
                    word = parts[0].strip().lower()
                    hint = parts[1].strip()
                    if word:
                        words_with_hints[word] = hint
                else:
                    continue
    except FileNotFoundError:
        words_with_hints = {}

    # If file had no valid entries, use safe defaults
    if not words_with_hints:
        words_with_hints = {
            "python": "a programming language",
            "robot": "a machine that can move and act",
            "light": "something that helps you see",
            "table": "furniture used to keep things",
            "apple": "a red or green fruit",
            "house": "a place to live",
            "crown": "something worn by a king",
            "sound": "something you hear",
            "plane": "used to fly in the sky",
            "thulium": "a rare chemical element",
        }

    return words_with_hints

# Load words into variable
WORDS_WITH_HINTS = load_words()

# ----------------- Leaderboard -----------------
leaderboard = {}

def save_leaderboard():
    try:
        with open("leaderboard.json", "w") as f:
            json.dump(leaderboard, f)
    except:
        pass

def load_leaderboard():
    global leaderboard
    try:
        with open("leaderboard.json", "r") as f:
            leaderboard = json.load(f)
    except:
        leaderboard = {}

def update_leaderboard(player, score):
    if player:
        leaderboard[player] = leaderboard.get(player, 0) + score
        save_leaderboard()

load_leaderboard()

# ----------------- GUI -----------------
root = tk.Tk()
root.title("Hangman Game")
root.geometry("950x700")

def add_background(widget):
    widget.config(bg="#f5f5f5")

# ----------------- Game -----------------
def start_game(player_name):
    for w in root.winfo_children():
        w.destroy()
    add_background(root)

    word = random.choice(list(WORDS_WITH_HINTS.keys()))
    hint = WORDS_WITH_HINTS[word]
    guessed, wrong = set(), set()
    attempts = 7
    display_word = tk.StringVar(value=" ".join("_" for _ in word))

    # Back Button
    back_btn = tk.Button(root, text="←", font=("Arial", 20, "bold"),
                         command=main_menu, bg="#f5f5f5", bd=0,
                         fg="black", activeforeground="red")
    back_btn.place(x=10, y=10)

    # Canvas
    canvas = tk.Canvas(root, width=260, height=300, bg="#eef6ff", highlightthickness=0)
    canvas.pack(pady=20)

    def draw_hangman(stage):
        canvas.delete("all")
        canvas.create_line(30, 280, 230, 280, width=5)
        canvas.create_line(60, 280, 60, 30, width=5)
        canvas.create_line(60, 30, 160, 30, width=5)
        canvas.create_line(160, 30, 160, 60, width=5)
        if stage > 0: canvas.create_oval(135, 60, 185, 110, width=3)
        if stage > 1: canvas.create_line(160, 110, 160, 180, width=3)
        if stage > 2: canvas.create_line(160, 130, 130, 160, width=3)
        if stage > 3: canvas.create_line(160, 130, 190, 160, width=3)
        if stage > 4: canvas.create_line(160, 180, 130, 230, width=3)
        if stage > 5: canvas.create_line(160, 180, 190, 230, width=3)
        if stage > 6: canvas.create_text(160, 260, text="💀", font=("Arial", 32))

    # Labels
    tk.Label(root, textvariable=display_word, font=("Consolas", 36, "bold"), bg="#eef6ff").pack(pady=10)
    attempts_label = tk.Label(root, text=f"Lives: {'❤️'*attempts}", font=("Arial", 20), bg="#eef6ff")
    attempts_label.pack(pady=5)
    wrong_label = tk.Label(root, text="Wrong: ", font=("Arial", 16), bg="#eef6ff", fg="red")
    wrong_label.pack()
    hint_label = tk.Label(root, text=f"Hint: {hint}", font=("Arial", 16, "italic"), bg="#eef6ff", fg="blue")
    hint_label.pack(pady=5)

    # --- Functions ---
    def update_ui():
        display_word.set(" ".join([c if c in guessed else "_" for c in word]))
        attempts_label.config(text=f"Lives: {'❤️'*attempts}")
        wrong_label.config(text="Wrong: " + " ".join(sorted(wrong)))
        draw_hangman(7 - attempts)

    def end_game(won):
        for btn in keyboard_buttons:
            btn.config(state=tk.DISABLED)
        if won:
            points = attempts * 10
            update_leaderboard(player_name, points)
            messagebox.showinfo("You Win!", f"🎉 The word was '{word}'.\nScore gained: {points} points")
        else:
            messagebox.showinfo("Game Over", f"💀 The word was '{word}'.\nScore gained: 0 points")
        main_menu()

    def check_guess(guess, button):
        nonlocal attempts
        button.config(state=tk.DISABLED)
        if guess in word:
            guessed.add(guess)
        else:
            wrong.add(guess)
            attempts -= 1
        update_ui()
        if all(c in guessed for c in word):
            end_game(True)
        elif attempts == 0:
            end_game(False)

    # On-screen keyboard (compact 2-row layout)
    keyboard_frame = tk.Frame(root, bg="#eef6ff")
    keyboard_frame.pack(side="bottom", pady=10)

    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    keyboard_buttons = []

    for i, letter in enumerate(letters):
        btn = tk.Button(
            keyboard_frame,
            text=letter,
            font=("Arial", 14, "bold"),
            width=3,
            height=1,
            bg="white",
            relief="raised"
        )
        btn.grid(row=i // 13, column=i % 13, padx=3, pady=3)
        btn.config(command=lambda l=letter.lower(), b=btn: check_guess(l, b))
        keyboard_buttons.append(btn)

    update_ui()

# ----------------- Menus -----------------
def show_leaderboard():
    for w in root.winfo_children():
        w.destroy()
    add_background(root)
    tk.Label(root, text="Leaderboard", font=("Arial", 28, "bold"), bg="#f5f5f5").pack(pady=20)
    sorted_lb = sorted(leaderboard.items(), key=lambda x: x[1], reverse=True)
    for i, (p, s) in enumerate(sorted_lb, 1):
        tk.Label(root, text=f"{i}. {p} - {s} pts", font=("Arial", 20), bg="#f5f5f5").pack()
    tk.Button(root, text="Back", font=("Arial", 20), command=main_menu).pack(pady=30)

def get_player_info():
    for w in root.winfo_children():
        w.destroy()
    add_background(root)
    tk.Label(root, text="Enter Your Name", font=("Arial", 28, "bold")).pack(pady=30)
    entry = tk.Entry(root, font=("Arial", 22))
    entry.pack(pady=20)
    def proceed():
        name = entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Enter a name first!")
            return
        start_game(name)
    tk.Button(root, text="Start Game", font=("Arial", 20), command=proceed,
              bg="green", fg="white").pack(pady=20)
    tk.Button(root, text="Back", font=("Arial", 20), command=main_menu).pack(pady=10)

def main_menu():
    for w in root.winfo_children():
        w.destroy()
    add_background(root)
    tk.Label(root, text="🎮 Hangman", font=("Arial", 36, "bold"), bg="#f5f5f5").pack(pady=50)
    tk.Button(root, text="Start Game", font=("Arial", 24), command=get_player_info,
              bg="#4CAF50", fg="white", width=15).pack(pady=15)
    tk.Button(root, text="Leaderboard", font=("Arial", 24), command=show_leaderboard,
              bg="#FFD700", fg="black", width=15).pack(pady=15)
    tk.Button(root, text="Quit", font=("Arial", 24), command=root.destroy,
              bg="#DC143C", fg="white", width=15).pack(pady=15)

# ----------------- Run -----------------
main_menu()
root.mainloop()
