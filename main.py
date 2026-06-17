import tkinter as tk
import random
import time
import os

# ==================================
# AUTOMATIC PATH HANDLING
# ==================================
# Fixed **file** to __file__
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BACKGROUND_PATH = os.path.join(BASE_DIR, "back.png")
BORDER_PATH = os.path.join(BASE_DIR, "bord.png")

# ==================================
# SETTINGS
# ==================================
WIDTH = 1000
HEIGHT = 700
GAME_TIME = 30

score = 0
shots = 0
start_time = time.time()
game_active = True
retry_button = None  # Explicitly defined globality

# ==================================
# WINDOW SETUP
# ==================================
root = tk.Tk()
root.title("AIMZOT")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)

# ==================================
# LOAD IMAGES
# ==================================
try:
    background_img = tk.PhotoImage(file=BACKGROUND_PATH)
    border_img = tk.PhotoImage(file=BORDER_PATH)
except tk.TclError as e:
    print(f"Error loading images: {e}")
    root.destroy()
    exit()

# ==================================
# TOP BAR
# ==================================
top_frame = tk.Frame(root)
top_frame.pack(pady=5)

score_label = tk.Label(top_frame, text="Score: 0", font=("Arial", 14, "bold"))
score_label.pack(side="left", padx=20)

timer_label = tk.Label(top_frame, text=f"Time: {GAME_TIME}", font=("Arial", 14, "bold"))
timer_label.pack(side="left", padx=20)

accuracy_label = tk.Label(top_frame, text="Accuracy: 0%", font=("Arial", 14, "bold"))
accuracy_label.pack(side="left", padx=20)

# ==================================
# CANVAS
# ==================================
canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT - 100,
    highlightthickness=0
)
canvas.pack()

def draw_scene():
    canvas.delete("background")

    canvas.create_image(
        0,
        0,
        image=background_img,
        anchor="nw",
        tags="background"
    )

    canvas.create_image(
        WIDTH // 2,
        (HEIGHT - 100) // 2,
        image=border_img,
        tags="background"
    )

def spawn_target():
    if not game_active:
        return

    canvas.delete("target")

    x = random.randint(50, WIDTH - 150)
    y = random.randint(50, HEIGHT - 250)

    # Base target circle
    canvas.create_oval(
        x, y,
        x + 80, y + 80,
        fill="red",
        outline="black",
        width=2,
        tags="target"
    )

    # Middle target circle
    canvas.create_oval(
        x + 15, y + 15,
        x + 65, y + 65,
        fill="white",
        outline="black",
        tags="target"
    )

    # Bullseye
    canvas.create_oval(
        x + 30, y + 30,
        x + 50, y + 50,
        fill="red",
        outline="black",
        tags="target"
    )

    canvas.tag_bind("target", "<Button-1>", hit_target)

def hit_target(event):
    global score, shots

    if not game_active:
        return

    score += 1
    shots += 1

    score_label.config(text=f"Score: {score}")

    accuracy = (score / shots) * 100
    accuracy_label.config(text=f"Accuracy: {accuracy:.1f}%")

    spawn_target()

def mouse_click(event):
    global shots

    if not game_active:
        return

    item = canvas.find_withtag("current")

    if item:
        tags = canvas.gettags(item[0])
        # If user clicks the target, hit_target handles it. Don't register a miss.
        if "target" in tags:
            return

    shots += 1
    accuracy = (score / shots) * 100 if shots > 0 else 0
    accuracy_label.config(text=f"Accuracy: {accuracy:.1f}%")

def game_over():
    global game_active, retry_button

    game_active = False
    canvas.delete("target")

    accuracy = (score / shots) * 100 if shots > 0 else 0

    canvas.create_rectangle(
        WIDTH // 2 - 200,
        100,
        WIDTH // 2 + 200,
        500,
        fill="#000000",
        outline="black",
        width=2
    )

    canvas.create_text(
        WIDTH // 2,
        150,
        text="AIMZOT",
        fill="#ff4444",
        font=("Arial", 36, "bold")
    )

    canvas.create_text(
        WIDTH // 2,
        220,
        text="GAME OVER",
        fill="white",
        font=("Arial", 24, "bold")
    )

    canvas.create_text(
        WIDTH // 2,
        300,
        text=f"Final Score: {score}",
        fill="white",
        font=("Arial", 20)
    )

    canvas.create_text(
        WIDTH // 2,
        350,
        text=f"Accuracy: {accuracy:.1f}%",
        fill="white",
        font=("Arial", 20)
    )

    retry_button = tk.Button(
        root,
        text="RETRY",
        font=("Arial", 16, "bold"),
        bg="#ff4444",
        fg="white",
        padx=20,
        pady=10,
        command=restart_game
    )

    canvas.create_window(
        WIDTH // 2,
        430,
        window=retry_button
    )

def restart_game():
    global score, shots, start_time, game_active, retry_button

    score = 0
    shots = 0
    start_time = time.time()
    game_active = True

    score_label.config(text="Score: 0")
    accuracy_label.config(text="Accuracy: 0%")
    timer_label.config(text=f"Time: {GAME_TIME}")

    if retry_button:
        try:
            retry_button.destroy()
        except Exception:
            pass

    canvas.delete("all")

    draw_scene()
    spawn_target()
    update_timer()

def update_timer():
    remaining = GAME_TIME - int(time.time() - start_time)

    if remaining > 0 and game_active:
        timer_label.config(text=f"Time: {remaining}")
        root.after(1000, update_timer)
    elif game_active:
        timer_label.config(text="Time: 0")
        game_over()

# ==================================
# START GAME
# ==================================
draw_scene()
canvas.bind("<Button-1>", mouse_click)
spawn_target()
update_timer()

root.mainloop()