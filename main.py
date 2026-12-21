import tkinter as tk
from tkinter import messagebox
from student import Student
from database import Database

root = tk.Tk()
root.title("Student Process Tracker")
root.state('zoomed')
root.resizable(True, True)

BG_COLOR = "#f0f4f8"
NAVY = "#0a2f5c"
RED = "#c0392b"
GREEN = "#27ae60"
BLUE = "#2980b9"
ORANGE = "#e67e22"

root.configure(bg=BG_COLOR)

title_font = ("Arial", 16, "bold")
label_font = ("Arial", 10)
entry_font = ("Arial", 10)
button_font = ("Arial", 10, "bold")
stat_font = ("Arial", 14, "bold")

db = Database()

# ---------- Title Bar (fixed, does not scroll) ----------
title_label = tk.Label(root, text="🇬🇧 Student Process Tracker", bg=NAVY, fg="white", font=title_font, pady=15)
title_label.pack(fill="x")

# ---------- Scrollable Container Setup ----------
main_canvas = tk.Canvas(root, bg=BG_COLOR, highlightthickness=0)
main_canvas.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(root, orient="vertical", command=main_canvas.yview)
scrollbar.pack(side="right", fill="y")

main_canvas.configure(yscrollcommand=scrollbar.set)

scrollable_frame = tk.Frame(main_canvas, bg=BG_COLOR)
canvas_window = main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

def update_scroll_region(event):
    main_canvas.configure(scrollregion=main_canvas.bbox("all"))

scrollable_frame.bind("<Configure>", update_scroll_region)

def resize_canvas_window(event):
    main_canvas.itemconfig(canvas_window, width=event.width)

main_canvas.bind("<Configure>", resize_canvas_window)

def on_mousewheel(event):
    main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

main_canvas.bind_all("<MouseWheel>", on_mousewheel)


# ---------- Stats Bar ----------
stats_frame = tk.Frame(scrollable_frame, bg=BG_COLOR, pady=10)
stats_frame.pack(fill="x")

total_label = tk.Label(stats_frame, text="Total Students: 0", bg="white", fg=NAVY,
                         font=stat_font, relief="solid", bd=1, width=20, pady=10)
total_label.pack(side="left", padx=10)

stage_summary_label = tk.Label(stats_frame, text="Stages: -", bg="white", fg=NAVY,
                                 font=("Arial", 10), relief="solid", bd=1, pady=10, anchor="w", padx=10)
stage_summary_label.pack(side="left", padx=10, expand=True, fill="x")


# ---------- Input Fields ----------
tk.Label(scrollable_frame, text="Name:", bg=BG_COLOR, font=label_font).pack()
name_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
name_entry.pack()

tk.Label(scrollable_frame, text="Phone:", bg=BG_COLOR, font=label_font).pack()
phone_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
phone_entry.pack()

tk.Label(scrollable_frame, text="Email:", bg=BG_COLOR, font=label_font).pack()
email_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
email_entry.pack()

tk.Label(scrollable_frame, text="Course Interested:", bg=BG_COLOR, font=label_font).pack()
course_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
course_entry.pack()

tk.Label(scrollable_frame, text="Country:", bg=BG_COLOR, font=label_font).pack()
country_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
country_entry.pack()

tk.Label(scrollable_frame, text="University:", bg=BG_COLOR, font=label_font).pack()
university_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
university_entry.pack()

tk.Label(scrollable_frame, text="Stage:", bg=BG_COLOR, font=label_font).pack()
stage_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
stage_entry.pack()

tk.Label(scrollable_frame, text="Notes:", bg=BG_COLOR, font=label_font).pack()
notes_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
notes_entry.pack()


# ---------- Stats Update Function ----------
def update_stats():
    students = db.get_all_students()
    total = len(students)
    total_label.config(text=f"Total Students: {total}")

    stage_counts = {}
    for student in students:
        stage = student[7]
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    summary = " | ".join(f"{stage}: {count}" for stage, count in stage_counts.items())
    if summary == "":
        summary = "No students yet"
    stage_summary_label.config(text=summary)


