from tkinter import *
from tkinter import messagebox

data_file = "Exercise3/resources/studentMarks.txt"

root = Tk()
root.title("Student Manager")
root.geometry("1120x680")
root.config(bg="#1e1530")

students = []
sort_choice = "PCT"
sort_desc = True


def cw_total(s):
    return s["c1"] + s["c2"] + s["c3"]


def total_score(s):
    return cw_total(s) + s["exam"]


def percentage(s):
    return (total_score(s) / 160) * 100


def grade_letter(pct):
    if pct >= 70:
        return "A"
    elif pct >= 60:
        return "B"
    elif pct >= 50:
        return "C"
    elif pct >= 40:
        return "D"
    else:
        return "F"


def update_stats():
    if not students:
        class_size_lbl.config(text="Class Size: 0")
        avg_pct_lbl.config(text="Average Percentage: 0.0%")
        return
    avg = sum(percentage(s) for s in students) / len(students)
    class_size_lbl.config(text=f"Class Size: {len(students)}")
    avg_pct_lbl.config(text=f"Average Percentage: {avg:.1f}%")


def load_students():
    students.clear()
    with open(data_file, "r") as f:
        for line in f.readlines()[1:]:
            p = [x.strip() for x in line.split(",")]
            if len(p) == 6:
                students.append({
                    "code": int(p[0]),
                    "name": p[1],
                    "c1": int(p[2]),
                    "c2": int(p[3]),
                    "c3": int(p[4]),
                    "exam": int(p[5]),
                })
    update_stats()


def save_students():
    with open(data_file, "w") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            f.write(f"{s['code']},{s['name']},{s['c1']},{s['c2']},{s['c3']},{s['exam']}\n")
    update_stats()


def hide_pages():
    for page in (roster_frame, details_frame, form_frame):
        page.pack_forget()
    sort_bar.pack_forget()


def show_roster(rows, title="Student Roster", show_sort=False):
    hide_pages()
    roster_title.config(text=title)
    roster_frame.pack(fill=BOTH, expand=YES, padx=14, pady=4)
    if show_sort:
        sort_bar.pack(fill=X, pady=(0, 8), before=roster_box)
        update_sort_buttons()

    for w in roster_box.winfo_children():
        w.destroy()

    for i, s in enumerate(rows):
        bg = "#f8f4ff" if i % 2 == 0 else "#ede4ff"
        p = percentage(s)
        row = Frame(roster_box, bg=bg, padx=12, pady=7)
        row.pack(fill=X)
        vals = [
            (str(s["code"]), 8, "#6b5b85"),
            (s["name"], 22, "#1e1530"),
            (f"{cw_total(s)}/60", 12, "#1e1530"),
            (f"{s['exam']}/100", 12, "#1e1530"),
            (f"{p:.1f}%", 11, "#9333ea"),
            (grade_letter(p), 8, "#3b1866"),
        ]
        for txt, w, col in vals:
            Label(row, text=txt, width=w, anchor=W, bg=bg, fg=col, font=("Segoe UI", 10, "bold")).pack(side=LEFT)


def find_student():
    q = search_entry.get().strip().lower()
    for s in students:
        if str(s["code"]) == q or q in s["name"].lower():
            return s
    return None


def show_details_page(s):
    hide_pages()
    details_frame.pack(fill=BOTH, expand=YES, padx=14, pady=4)
    if not s:
        details_lbl.config(text="No student found.")
        return
    p = percentage(s)
    details_lbl.config(text=(
        f"Student Details\n\n"
        f"Name: {s['name']}\n"
        f"Code: {s['code']}   |   Grade: {grade_letter(p)}\n"
        f"Coursework Marks: {s['c1']}, {s['c2']}, {s['c3']}  (Total: {cw_total(s)}/60)\n"
        f"Exam Score: {s['exam']}/100\n"
        f"Overall Total: {total_score(s)}/160   |   Percentage: {p:.1f}%"
    ))


def update_sort_buttons():
    for field, btn in field_btns.items():
        if sort_choice == field:
            btn.config(bg="#9333ea", fg="#ffffff")
        else:
            btn.config(bg="#3b1866", fg="#ffffff")

    if not sort_desc:
        asc_btn.config(bg="#9333ea", fg="#ffffff")
        desc_btn.config(bg="#6b21a8", fg="#ffffff")
    else:
        asc_btn.config(bg="#6b21a8", fg="#ffffff")
        desc_btn.config(bg="#9333ea", fg="#ffffff")


def run_sort():
    keys = {"CW": cw_total, "EXAM": lambda s: s["exam"], "PCT": percentage}
    ordered = sorted(students, key=keys[sort_choice], reverse=sort_desc)
    show_roster(ordered, "Sort Student Records", show_sort=True)


def set_sort(field=None, desc=None):
    global sort_choice, sort_desc
    if field:
        sort_choice = field
    if desc is not None:
        sort_desc = desc
    run_sort()


def clear_form():
    for e in form_entries:
        e.delete(0, END)


