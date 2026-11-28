from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import os
import random

base_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(base_dir)

root = Tk()
root.title("Alexa Tell Me a Joke")
root.geometry("800x500")
root.minsize(640, 400)
root.resizable(True, True)

JOKE_BG = "#1a2233"
BOTTOM_BG = "#0c1321"
root.config(bg=JOKE_BG)


def find_file(filename, extra_paths=None):
    candidates = [
        os.path.join(base_dir, filename),
        os.path.join(base_dir, "resources", filename),
        os.path.join(base_dir, "Resources", filename),
        os.path.join(parent_dir, "resources", filename),
        os.path.join(parent_dir, "Resources", filename),
    ]
    if extra_paths:
        candidates.extend(extra_paths)

    for path in candidates:
        if os.path.exists(path):
            return path
    return None


icon_path = find_file("joke.png")
if icon_path:
    try:
        icon_img = ImageTk.PhotoImage(Image.open(icon_path))
        root.iconphoto(False, icon_img)
    except Exception:
        pass

bg_open = None
bg_img = None
bg_path = find_file("alexa_background_v4_clean.png")
if bg_path:
    try:
        bg_open = Image.open(bg_path)
        bg_img = ImageTk.PhotoImage(bg_open.resize((800, 500)))
    except Exception:
        bg_open = None

bg_label = Label(root, bg=JOKE_BG, bd=0)
if bg_img:
    bg_label.config(image=bg_img)
bg_label.place(x=0, y=0, width=800, height=500)

joke_list = []
prev_idx = -1
setup_txt = ""
punch_txt = ""
told_count = 0
rating_unlocked = False
already_rated = False
awaiting_punch = False
star_sum = 0
num_ratings = 0
anim_timer = None


def read_jokes_file():
    filepath = find_file("randomJokes.txt")
    if not filepath:
        messagebox.showerror("Error", "randomJokes.txt not found in script or resources folder!")
        return

    try:
        with open(filepath, "r", encoding="utf-8") as file_obj:
            for raw_line in file_obj:
                if "?" in raw_line:
                    q_part, a_part = raw_line.strip().split("?", 1)
                    if q_part.strip() and a_part.strip():
                        joke_list.append((q_part.strip() + "?", a_part.strip()))
    except Exception as err:
        messagebox.showerror("Error", f"Could not read randomJokes.txt:\n{err}")


def animate_label(widget, msg, txt_col, pos=0):
    global anim_timer
    if pos == 0:
        if anim_timer:
            root.after_cancel(anim_timer)
        widget.config(text="", fg=txt_col)

    if pos <= len(msg):
        widget.config(text=msg[:pos])
        anim_timer = root.after(25, animate_label, widget, msg, txt_col, pos + 1)
    else:
        anim_timer = None


def format_rating_status(label_prefix):
    if num_ratings == 0:
        return label_prefix
    average = star_sum / num_ratings
    return f"{label_prefix}  |  Avg: {average:.1f} ({num_ratings})"


def pick_random_joke():
    global prev_idx, setup_txt, punch_txt, told_count, rating_unlocked, already_rated, awaiting_punch
    if not joke_list:
        messagebox.showwarning("Warning", "No jokes found.")
        return

    chosen = random.randint(0, len(joke_list) - 1)
    while len(joke_list) > 1 and chosen == prev_idx:
        chosen = random.randint(0, len(joke_list) - 1)

    prev_idx = chosen
    setup_txt, punch_txt = joke_list[chosen]
    rating_unlocked = False
    already_rated = False
    awaiting_punch = True

    action_btn.config(text="Show Punchline", bg="#2e8b57", activebackground="#38a169")
    punch_lbl.config(text="Your punchline will appear here...", fg="#8b9dc3")
    animate_label(setup_lbl, setup_txt, "#ffffff")

    told_count += 1
    jokes_counter.config(text=f"Jokes told: {told_count}")

    for s_btn in star_buttons:
        s_btn.config(text="☆", fg="#6c7a99", state=DISABLED, cursor="arrow")
    rating_status.config(text=format_rating_status("Show punchline to rate"))


def show_punch():
    global rating_unlocked, awaiting_punch, anim_timer
    if not punch_txt:
        messagebox.showinfo("Alexa", "Click 'Alexa tell me a Joke' first!")
        return

    if anim_timer:
        root.after_cancel(anim_timer)
        anim_timer = None

    setup_lbl.config(text=setup_txt, fg="#ffffff")
    animate_label(punch_lbl, punch_txt, "#ffffff")
    rating_unlocked = True
    awaiting_punch = False
    action_btn.config(text="Alexa tell me a Joke", bg="#5368d5", activebackground="#687ce3")

    if not already_rated:
        for s_btn in star_buttons:
            s_btn.config(fg="#d4af37", state=NORMAL, cursor="hand2")
        rating_status.config(text=format_rating_status("Not rated yet"))


def on_primary_btn():
    if not joke_list:
        messagebox.showwarning("Warning", "No jokes found.")
        return
    if awaiting_punch:
        show_punch()
    else:
        pick_random_joke()


