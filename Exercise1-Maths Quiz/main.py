from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import json, os, random

# set up pygame audio if available so missing audio still runs the app
try:
    import pygame
    pygame.mixer.init()
    audio_on = True
except:
    audio_on = False

# create main window with starting size and allow resizing
root = Tk()
root.title("Maths Quiz")
root.geometry("900x550")
root.minsize(640, 360)
root.resizable(1, 1)

# build resource paths relative to this script
here = os.path.dirname(os.path.abspath(__file__))
res_dir = os.path.join(here, "Resources")
img_dir = os.path.join(res_dir, "Images")
snd_dir = os.path.join(res_dir, "Audio")
best_path = os.path.join(res_dir, "best_score.json")

# set custom window icon from Resources when present
try:
    root.iconbitmap(os.path.join(res_dir, "app_icon.ico"))
except:
    pass

# colour palette
PURPLE = "#A98AEF"
LIGHT_PURPLE = "#D8C8FF"
DARK_PURPLE = "#38245E"
DARK = "#211735"
WHITE = "#FFFFFF"
GREY = "#777777"
PALE_PURPLE = "#F1EAFE"


# read best score from json file in Resources
def load_best():
    try:
        with open(best_path, "r") as f:
            data = json.load(f)
            return int(data["best_score"])
    except:
        return 0


# save best score to json file in Resources
def save_best(val):
    try:
        os.makedirs(res_dir, exist_ok=True)
        with open(best_path, "w") as f:
            json.dump({"best_score": val}, f)
    except:
        pass


# load raw images and create initial scaled photoimages
bg1_raw = Image.open(os.path.join(img_dir, "background.png"))
main_bg = ImageTk.PhotoImage(bg1_raw.resize((900, 550)))

bg2_raw = Image.open(os.path.join(img_dir, "quiz_background.png"))
quiz_bg = ImageTk.PhotoImage(bg2_raw.resize((900, 550)))

fs_img = ImageTk.PhotoImage(Image.open(os.path.join(img_dir, "logofullscreen_2.png")).resize((20, 20)))

# load sound effects and looping background music if audio is active
ok_snd = None
bad_snd = None
bgm_playing = False
if audio_on:
    try:
        ok_snd = pygame.mixer.Sound(os.path.join(snd_dir, "correct.wav"))
        ok_snd.set_volume(0.7)
    except:
        pass
    try:
        bad_snd = pygame.mixer.Sound(os.path.join(snd_dir, "wrong.wav"))
        bad_snd.set_volume(0.7)
    except:
        pass
    try:
        pygame.mixer.music.load(os.path.join(snd_dir, "background_music.mp3"))
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        bgm_playing = True
    except:
        pass

# quiz state variables
diff = ""
ans = 0
tries = 0
score = 0
best_score = load_best()
q = 0
first_ok = 0
is_fullscreen = False
placed_widgets = []
last_size = (0, 0)


# save widget base coords so layout_all can scale it later
def place_widget(widget, x, y, w, h):
    placed_widgets.append((widget, x, y, w, h))
    widget.place(x=x, y=y, width=w, height=h)


# keep all volume sliders matched when one changes
def change_vol(v):
    val = int(float(v))
    if audio_on and bgm_playing:
        pygame.mixer.music.set_volume(val / 100)
    for sl in vol_sliders:
        if sl.get() != val:
            sl.set(val)


# fill progress bar based on question index out of 10
def update_bar(w, h):
    progress_bar.delete("all")
    progress_bar.create_rectangle(0, 0, w, h, fill=LIGHT_PURPLE, outline="")
    progress_bar.create_rectangle(0, 0, w * q / 10, h, fill=PURPLE, outline="")


# resize backgrounds for all pages together
def update_backgrounds(w, h):
    global main_bg, quiz_bg
    main_bg = ImageTk.PhotoImage(bg1_raw.resize((w, h)))
    quiz_bg = ImageTk.PhotoImage(bg2_raw.resize((w, h)))
    m_bg.config(image=main_bg)
    h_bg.config(image=quiz_bg)
    q_bg.config(image=quiz_bg)
    r_bg.config(image=quiz_bg)