def load_to_form():
    if not search_entry.get().strip():
        messagebox.showwarning("Warning", "Enter a name or code.")
        return
    s = find_student()
    if not s:
        messagebox.showinfo("Not Found", "Student not found.")
        return
    clear_form()
    vals = [str(s["code"]), s["name"], str(s["exam"]), str(s["c1"]), str(s["c2"]), str(s["c3"])]
    for e, v in zip(form_entries, vals):
        e.insert(0, v)
    hide_pages()
    form_frame.pack(fill=BOTH, expand=YES, padx=14, pady=4)


def read_form():
    try:
        code = int(form_entries[0].get().strip())
        name = form_entries[1].get().strip()
        exam = int(form_entries[2].get().strip())
        c1 = int(form_entries[3].get().strip())
        c2 = int(form_entries[4].get().strip())
        c3 = int(form_entries[5].get().strip())
    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers for code and marks.")
        return None
    if not name or not (1000 <= code <= 9999):
        messagebox.showerror("Error", "Name is required and code must be 1000-9999.")
        return None
    if not (0 <= c1 <= 20 and 0 <= c2 <= 20 and 0 <= c3 <= 20 and 0 <= exam <= 100):
        messagebox.showerror("Error", "Coursework must be 0-20 and exam must be 0-100.")
        return None
    return {"code": code, "name": name, "c1": c1, "c2": c2, "c3": c3, "exam": exam}


def add_student():
    rec = read_form()
    if not rec:
        return
    for s in students:
        if s["code"] == rec["code"]:
            messagebox.showerror("Error", "Code already exists.")
            return
    students.append(rec)
    save_students()
    clear_form()
    show_roster(students)
    messagebox.showinfo("Saved", "Student added.")


def update_student():
    rec = read_form()
    if not rec:
        return
    for i, s in enumerate(students):
        if s["code"] == rec["code"]:
            students[i] = rec
            save_students()
            clear_form()
            show_roster(students)
            messagebox.showinfo("Updated", "Student updated.")
            return
    messagebox.showinfo("Not Found", "Code not found.")


def delete_student():
    if not search_entry.get().strip():
        messagebox.showwarning("Warning", "Enter a name or code.")
        return
    s = find_student()
    if not s:
        messagebox.showinfo("Not Found", "Student not found.")
        return
    if messagebox.askyesno("Delete", f"Delete {s['name']}?"):
        students.remove(s)
        save_students()
        show_roster(students)


def view_one():
    if not search_entry.get().strip():
        messagebox.showwarning("Warning", "Enter a name or code.")
        return
    s = find_student()
    if not s:
        messagebox.showinfo("Not Found", "Student not found.")
        return
    show_details_page(s)


top_frame = Frame(root, bg="#140d24", height=54)
top_frame.pack(side=TOP, fill=X)
Label(top_frame, text="Student Manager", bg="#140d24", fg="#d8b4fe", font=("Trebuchet MS", 17, "bold")).pack(side=LEFT, padx=18, pady=12)

left_frame = Frame(root, bg="#291b42", width=240)
left_frame.pack(side=LEFT, fill=Y)
Label(left_frame, text="MENU OPTIONS", bg="#291b42", fg="#d8b4fe", font=("Trebuchet MS", 11, "bold")).pack(pady=(16, 8))

menu_items = [
    ("1. View All Records", lambda: show_roster(students)),
    ("2. Student Details", lambda: show_details_page(find_student() or (students[0] if students else None))),
    ("3. Highest Total Score", lambda: show_roster([max(students, key=total_score)], "Highest Total Score") if students else None),
    ("4. Lowest Total Score", lambda: show_roster([min(students, key=total_score)], "Lowest Total Score") if students else None),
    ("5. Sort Student Records", run_sort),
    ("6. Add / Update Student", lambda: (hide_pages(), form_frame.pack(fill=BOTH, expand=YES, padx=14, pady=4))),
]
for text, cmd in menu_items:
    Button(left_frame, text=text, width=24, font=("Trebuchet MS", 10, "bold"), bg="#4c2a85", fg="#ffffff", bd=0, pady=6, command=cmd).pack(pady=4, padx=14)

right_frame = Frame(root, bg="#1e1530")
right_frame.pack(side=RIGHT, fill=BOTH, expand=YES)

search_frame = Frame(right_frame, bg="#2e1f4a", padx=12, pady=8)
search_frame.pack(fill=X, padx=14, pady=(10, 6))
Label(search_frame, text="Search Name or Code:", bg="#2e1f4a", fg="#f3e8ff", font=("Trebuchet MS", 10, "bold")).pack(side=LEFT, padx=(0, 8))
search_entry = Entry(search_frame, width=22, font=("Trebuchet MS", 10), bg="#faf5ff", fg="#140d24")
search_entry.pack(side=LEFT, padx=(0, 8))
for txt, bg, fg, cmd in [
    ("View", "#c084fc", "#140d24", view_one),
    ("Load to Form", "#6b21a8", "#ffffff", load_to_form),
    ("Delete", "#9d174d", "#ffffff", delete_student),
]:
    Button(search_frame, text=txt, font=("Trebuchet MS", 9, "bold"), bg=bg, fg=fg, bd=0, padx=10, pady=4, command=cmd).pack(side=LEFT, padx=3)