# ---------- Add Student ----------
def add_student():
    name = name_entry.get()
    phone = phone_entry.get()
    email = email_entry.get()
    course = course_entry.get()
    country = country_entry.get()
    university = university_entry.get()
    stage = stage_entry.get()
    notes = notes_entry.get()

    if name == "":
        messagebox.showerror("Error", "Name cannot be empty!")
        return

    new_student = Student(name, phone, email, course, country, university, stage, notes)
    db.add_student(new_student)

    messagebox.showinfo("Success", "Student added successfully!")
    update_stats()

    name_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    course_entry.delete(0, tk.END)
    country_entry.delete(0, tk.END)
    university_entry.delete(0, tk.END)
    stage_entry.delete(0, tk.END)
    notes_entry.delete(0, tk.END)


add_button = tk.Button(scrollable_frame, text="Add Student", command=add_student,
                        bg=GREEN, fg="white", font=button_font)
add_button.pack(pady=4)


# ---------- View Students ----------
output_box = tk.Text(scrollable_frame, height=12, width=70, font=entry_font, bg="white", relief="solid", bd=1)
output_box.pack(pady=10)

def view_students():
    output_box.delete("1.0", tk.END)

    students = db.get_all_students()

    for student in students:
        line = f"ID: {student[0]} | Name: {student[1]} | Phone: {student[2]} | University: {student[6]} | Stage: {student[7]}\n"
        output_box.insert(tk.END, line)


view_button = tk.Button(scrollable_frame, text="View All Students", command=view_students,
                         bg=BLUE, fg="white", font=button_font)
view_button.pack(pady=4)


# ---------- Update / Delete ----------
tk.Label(scrollable_frame, text="Student ID (for Update/Delete):", bg=BG_COLOR, font=label_font).pack()
id_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
id_entry.pack()

tk.Label(scrollable_frame, text="New Stage (for Update):", bg=BG_COLOR, font=label_font).pack()
new_stage_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
new_stage_entry.pack()


def update_stage():
    student_id = id_entry.get()
    new_stage = new_stage_entry.get()

    if student_id == "" or new_stage == "":
        messagebox.showerror("Error", "Student ID and New Stage are required!")
        return

    db.update_stage(student_id, new_stage)
    messagebox.showinfo("Success", "Stage updated successfully!")
    view_students()
    update_stats()


def delete_student():
    student_id = id_entry.get()

    if student_id == "":
        messagebox.showerror("Error", "Student ID is required!")
        return

    db.delete_student(student_id)
    messagebox.showinfo("Success", "Student deleted successfully!")
    view_students()
    update_stats()


update_button = tk.Button(scrollable_frame, text="Update Stage", command=update_stage,
                           bg=ORANGE, fg="white", font=button_font)
update_button.pack(pady=4)

delete_button = tk.Button(scrollable_frame, text="Delete Student", command=delete_student,
                           bg=RED, fg="white", font=button_font)
delete_button.pack(pady=4)


# ---------- Search ----------
tk.Label(scrollable_frame, text="Search by Name:", bg=BG_COLOR, font=label_font).pack()
search_entry = tk.Entry(scrollable_frame, width=40, font=entry_font)
search_entry.pack()


def search_student():
    name = search_entry.get()
    output_box.delete("1.0", tk.END)

    results = db.search_student(name)

    if len(results) == 0:
        output_box.insert(tk.END, "No matching students found.\n")
    else:
        for student in results:
            line = f"ID: {student[0]} | Name: {student[1]} | Phone: {student[2]} | University: {student[6]} | Stage: {student[7]}\n"
            output_box.insert(tk.END, line)


search_button = tk.Button(scrollable_frame, text="Search Student", command=search_student,
                           bg=BLUE, fg="white", font=button_font)
search_button.pack(pady=4)


# ---------- Startup ----------
update_stats()
root.mainloop()