# scale pages, backgrounds, widgets, fonts, progress bar and bottom-right controls
def layout_all(w, h):
    if w < 50 or h < 50:
        return
    sx = w / 900
    sy = h / 550
    sf = min(sx, sy)

    update_backgrounds(w, h)

    for f in pages:
        f.config(width=w, height=h)
    for b in bgs:
        b.place(x=0, y=0, width=w, height=h)

    for widget, bx, by, bw, bh in placed_widgets:
        widget.place(
            x=int(bx * sx),
            y=int(by * sy),
            width=max(1, int(bw * sx)),
            height=max(1, int(bh * sy))
        )

    info_head.config(font=("Nunito", max(8, int(10 * sf)), "bold"))
    info_txt.config(
        font=("Nunito", max(8, int(9 * sf))),
        wraplength=max(60, int(150 * sx)),
        justify=CENTER
    )

    q_text_lbl.place(relx=0.5, rely=0.5, anchor=CENTER)

    bw = max(1, int(610 * sx))
    bh = max(4, int(12 * sy))
    progress_bar.config(width=bw, height=bh)
    update_bar(bw, bh)

    for vl, sl, fb in bottom_bar:
        fb.place(relx=1.0, rely=1.0, x=-12, y=-12, width=36, height=30, anchor="se")
        sl.place(relx=1.0, rely=1.0, x=-58, y=-10, width=110, height=34, anchor="se")
        vl.place(relx=1.0, rely=1.0, x=-58, y=-46, width=110, height=16, anchor="se")


# update backgrounds and layout when the main window size changes
def on_resize(event):
    global last_size
    if event.widget is not root:
        return
    new_size = (event.width, event.height)
    if new_size == last_size or event.width < 50 or event.height < 50:
        return
    last_size = new_size
    layout_all(event.width, event.height)


# flip fullscreen mode and redraw backgrounds/layout
def toggle_fullscreen():
    global is_fullscreen, last_size
    is_fullscreen = not is_fullscreen
    root.attributes("-fullscreen", is_fullscreen)
    root.update_idletasks()
    if is_fullscreen:
        w = max(50, root.winfo_screenwidth())
        h = max(50, root.winfo_screenheight())
    else:
        root.geometry("900x550")
        w, h = 900, 550
    last_size = (w, h)
    layout_all(w, h)


# F11 toggles fullscreen, Escape exits if active
def handle_keypress(event):
    if event.keysym == "F11":
        toggle_fullscreen()
    elif event.keysym == "Escape" and is_fullscreen:
        toggle_fullscreen()


root.bind("<Key>", handle_keypress)
root.bind("<Configure>", on_resize)


# bring chosen page frame to the front
def show_page(p):
    p.tkraise()


# ask before closing the app
def quit_app():
    if messagebox.askyesno("Exit Maths Quiz", "Are you sure you want to exit?"):
        root.destroy()


# clear quiz progress and return to menu
def reset_menu():
    global diff, score, q, tries, first_ok
    diff = ""
    score = 0
    q = 0
    tries = 0
    first_ok = 0
    b_easy.config(text="CONFIRM", bg=WHITE)
    b_mod.config(text="CONFIRM", bg=WHITE)
    b_adv.config(text="CONFIRM", bg=WHITE)
    sample_lbl.config(text="")
    show_page(page1)


# ask before leaving an active quiz to go back
def back_confirm():
    if messagebox.askyesno("Return to Menu", "Are you sure you want to return to the main menu?"):
        reset_menu()


