from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import os, random

try:
    import pygame
    pygame.mixer.init()
    audio_on = True
except:
    audio_on = False

root = Tk()
root.title("Maths Quiz")
root.geometry("900x550")
root.resizable(0, 0)

here = os.path.dirname(os.path.abspath(__file__))
img_dir = os.path.join(here, "Resources", "Images")
snd_dir = os.path.join(here, "Resources", "Audio")

try:
    root.iconbitmap(os.path.join(here, "app_icon.ico"))
except:
    pass

# colors
PURPLE = "#A98AEF"
LIGHT_PURPLE = "#D8C8FF"
DARK_PURPLE = "#38245E"
DARK = "#211735"
WHITE = "#FFFFFF"
GREY = "#777777"
PALE_PURPLE = "#F1EAFE"

bg1_raw = Image.open(os.path.join(img_dir, "background.png"))
main_bg = ImageTk.PhotoImage(bg1_raw.resize((900, 550)))

bg2_raw = Image.open(os.path.join(img_dir, "quiz_background.png"))
quiz_bg = ImageTk.PhotoImage(bg2_raw.resize((900, 550)))

fs_img = ImageTk.PhotoImage(Image.open(os.path.join(img_dir, "logofullscreen_2.png")).resize((20, 20)))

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

diff = ""
ans = 0
tries = 0
score = 0
q = 0
first_ok = 0
fullscreen = False
placed_widgets = []
last_win_size = (900, 550)


def place_widget(widget, x, y, w, h):
    placed_widgets.append((widget, x, y, w, h))
    widget.place(x=x, y=y, width=w, height=h)


def change_vol(v):
    val = int(float(v))
    if audio_on and bgm_playing:
        pygame.mixer.music.set_volume(val / 100)
    for sl in vol_sliders:
        if sl.get() != val:
            sl.set(val)


def update_bar(w, h):
    progress_bar.delete("all")
    progress_bar.create_rectangle(0, 0, w, h, fill=LIGHT_PURPLE, outline="")
    progress_bar.create_rectangle(0, 0, w * q / 10, h, fill=PURPLE, outline="")


def layout_all(w, h):
    sx = w / 900
    sy = h / 550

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

    q_text_lbl.place(relx=0.5, rely=0.5, anchor=CENTER)

    bw = max(1, int(610 * sx))
    bh = max(4, int(12 * sy))
    progress_bar.config(width=bw, height=bh)
    update_bar(bw, bh)

    bw2, bh2 = int(36 * sx), int(30 * sy)
    sw, sh = int(110 * sx), max(28, int(36 * sy))
    vh = int(16 * sy)
    fx = w - bw2 - int(12 * sx)
    fy = h - bh2 - int(12 * sy)
    sx2 = fx - sw - int(10 * sx)
    sy2 = h - sh - int(10 * sy)
    vy = sy2 - vh - int(2 * sy)

    for vl, sl, fb in bottom_bar:
        vl.place(x=sx2, y=vy, width=sw, height=vh)
        sl.place(x=sx2, y=sy2, width=sw, height=sh)
        fb.place(x=fx, y=fy, width=bw2, height=bh2)


def on_window_resize(event):
    global last_win_size, main_bg, quiz_bg
    if event.widget is not root:
        return
    new_size = (event.width, event.height)
    if new_size == last_win_size or event.width < 50 or event.height < 50:
        return
    last_win_size = new_size
    main_bg = ImageTk.PhotoImage(bg1_raw.resize((event.width, event.height)))
    quiz_bg = ImageTk.PhotoImage(bg2_raw.resize((event.width, event.height)))
    m_bg.config(image=main_bg)
    h_bg.config(image=quiz_bg)
    q_bg.config(image=quiz_bg)
    r_bg.config(image=quiz_bg)
    layout_all(event.width, event.height)


