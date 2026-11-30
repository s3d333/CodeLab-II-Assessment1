import os
from tkinter import *
from tkinter import messagebox

# resolve studentMarks.txt relative to this script so running from any folder works
base_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(base_dir)

candidates = [
    os.path.join(base_dir, "resources", "studentMarks.txt"),
    os.path.join(base_dir, "Resources", "studentMarks.txt"),
    os.path.join(parent_dir, "Exercise3", "resources", "studentMarks.txt"),
    os.path.join(parent_dir, "resources", "studentMarks.txt"),
    os.path.join(parent_dir, "Resources", "studentMarks.txt"),
]
DATA_FILE = next((p for p in candidates if os.path.exists(p)), candidates[0])


# score, percentage and grade helpers (70/60/50/40 boundaries)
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


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Manager")
        self.root.geometry("1120x680")
        self.root.config(bg="#1e1530")

        # runtime state for loaded records and active sort settings
        self.students = []
        self.sort_choice = "PCT"
        self.sort_desc = True

        # top bar and side navigation
        top_frame = Frame(self.root, bg="#140d24", height=54)
        top_frame.pack(side=TOP, fill=X)
        Label(top_frame, text="Student Manager", bg="#140d24", fg="#d8b4fe", font=("Trebuchet MS", 17, "bold")).pack(side=LEFT, padx=18, pady=12)

        left_frame = Frame(self.root, bg="#291b42", width=240)
        left_frame.pack(side=LEFT, fill=Y)
        Label(left_frame, text="MENU OPTIONS", bg="#291b42", fg="#d8b4fe", font=("Trebuchet MS", 11, "bold")).pack(pady=(16, 8))

        menu_items = [
            ("1. View All Records", lambda: self.show_roster(self.students)),
            ("2. Student Details", lambda: self.show_details_page(self.find_student() or (self.students[0] if self.students else None))),
            ("3. Highest Total Score", lambda: self.show_roster([max(self.students, key=total_score)], "Highest Total Score") if self.students else None),
            ("4. Lowest Total Score", lambda: self.show_roster([min(self.students, key=total_score)], "Lowest Total Score") if self.students else None),
            ("5. Sort Student Records", self.run_sort),
            ("6. Add / Update Student", self.show_form_page),
        ]
        for text, cmd in menu_items:
            Button(left_frame, text=text, width=24, font=("Trebuchet MS", 10, "bold"), bg="#4c2a85", fg="#ffffff", bd=0, pady=6, command=cmd).pack(pady=4, padx=14)

        # main content area
        right_frame = Frame(self.root, bg="#1e1530")
        right_frame.pack(side=RIGHT, fill=BOTH, expand=YES)

        # search and quick action bar
        search_frame = Frame(right_frame, bg="#2e1f4a", padx=12, pady=8)
        search_frame.pack(fill=X, padx=14, pady=(10, 6))
        Label(search_frame, text="Search Name or Code:", bg="#2e1f4a", fg="#f3e8ff", font=("Trebuchet MS", 10, "bold")).pack(side=LEFT, padx=(0, 8))
        self.search_entry = Entry(search_frame, width=22, font=("Trebuchet MS", 10), bg="#faf5ff", fg="#140d24")
        self.search_entry.pack(side=LEFT, padx=(0, 8))
        for txt, bg, fg, cmd in [
            ("View", "#c084fc", "#140d24", self.view_one),
            ("Load to Form", "#6b21a8", "#ffffff", self.load_to_form),
            ("Delete", "#9d174d", "#ffffff", self.delete_student),
        ]:
            Button(search_frame, text=txt, font=("Trebuchet MS", 9, "bold"), bg=bg, fg=fg, bd=0, padx=10, pady=4, command=cmd).pack(side=LEFT, padx=3)

        # dynamic view container
        self.body = Frame(right_frame, bg="#1e1530")
        self.body.pack(fill=BOTH, expand=YES, padx=14, pady=4)

        # bottom stats summary bar
        stats_frame = Frame(right_frame, bg="#261840", padx=14, pady=6)
        stats_frame.pack(fill=X, padx=14, pady=(4, 12))
        self.class_size_lbl = Label(stats_frame, text="Class Size: 0", bg="#261840", fg="#e9d5ff", font=("Trebuchet MS", 10, "bold"))
        self.class_size_lbl.pack(side=LEFT)
        self.avg_pct_lbl = Label(stats_frame, text="Average Percentage: 0.0%", bg="#261840", fg="#d8b4fe", font=("Trebuchet MS", 10, "bold"))
        self.avg_pct_lbl.pack(side=RIGHT)

        # load initial records and open roster view
        self.load_students()
        self.show_roster(self.students)

    # clear current right-panel view before rendering a new one
    def clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

    # refresh class size and average percentage in bottom bar
    def update_stats(self):
        if not self.students:
            self.class_size_lbl.config(text="Class Size: 0")
            self.avg_pct_lbl.config(text="Average Percentage: 0.0%")
            return
        avg = sum(percentage(s) for s in self.students) / len(self.students)
        self.class_size_lbl.config(text=f"Class Size: {len(self.students)}")
        self.avg_pct_lbl.config(text=f"Average Percentage: {avg:.1f}%")

    # load student records from studentMarks.txt (skipping first-line count header)
    def load_students(self):
        self.students.clear()
        with open(DATA_FILE, "r") as f:
            for line in f.readlines()[1:]:
                p = [x.strip() for x in line.split(",")]
                if len(p) == 6:
                    self.students.append({
                        "code": int(p[0]),
                        "name": p[1],
                        "c1": int(p[2]),
                        "c2": int(p[3]),
                        "c3": int(p[4]),
                        "exam": int(p[5]),
                    })
        self.update_stats()

    # rewrite studentMarks.txt with updated count and comma-separated records
    def save_students(self):
        with open(DATA_FILE, "w") as f:
            f.write(f"{len(self.students)}\n")
            for s in self.students:
                f.write(f"{s['code']},{s['name']},{s['c1']},{s['c2']},{s['c3']},{s['exam']}\n")
        self.update_stats()

    # match search box against exact student code or partial name
    def find_student(self):
        q = self.search_entry.get().strip().lower()
        for s in self.students:
            if str(s["code"]) == q or q in s["name"].lower():
                return s
        return None

    # build roster view with optional sort controls
    def show_roster(self, rows, title="Student Roster", show_sort=False):
        self.clear_body()
        roster_frame = Frame(self.body, bg="#f8f4ff", padx=14, pady=10)
        roster_frame.pack(fill=BOTH, expand=YES)

        Label(roster_frame, text=title, bg="#f8f4ff", fg="#1e1530", font=("Segoe UI", 16, "bold")).pack(anchor=W, pady=(0, 8))

        field_btns = {}
        asc_btn = None
        desc_btn = None

        def highlight_sort():
            for field, btn in field_btns.items():
                if self.sort_choice == field:
                    btn.config(bg="#9333ea", fg="#ffffff")
                else:
                    btn.config(bg="#3b1866", fg="#ffffff")

            if not self.sort_desc:
                asc_btn.config(bg="#9333ea", fg="#ffffff")
                desc_btn.config(bg="#6b21a8", fg="#ffffff")
            else:
                asc_btn.config(bg="#6b21a8", fg="#ffffff")
                desc_btn.config(bg="#9333ea", fg="#ffffff")

        def apply_sort(field=None, desc=None):
            if field:
                self.sort_choice = field
            if desc is not None:
                self.sort_desc = desc
            keys = {"CW": cw_total, "EXAM": lambda s: s["exam"], "PCT": percentage}
            ordered = sorted(self.students, key=keys[self.sort_choice], reverse=self.sort_desc)
            self.show_roster(ordered, "Sort Student Records", show_sort=True)

        if show_sort:
            sort_bar = Frame(roster_frame, bg="#f8f4ff")
            sort_bar.pack(fill=X, pady=(0, 8))
            Label(sort_bar, text="Sort By:", bg="#f8f4ff", fg="#1e1530", font=("Segoe UI", 9, "bold")).pack(side=LEFT, padx=(0, 6))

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
                    command=lambda f=field: apply_sort(field=f),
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
                command=lambda: apply_sort(desc=False),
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
                command=lambda: apply_sort(desc=True),
            )
            desc_btn.pack(side=LEFT, padx=(3, 3))
            highlight_sort()

        col_hdr = Frame(roster_frame, bg="#3b1866", padx=12, pady=7)
        col_hdr.pack(fill=X)
        for col_title, w in [("CODE", 8), ("NAME", 22), ("CW", 12), ("EXAM", 12), ("PCT", 11), ("GRADE", 8)]:
            Label(col_hdr, text=col_title, width=w, anchor=W, bg="#3b1866", fg="#f3e8ff", font=("Segoe UI", 9, "bold")).pack(side=LEFT)

        roster_box = Frame(roster_frame, bg="#f8f4ff")
        roster_box.pack(fill=BOTH, expand=YES)

        def draw_rows():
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

        draw_rows()

    # sort records by chosen metric and open the sorted roster view
    def run_sort(self):
        keys = {"CW": cw_total, "EXAM": lambda s: s["exam"], "PCT": percentage}
        ordered = sorted(self.students, key=keys[self.sort_choice], reverse=self.sort_desc)
        self.show_roster(ordered, "Sort Student Records", show_sort=True)

    # show single student breakdown with a clear name heading
    def show_details_page(self, s):
        self.clear_body()
        details_frame = Frame(self.body, bg="#f8f4ff", padx=20, pady=16)
        details_frame.pack(fill=BOTH, expand=YES)

        details_hdr = Frame(details_frame, bg="#ede4ff", padx=16, pady=12)
        details_hdr.pack(fill=X, pady=(0, 14))

        Label(
            details_hdr,
            text="STUDENT DETAILS",
            bg="#ede4ff",
            fg="#6b21a8",
            font=("Trebuchet MS", 10, "bold"),
            anchor=W,
        ).pack(fill=X)

        details_name_lbl = Label(
            details_hdr,
            text="",
            bg="#ede4ff",
            fg="#1e1530",
            font=("Segoe UI", 18, "bold"),
            anchor=W,
        )
        details_name_lbl.pack(fill=X, pady=(2, 2))

        details_meta_lbl = Label(
            details_hdr,
            text="",
            bg="#ede4ff",
            fg="#3b1866",
            font=("Segoe UI", 10, "bold"),
            anchor=W,
        )
        details_meta_lbl.pack(fill=X)

        details_body_lbl = Label(
            details_frame,
            text="",
            justify=LEFT,
            anchor=NW,
            bg="#f8f4ff",
            fg="#1e1530",
            font=("Segoe UI", 11),
        )
        details_body_lbl.pack(fill=BOTH, expand=YES, padx=4, pady=4)

        if not s:
            details_name_lbl.config(text="No Student Selected")
            details_meta_lbl.config(text="Search a name or code above, or pick an option from the menu.")
            return

        p = percentage(s)
        grade = grade_letter(p)
        details_name_lbl.config(text=f"Name: {s['name']}")
        details_meta_lbl.config(text=f"Student Code: {s['code']}   |   Grade: {grade}")
        details_body_lbl.config(text=(
            f"Coursework 1 (/20): {s['c1']}\n"
            f"Coursework 2 (/20): {s['c2']}\n"
            f"Coursework 3 (/20): {s['c3']}\n"
            f"Coursework Total: {cw_total(s)} / 60\n\n"
            f"Exam Score: {s['exam']} / 100\n"
            f"Overall Total: {total_score(s)} / 160\n"
            f"Percentage: {p:.1f}%"
        ))

    # build add / update form page with inline validation and save handlers
    def show_form_page(self, prefill=None):
        self.clear_body()
        form_frame = Frame(self.body, bg="#2e1f4a", padx=18, pady=16)
        form_frame.pack(fill=BOTH, expand=YES)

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

        def clear_fields():
            for e in form_entries:
                e.delete(0, END)

        if prefill:
            vals = [str(prefill["code"]), prefill["name"], str(prefill["exam"]), str(prefill["c1"]), str(prefill["c2"]), str(prefill["c3"])]
            for e, v in zip(form_entries, vals):
                e.insert(0, v)

        def read_fields():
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

        def save_new():
            rec = read_fields()
            if not rec:
                return
            for s in self.students:
                if s["code"] == rec["code"]:
                    messagebox.showerror("Error", "Code already exists.")
                    return
            self.students.append(rec)
            self.save_students()
            clear_fields()
            self.show_roster(self.students)
            messagebox.showinfo("Saved", "Student added.")

        def save_update():
            rec = read_fields()
            if not rec:
                return
            for i, s in enumerate(self.students):
                if s["code"] == rec["code"]:
                    self.students[i] = rec
                    self.save_students()
                    clear_fields()
                    self.show_roster(self.students)
                    messagebox.showinfo("Updated", "Student updated.")
                    return
            messagebox.showinfo("Not Found", "Code not found.")

        btn_row = Frame(form_frame, bg="#2e1f4a")
        btn_row.grid(row=3, column=0, columnspan=6, sticky=W, pady=(14, 0))
        for txt, bg, cmd in [("Add Student", "#7e22ce", save_new), ("Update Student", "#581c87", save_update), ("Clear Fields", "#4c3a69", clear_fields)]:
            Button(btn_row, text=txt, font=("Trebuchet MS", 9, "bold"), bg=bg, fg="#ffffff", bd=0, padx=14, pady=6, command=cmd).pack(side=LEFT, padx=(0, 8))

    # load searched student into form fields and open form view
    def load_to_form(self):
        if not self.search_entry.get().strip():
            messagebox.showwarning("Warning", "Enter a name or code.")
            return
        s = self.find_student()
        if not s:
            messagebox.showinfo("Not Found", "Student not found.")
            return
        self.show_form_page(prefill=s)

    # remove searched student after confirmation and save changes
    def delete_student(self):
        if not self.search_entry.get().strip():
            messagebox.showwarning("Warning", "Enter a name or code.")
            return
        s = self.find_student()
        if not s:
            messagebox.showinfo("Not Found", "Student not found.")
            return
        if messagebox.askyesno("Delete", f"Delete {s['name']}?"):
            self.students.remove(s)
            self.save_students()
            self.show_roster(self.students)

    # look up searched student and open their details page
    def view_one(self):
        if not self.search_entry.get().strip():
            messagebox.showwarning("Warning", "Enter a name or code.")
            return
        s = self.find_student()
        if not s:
            messagebox.showinfo("Not Found", "Student not found.")
            return
        self.show_details_page(s)


if __name__ == "__main__":
    root = Tk()
    App(root)
    root.mainloop()