# mark selected difficulty and show sample problem
def pick_diff(choice):
    global diff
    diff = choice
    b_easy.config(text="CONFIRM", bg=WHITE)
    b_mod.config(text="CONFIRM", bg=WHITE)
    b_adv.config(text="CONFIRM", bg=WHITE)
    if choice == "Easy":
        b_easy.config(text="SELECTED", bg=LIGHT_PURPLE)
        sample_lbl.config(text="EASY\nAddition and subtraction\n\n8 + 5 = ?\nAnswer: 13")
    elif choice == "Moderate":
        b_mod.config(text="SELECTED", bg=LIGHT_PURPLE)
        sample_lbl.config(text="MODERATE\nMultiplication and division\n\n48 ÷ 6 + 12 = ?\nAnswer: 20")
    else:
        b_adv.config(text="SELECTED", bg=LIGHT_PURPLE)
        sample_lbl.config(text="ADVANCED\nMulti-step BODMAS questions\n\n2400 ÷ 12 × 3 = ?\nAnswer: 600")


# number range per difficulty level
def rand_num(d):
    if d == "Easy":
        return random.randint(1, 9)
    elif d == "Moderate":
        return random.randint(10, 99)
    else:
        return random.randint(1000, 9999)


# operator set per difficulty level
def rand_op(d):
    if d == "Easy":
        return random.choice(["+", "-"])
    elif d == "Moderate":
        return random.choice(["+", "-", "*", "/"])
    else:
        return "mixed"


# generate question and reset controls for the round
def new_q():
    global ans, tries
    tries = 0
    a = rand_num(diff)
    b = rand_num(diff)
    op = rand_op(diff)

    if op == "+":
        ans = a + b
        txt = f"{a} + {b} = ?"
    elif op == "-":
        # swap so subtraction doesn't give a negative answer
        if b > a:
            a, b = b, a
        ans = a - b
        txt = f"{a} - {b} = ?"
    elif op == "*":
        ans = a * b
        txt = f"{a} × {b} = ?"
    elif op == "/":
        d = random.randint(2, 9)
        quo = rand_num(diff)
        ans = quo
        txt = f"{quo * d} ÷ {d} = ?"
    else:
        m = random.randint(2, 9)
        d = random.randint(2, 9)
        ans = a * m
        txt = f"{a} × {m * d} ÷ {d} = ?"

    # refresh question text, counters, score and prompt labels for the new question
    q_text_lbl.config(text=txt)
    q_header_lbl.config(text=f"QUESTION {q} / 10")
    diff_lbl.config(text=f"{diff.upper()} LEVEL")
    progress_lbl.config(text=f"{(q - 1) * 10}% COMPLETE")
    completed_lbl.config(text=f"QUESTIONS\nCOMPLETED\n{q - 1} / 10")
    score_lbl.config(text=f"SCORE\n{score} / 100")
    attempt_lbl.config(text="ATTEMPT 1 OF 2")
    feedback_lbl.config(text="You have two chances. Good luck!", fg=GREY)

    ans_entry.config(state="normal")
    ans_entry.delete(0, END)
    ans_entry.focus()
    submit_btn.config(state="normal")
    next_btn.config(state="disabled")

    cur_w = max(50, root.winfo_width())
    cur_h = max(50, root.winfo_height())
    update_bar(max(1, int(610 * (cur_w / 900))), max(4, int(12 * (cur_h / 550))))


# start quiz from question 1 if a difficulty was picked
def start_game():
    global score, q, tries, first_ok
    if diff == "":
        messagebox.showwarning("Choose Difficulty", "Please confirm a difficulty first.")
        return
    score = 0
    q = 1
    tries = 0
    first_ok = 0
    new_q()
    show_page(page3)


# go to next question or finish on results page after 10
def next_q():
    global q
    q = q + 1
    if q > 10:
        make_results()
        show_page(page4)
    else:
        new_q()