roster_frame = Frame(right_frame, bg="#f8f4ff", padx=14, pady=10)
roster_title = Label(roster_frame, text="Student Roster", bg="#f8f4ff", fg="#1e1530", font=("Segoe UI", 16, "bold"))
roster_title.pack(anchor=W, pady=(0, 8))

sort_bar = Frame(roster_frame, bg="#f8f4ff")
Label(sort_bar, text="Sort By:", bg="#f8f4ff", fg="#1e1530", font=("Segoe UI", 9, "bold")).pack(side=LEFT, padx=(0, 6))

field_btns = {}
for field, pad_l in [("CW", 3), ("EXAM", 3), ("PCT", 3)]:
    b = Button(
        sort_bar,
        text=field,
        bg="#3b1866",
        fg="#ffffff",
        bd=0,
        padx=10,
        pady=4,
        font=("Segoe UI", 9, "bold"),
        command=lambda f=field: set_sort(field=f),
    )
    b.pack(side=LEFT, padx=(pad_l, 3))
    field_btns[field] = b

asc_btn = Button(
    sort_bar,
    text="Ascending",
    bg="#6b21a8",
    fg="#ffffff",
    bd=0,
    padx=10,
    pady=4,
    font=("Segoe UI", 9, "bold"),
    command=lambda: set_sort(desc=False),
)
asc_btn.pack(side=LEFT, padx=(10, 3))

desc_btn = Button(
    sort_bar,
    text="Descending",
    bg="#9333ea",
    fg="#ffffff",
    bd=0,
    padx=10,
    pady=4,
    font=("Segoe UI", 9, "bold"),
    command=lambda: set_sort(desc=True),
)
desc_btn.pack(side=LEFT, padx=(3, 3))

col_hdr = Frame(roster_frame, bg="#3b1866", padx=12, pady=7)
col_hdr.pack(fill=X)
for title, w in [("CODE", 8), ("NAME", 22), ("CW", 12), ("EXAM", 12), ("PCT", 11), ("GRADE", 8)]:
    Label(col_hdr, text=title, width=w, anchor=W, bg="#3b1866", fg="#f3e8ff", font=("Segoe UI", 9, "bold")).pack(side=LEFT)

roster_box = Frame(roster_frame, bg="#f8f4ff")
roster_box.pack(fill=BOTH, expand=YES)

details_frame = Frame(right_frame, bg="#f8f4ff", padx=14, pady=10)
details_lbl = Label(details_frame, text="", justify=LEFT, anchor=NW, bg="#f8f4ff", fg="#1e1530", font=("Segoe UI", 11))
details_lbl.pack(fill=BOTH, expand=YES, padx=20, pady=14)

form_frame = Frame(right_frame, bg="#2e1f4a", padx=18, pady=16)
Label(form_frame, text="Add / Update Student Details", bg="#2e1f4a", fg="#d8b4fe", font=("Trebuchet MS", 12, "bold")).grid(row=0, column=0, columnspan=6, sticky=W, pady=(0, 12))

form_entries = []
fields = [
    ("Code (1000-9999):", 1, 0, 10),
    ("Name:", 1, 2, 20),
    ("Exam (/100):", 1, 4, 10),
    ("CW 1 (/20):", 2, 0, 10),
    ("CW 2 (/20):", 2, 2, 10),
    ("CW 3 (/20):", 2, 4, 10),
]
for lbl_txt, r, c, w in fields:
    Label(form_frame, text=lbl_txt, bg="#2e1f4a", fg="#f3e8ff", font=("Trebuchet MS", 10)).grid(row=r, column=c, sticky=W, padx=(0, 6), pady=6)
    e = Entry(form_frame, width=w, font=("Trebuchet MS", 10), bg="#faf5ff", fg="#140d24")
    e.grid(row=r, column=c + 1, sticky=W, padx=(0, 16), pady=6)
    form_entries.append(e)

btn_row = Frame(form_frame, bg="#2e1f4a")
btn_row.grid(row=3, column=0, columnspan=6, sticky=W, pady=(14, 0))
for txt, bg, cmd in [("Add Student", "#7e22ce", add_student), ("Update Student", "#581c87", update_student), ("Clear Fields", "#4c3a69", clear_form)]:
    Button(btn_row, text=txt, font=("Trebuchet MS", 9, "bold"), bg=bg, fg="#ffffff", bd=0, padx=14, pady=6, command=cmd).pack(side=LEFT, padx=(0, 8))

stats_frame = Frame(right_frame, bg="#261840", padx=14, pady=6)
stats_frame.pack(fill=X, padx=14, pady=(4, 12))
class_size_lbl = Label(stats_frame, text="Class Size: 0", bg="#261840", fg="#e9d5ff", font=("Trebuchet MS", 10, "bold"))
class_size_lbl.pack(side=LEFT)
avg_pct_lbl = Label(stats_frame, text="Average Percentage: 0.0%", bg="#261840", fg="#d8b4fe", font=("Trebuchet MS", 10, "bold"))
avg_pct_lbl.pack(side=RIGHT)

load_students()
show_roster(students)
root.mainloop()