def go_full():
    global fullscreen, main_bg, quiz_bg
    fullscreen = not fullscreen
    if fullscreen:
        root.resizable(1, 1)
        root.attributes("-fullscreen", True)
        root.update_idletasks()
        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
    else:
        root.attributes("-fullscreen", False)
        root.geometry("900x550")
        root.resizable(0, 0)
        w, h = 900, 550

    main_bg = ImageTk.PhotoImage(bg1_raw.resize((w, h)))
    quiz_bg = ImageTk.PhotoImage(bg2_raw.resize((w, h)))
    m_bg.config(image=main_bg)
    h_bg.config(image=quiz_bg)
    q_bg.config(image=quiz_bg)
    r_bg.config(image=quiz_bg)
    layout_all(w, h)


def show_page(p):
    p.tkraise()


def quit_app():
    if messagebox.askyesno("Exit Maths Quiz", "Are you sure you want to exit?"):
        root.destroy()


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


def back_confirm():
    if messagebox.askyesno("Return to Menu", "Are you sure you want to return to the main menu?"):
        reset_menu()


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


def rand_num(d):
    if d == "Easy":
        return random.randint(1, 9)
    elif d == "Moderate":
        return random.randint(10, 99)
    else:
        return random.randint(1000, 9999)


def rand_op(d):
    if d == "Easy":
        return random.choice(["+", "-"])
    elif d == "Moderate":
        return random.choice(["+", "-", "*", "/"])
    else:
        return "mixed"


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

    if fullscreen:
        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
        update_bar(max(1, int(610 * (w / 900))), max(4, int(12 * (h / 550))))
    else:
        update_bar(610, 12)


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


def next_q():
    global q
    q = q + 1
    if q > 10:
        make_results()
        show_page(page4)
    else:
        new_q()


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


def make_results():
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


def replay():
    global score, q, tries, first_ok
    score = 0
    q = 1
    tries = 0
    first_ok = 0
    new_q()
    show_page(page3)


def make_footer(parent):
    vl = Label(parent, text="Volume", bg=PURPLE, fg=DARK, font=("Arial", 8))
    sl = Scale(parent, from_=0, to=100, orient=HORIZONTAL, command=change_vol)
    sl.set(50)
    fb = Button(parent, image=fs_img, command=go_full, bg=PURPLE, activebackground=LIGHT_PURPLE, relief="flat")
    vol_sliders.append(sl)
    bottom_bar.append((vl, sl, fb))


pages = []
bgs = []
vol_sliders = []
bottom_bar = []

# page 1 - menu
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
info_txt = Label(page1, text="10 QUESTIONS\n\nChoose a difficulty.\n\nYou get two attempts.\n\nEarn points for correct answers.", bg=WHITE, fg=DARK, font=("Nunito", 9))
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
place_widget(info_txt, 714, 105, 165, 190)
place_widget(b_easy, 115, 439, 160, 20)
place_widget(b_mod, 293, 439, 160, 20)
place_widget(b_adv, 471, 439, 160, 20)
place_widget(sample_lbl, 650, 345, 240, 130)
make_footer(page1)

# page 2 - help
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

# page 3 - quiz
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

# page 4 - results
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
again_btn = Button(page4, text="PLAY AGAIN", command=replay, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
r_menu_btn = Button(page4, text="MAIN MENU", command=reset_menu, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")
r_exit_btn = Button(page4, text="EXIT", command=quit_app, bg=PURPLE, fg=DARK, activebackground=LIGHT_PURPLE, font=("Nunito", 10, "bold"), relief="flat")

place_widget(r_title, 45, 65, 500, 50)
place_widget(r_sub, 45, 140, 250, 30)
place_widget(r_score, 45, 175, 300, 55)
place_widget(r_grade, 370, 175, 220, 45)
place_widget(r_first, 45, 245, 400, 35)
place_widget(r_diff, 45, 280, 300, 30)
place_widget(again_btn, 45, 335, 150, 40)
place_widget(r_menu_btn, 210, 335, 150, 40)
place_widget(r_exit_btn, 375, 335, 100, 40)
make_footer(page4)

root.bind("<Configure>", on_window_resize)
layout_all(900, 550)
show_page(page1)
root.mainloop()