# check answer with up to 2 tries (10 pts first try, 5 pts second)
def submit_ans(event=None):
    global tries, score, first_ok
    if tries >= 2:
        return

    try:
        guess = int(ans_entry.get())
    except ValueError:
        feedback_lbl.config(text="Please enter a whole number.", fg="red")
        return

    tries = tries + 1
    attempt_lbl.config(text=f"ATTEMPT {tries} OF 2")

    if guess == ans:
        if audio_on and ok_snd:
            ok_snd.play()
        if tries == 1:
            pts = 10
            first_ok = first_ok + 1
        else:
            pts = 5
        score = score + pts
        feedback_lbl.config(text=f"Correct! You earned {pts} points.", fg="green")
        score_lbl.config(text=f"SCORE\n{score} / 100")
        ans_entry.config(state="disabled")
        submit_btn.config(state="disabled")
        next_btn.config(state="normal")
    elif tries == 1:
        if audio_on and bad_snd:
            bad_snd.play()
        feedback_lbl.config(text="Not quite! Try one more time.", fg="red")
        ans_entry.delete(0, END)
        ans_entry.focus()
    else:
        if audio_on and bad_snd:
            bad_snd.play()
        feedback_lbl.config(text=f"Incorrect! Answer: {ans}", fg="red")
        ans_entry.config(state="disabled")
        submit_btn.config(state="disabled")
        next_btn.config(state="normal")


# set letter grade, update best score and fill results labels
def make_results():
    global best_score
    if score > best_score:
        best_score = score
        save_best(best_score)

    if score >= 90:
        g = "A+"
    elif score >= 80:
        g = "A"
    elif score >= 70:
        g = "B"
    elif score >= 60:
        g = "C"
    elif score >= 50:
        g = "D"
    else:
        g = "F"

    r_score.config(text=f"{score} / 100")
    r_grade.config(text=f"GRADE: {g}")
    r_first.config(text=f"Correct on first attempt: {first_ok} / 10")
    r_diff.config(text=f"Difficulty: {diff}")
    r_best.config(text=f"Best Score: {best_score} / 100")


# reset stats and play again on the same difficulty
def replay():
    global score, q, tries, first_ok
    score = 0
    q = 1
    tries = 0
    first_ok = 0
    new_q()
    show_page(page3)


# add volume slider and fullscreen button to a page
def make_footer(parent):
    vl = Label(parent, text="Volume", bg=PURPLE, fg=DARK, font=("Arial", 8))
    sl = Scale(parent, from_=0, to=100, orient=HORIZONTAL, command=change_vol)
    sl.set(50)
    fb = Button(parent, image=fs_img, command=toggle_fullscreen, bg=PURPLE, activebackground=LIGHT_PURPLE, relief="flat")
    vol_sliders.append(sl)
    bottom_bar.append((vl, sl, fb))


pages = []
bgs = []
vol_sliders = []
bottom_bar = []

# page 1 - main menu and difficulty selection
page1 = Frame(root, width=900, height=550)
page1.place(x=0, y=0)
m_bg = Label(page1, image=main_bg, bd=0)
pages.append(page1)
bgs.append(m_bg)