def submit_star(val):
    global star_sum, num_ratings, already_rated
    if not rating_unlocked or already_rated:
        return

    for idx, s_btn in enumerate(star_buttons):
        s_btn.config(
            text="★" if idx < val else "☆",
            fg="#ffd700" if idx < val else "#d4af37",
            state=DISABLED,
            cursor="arrow"
        )

    already_rated = True
    star_sum += val
    num_ratings += 1
    rating_status.config(text=format_rating_status(f"Rated {val}/5 (locked)"))


def confirm_exit():
    if messagebox.askyesno("Quit", "Are you sure you want to quit?"):
        if anim_timer:
            root.after_cancel(anim_timer)
        root.destroy()


def handle_key(ev):
    key_name = ev.keysym.lower()
    if key_name == "return":
        on_primary_btn()
    elif key_name == "n":
        pick_random_joke()
    elif key_name == "p":
        show_punch()
    elif key_name in ("1", "2", "3", "4", "5"):
        submit_star(int(key_name))
    elif key_name == "q":
        confirm_exit()


# UI controls
setup_lbl = Label(root, text="Press the button and I will tell you a joke!", bg=JOKE_BG, fg="#ffffff", font=("Segoe UI", 15, "bold"), wraplength=580)
punch_lbl = Label(root, text="Your punchline will appear here...", bg=JOKE_BG, fg="#8b9dc3", font=("Segoe UI", 12), wraplength=580)

action_btn = Button(root, text="Alexa tell me a Joke", bg="#5368d5", fg="#ffffff", activebackground="#687ce3", activeforeground="#ffffff", font=("Segoe UI", 10, "bold"), bd=0, command=on_primary_btn)
skip_btn = Button(root, text="Next Joke", bg="#5368d5", fg="#ffffff", activebackground="#687ce3", activeforeground="#ffffff", font=("Segoe UI", 10, "bold"), bd=0, command=pick_random_joke)

rate_header = Label(root, text="Rate this joke", bg=BOTTOM_BG, fg="#7e9ef2", font=("Segoe UI", 10, "bold"))
rating_status = Label(root, text="Show punchline to rate", bg=BOTTOM_BG, fg="#8b9dc3", font=("Segoe UI", 9))

star_buttons = [
    Button(
        root, text="☆", bg="#313f5e", fg="#6c7a99", disabledforeground="#6c7a99",
        activebackground="#3e4f75", activeforeground="#ffd700", font=("Arial", 13),
        bd=0, state=DISABLED, command=lambda score=i + 1: submit_star(score)
    )
    for i in range(5)
]

exit_btn = Button(root, text="Quit", bg="#8c3b42", fg="#ffffff", activebackground="#a64951", activeforeground="#ffffff", font=("Segoe UI", 10, "bold"), bd=0, command=confirm_exit)

jokes_counter = Label(root, text="Jokes told: 0", bg=BOTTOM_BG, fg="#7e9ef2", font=("Segoe UI", 9, "bold"))
help_bar = Label(root, text="Enter=joke/punch  P=punchline  N=next  1-5=rate  Q=quit", bg=BOTTOM_BG, fg="#8b9dc3", font=("Segoe UI", 9))


def place_controls(w, h):
    sx, sy = w / 800, h / 500
    setup_lbl.place(x=105 * sx, y=144 * sy, width=590 * sx, height=64 * sy)
    setup_lbl.config(wraplength=max(180, int(580 * sx)))

    punch_lbl.place(x=105 * sx, y=214 * sy, width=590 * sx, height=36 * sy)
    punch_lbl.config(wraplength=max(180, int(580 * sx)))

    action_btn.place(x=82 * sx, y=288 * sy, width=315 * sx, height=38 * sy)
    skip_btn.place(x=415 * sx, y=288 * sy, width=303 * sx, height=38 * sy)

    rate_header.place(x=82 * sx, y=348 * sy, width=112 * sx, height=24 * sy)
    for i, s_btn in enumerate(star_buttons):
        s_btn.place(x=(200 + i * 46) * sx, y=342 * sy, width=38 * sx, height=35 * sy)
    rating_status.place(x=200 * sx, y=381 * sy, width=285 * sx, height=20 * sy)

    exit_btn.place(x=497 * sx, y=342 * sy, width=221 * sx, height=35 * sy)
    jokes_counter.place(x=92 * sx, y=412 * sy, width=110 * sx, height=28 * sy)
    help_bar.place(x=305 * sx, y=416 * sy, width=420 * sx, height=20 * sy)


def on_resize(event):
    global bg_img
    if event.widget is not root or event.width < 50 or event.height < 50:
        return
    bg_label.place(x=0, y=0, width=event.width, height=event.height)
    if bg_open is not None:
        bg_img = ImageTk.PhotoImage(bg_open.resize((event.width, event.height)))
        bg_label.config(image=bg_img)
    place_controls(event.width, event.height)


place_controls(800, 500)
root.bind("<Configure>", on_resize)
root.bind("<Key>", handle_key)
root.protocol("WM_DELETE_WINDOW", confirm_exit)

read_jokes_file()
if not joke_list:
    action_btn.config(state=DISABLED)
    skip_btn.config(state=DISABLED)
    setup_lbl.config(text="No jokes available.")

root.mainloop()