welcome_lbl = Label(page1, text="WELCOME TO", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 17, "bold"), anchor="w")
title_lbl = Label(page1, text="MATHS QUIZ", bg=WHITE, fg=DARK, font=("Nunito", 35, "bold"), anchor="w")
line_div = Frame(page1, bg=PURPLE)
sub_lbl = Label(page1, text="Choose your difficulty below and get ready!", bg=WHITE, fg=DARK, font=("Nunito", 11), anchor="w")
start_btn = Button(page1, text="START QUIZ", command=start_game, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
help_btn = Button(page1, text="HOW TO PLAY", command=lambda: show_page(page2), bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
exit_btn = Button(page1, text="EXIT", command=quit_app, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
info_head = Label(page1, text="QUIZ INFORMATION", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 10, "bold"))
info_txt = Label(
    page1,
    text="10 QUESTIONS\nChoose a difficulty.\nYou get two attempts.\nEarn points for correct answers.",
    bg=WHITE, fg=DARK, font=("Nunito", 9), justify=CENTER, wraplength=150
)
b_easy = Button(page1, text="CONFIRM", command=lambda: pick_diff("Easy"), bg=WHITE, fg=DARK_PURPLE, activebackground=LIGHT_PURPLE, font=("Nunito", 8, "bold"), relief="flat")
b_mod = Button(page1, text="CONFIRM", command=lambda: pick_diff("Moderate"), bg=WHITE, fg=DARK_PURPLE, activebackground=LIGHT_PURPLE, font=("Nunito", 8, "bold"), relief="flat")
b_adv = Button(page1, text="CONFIRM", command=lambda: pick_diff("Advanced"), bg=WHITE, fg=DARK_PURPLE, activebackground=LIGHT_PURPLE, font=("Nunito", 8, "bold"), relief="flat")
sample_lbl = Label(page1, text="", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 12, "bold"), justify=CENTER)

place_widget(welcome_lbl, 45, 85, 400, 35)
place_widget(title_lbl, 45, 115, 500, 65)
place_widget(line_div, 48, 183, 230, 5)
place_widget(sub_lbl, 45, 235, 430, 30)
place_widget(start_btn, 45, 290, 160, 42)
place_widget(help_btn, 220, 290, 160, 42)
place_widget(exit_btn, 395, 290, 100, 42)
place_widget(info_head, 714, 65, 165, 35)
place_widget(info_txt, 714, 105, 165, 180)
place_widget(b_easy, 115, 439, 160, 20)
place_widget(b_mod, 293, 439, 160, 20)
place_widget(b_adv, 471, 439, 160, 20)
place_widget(sample_lbl, 650, 345, 240, 130)
make_footer(page1)

# page 2 - how to play instructions
page2 = Frame(root, width=900, height=550)
page2.place(x=0, y=0)
h_bg = Label(page2, image=quiz_bg, bd=0)
pages.append(page2)
bgs.append(h_bg)

h_title = Label(page2, text="HOW TO PLAY", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 25, "bold"), anchor="w")
h_body = Label(
    page2,
    text=(
        "1. Choose Easy, Moderate or Advanced.\n"
        "2. Press START QUIZ.\n"
        "3. Answer all 10 questions.\n"
        "4. You get two attempts for each question.\n"
        "5. A correct first answer earns 10 points.\n"
        "6. A correct second answer earns 5 points.\n"
        "7. Try to get the highest score possible!"
    ),
    bg=WHITE, fg=DARK, font=("Nunito", 12), justify=LEFT, anchor="nw"
)
h_side = Label(page2, text="QUIZ MENU", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 10, "bold"))
h_back = Button(page2, text="BACK TO MENU", command=lambda: show_page(page1), bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")

place_widget(h_title, 45, 65, 450, 50)
place_widget(h_body, 50, 130, 560, 260)
place_widget(h_side, 718, 65, 165, 30)
place_widget(h_back, 730, 265, 140, 32)
make_footer(page2)

# page 3 - active quiz screen
page3 = Frame(root, width=900, height=550)
page3.place(x=0, y=0)
q_bg = Label(page3, image=quiz_bg, bd=0)
pages.append(page3)
bgs.append(q_bg)

q_header_lbl = Label(page3, text="QUESTION 1 / 10", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 14, "bold"), anchor="w")
diff_lbl = Label(page3, text="EASY LEVEL", bg=WHITE, fg=GREY, font=("Nunito", 11, "bold"))
progress_lbl = Label(page3, text="0% COMPLETE", bg=WHITE, fg=GREY, font=("Nunito", 9, "bold"), anchor="w")
progress_bar = Canvas(page3, width=610, height=12, bg=WHITE, highlightthickness=0)
question_box = Frame(page3, bg=PALE_PURPLE)
q_text_lbl = Label(question_box, text="", bg=PALE_PURPLE, fg=DARK, font=("Nunito", 25, "bold"))
prompt_lbl = Label(page3, text="ENTER YOUR ANSWER:", bg=WHITE, fg=DARK, font=("Nunito", 10, "bold"), anchor="w")
ans_entry = Entry(page3, font=("Nunito", 15), justify=CENTER)
ans_entry.bind("<Return>", submit_ans)
attempt_lbl = Label(page3, text="ATTEMPT 1 OF 2", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 9, "bold"), anchor="w")
feedback_lbl = Label(page3, text="You have two chances. Good luck!", bg=WHITE, fg=GREY, font=("Nunito", 9), anchor="w")
submit_btn = Button(page3, text="SUBMIT ANSWER", command=submit_ans, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
next_btn = Button(page3, text="NEXT QUESTION", command=next_q, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat", state="disabled")
sidebar_title_lbl = Label(page3, text="QUIZ MENU", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 15, "bold"))
score_lbl = Label(page3, text="SCORE\n0 / 100", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 10, "bold"))
completed_lbl = Label(page3, text="QUESTIONS\nCOMPLETED\n0 / 10", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 8, "bold"))
menu_btn = Button(page3, text="BACK TO MENU", command=back_confirm, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")

place_widget(q_header_lbl, 50, 88, 250, 35)
place_widget(diff_lbl, 475, 88, 190, 35)
place_widget(progress_lbl, 50, 125, 150, 20)
place_widget(progress_bar, 50, 148, 610, 12)
place_widget(question_box, 55, 180, 610, 95)
place_widget(prompt_lbl, 55, 295, 170, 32)
place_widget(ans_entry, 225, 295, 150, 32)
place_widget(attempt_lbl, 55, 335, 200, 25)
place_widget(feedback_lbl, 55, 360, 420, 25)
place_widget(submit_btn, 495, 292, 150, 35)
place_widget(next_btn, 495, 335, 150, 32)
place_widget(sidebar_title_lbl, 725, 55, 140, 25)
place_widget(score_lbl, 725, 95, 140, 48)
place_widget(completed_lbl, 725, 150, 140, 60)
place_widget(menu_btn, 735, 235, 120, 28)
make_footer(page3)

# page 4 - final score and grade screen
page4 = Frame(root, width=900, height=550)
page4.place(x=0, y=0)
r_bg = Label(page4, image=quiz_bg, bd=0)
pages.append(page4)
bgs.append(r_bg)

r_title = Label(page4, text="QUIZ COMPLETED!", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 25, "bold"), anchor="w")
r_sub = Label(page4, text="YOUR FINAL SCORE", bg=WHITE, fg=GREY, font=("Nunito", 12, "bold"), anchor="w")
r_score = Label(page4, text="0 / 100", bg=WHITE, fg=DARK, font=("Nunito", 32, "bold"), anchor="w")
r_grade = Label(page4, text="GRADE: F", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 20, "bold"), anchor="w")
r_first = Label(page4, text="Correct on first attempt: 0 / 10", bg=WHITE, fg=DARK, font=("Nunito", 12), anchor="w")
r_diff = Label(page4, text="Difficulty: ", bg=WHITE, fg=DARK, font=("Nunito", 11), anchor="w")
r_best = Label(page4, text=f"Best Score: {best_score} / 100", bg=WHITE, fg=DARK_PURPLE, font=("Nunito", 11, "bold"), anchor="w")
again_btn = Button(page4, text="PLAY AGAIN", command=replay, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
r_menu_btn = Button(page4, text="MAIN MENU", command=reset_menu, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
r_exit_btn = Button(page4, text="EXIT", command=quit_app, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")

place_widget(r_title, 45, 65, 500, 50)
place_widget(r_sub, 45, 135, 250, 28)
place_widget(r_score, 45, 168, 300, 52)
place_widget(r_grade, 370, 168, 220, 45)
place_widget(r_first, 45, 232, 400, 30)
place_widget(r_diff, 45, 264, 300, 28)
place_widget(r_best, 45, 294, 300, 28)
place_widget(again_btn, 45, 338, 150, 40)
place_widget(r_menu_btn, 210, 338, 150, 40)
place_widget(r_exit_btn, 375, 338, 100, 40)
make_footer(page4)

# lay out initial widgets, open main menu, and start event loop
layout_all(900, 550)
show_page(page1)
root.mainloop()