import csv
import os
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from tkinter import font as tkfont
from student import Student
from database import Database

try:
    from PIL import Image          # needed only for showing the logo
except ImportError:
    Image = None

# =====================================================
#  SETTINGS (colours, stages) - change them here only
# =====================================================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Colour palette = Oxford International brand colours (taken from the company logo) + neutrals
PRIMARY = "#008783"    # Oxford dark teal: title bar, table header, buttons, selected row
ACCENT = "#02ABB0"     # Oxford bright teal: stage numbers, hover effects
BG_COLOR = "#F1F4F8"   # window background
CARD = "#FFFFFF"       # panels and cards
TEXT = "#263238"       # all normal text
BORDER = "#D9E0E7"     # thin lines around boxes

# Ready-made looks, so every widget of one kind looks the same
ENTRY_LOOK = dict(fg_color=BG_COLOR, border_color=BORDER, border_width=1, text_color=TEXT)
PANEL_LOOK = dict(fg_color=CARD, border_color=BORDER, border_width=1, corner_radius=10)


def solid(colour):
    """Filled button in one palette colour (hover turns bright teal)."""
    return dict(fg_color=colour, hover_color=ACCENT, text_color=CARD)


OUTLINE = dict(fg_color=CARD, hover_color=BG_COLOR, text_color=PRIMARY,
               border_width=1, border_color=BORDER)   # quiet button

STAGES = ["Counselling", "Documents Collected", "Offer Applied", "Offer Received",
          "Pre-CAS Interview", "Tuition Fee Payment", "CAS Documents", "CAS Received",
          "Visa Application", "Visa Received", "Enrollment"]

# Old stage names (from earlier versions) -> new stage names.
# Students saved with an old name are updated automatically when the program starts.
STAGE_RENAMES = {"Inquiry": "Counselling", "Applied": "Offer Applied",
                 "Visa Process": "Visa Application", "Enrolled / Closed": "Enrollment"}

# =====================================================
#  MAIN WINDOW
# =====================================================
app = ctk.CTk()
app.title("Student Process Tracker")
app.geometry("1200x700")
app.after(0, lambda: app.state("zoomed"))
app.configure(fg_color=BG_COLOR)

db = Database()
for old_stage, new_stage in STAGE_RENAMES.items():
    db.rename_stage(old_stage, new_stage)
rows_cache = {}   # remembers the rows shown in the table (application_id -> row)

# Layout: 3 rows, 2 columns
app.grid_columnconfigure(0, weight=0)   # left panel keeps its size
app.grid_columnconfigure(1, weight=1)   # right panel stretches
app.grid_rowconfigure(2, weight=1)      # main area stretches

# =====================================================
#  ROW 0: TITLE BAR
# =====================================================
title_bar = ctk.CTkFrame(app, fg_color=PRIMARY, corner_radius=0)
title_bar.grid(row=0, column=0, columnspan=2, sticky="ew")

ctk.CTkLabel(title_bar, text="Student Process Tracker",
             font=("Arial", 22, "bold"), text_color=CARD).pack(pady=15)

# ---- Company logo (put your file next to main.py and name it logo.png) ----
LOGO_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")


def add_logo():
    """Shows logo.png at the left of the title bar. Does nothing if the file is missing."""
    if Image is None or not os.path.exists(LOGO_FILE):
        return

    picture = Image.open(LOGO_FILE)
    scale = min(42 / picture.height, 210 / picture.width)       # max 42 high, 210 wide
    size = (max(1, int(picture.width * scale)), max(1, int(picture.height * scale)))
    logo_image = ctk.CTkImage(light_image=picture, size=size)

    badge = ctk.CTkFrame(title_bar, fg_color=CARD, corner_radius=8)   # white box so any logo is visible
    badge.place(x=15, rely=0.5, anchor="w")
    ctk.CTkLabel(badge, image=logo_image, text="").pack(padx=8, pady=4)


add_logo()

# =====================================================
#  ROW 1: STAT CARDS
# =====================================================
stats_frame = ctk.CTkFrame(app, fg_color="transparent")
stats_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(6, 6))

CARDS_PER_ROW = 7
for col in range(CARDS_PER_ROW):
    stats_frame.grid_columnconfigure(col, weight=1, uniform="card")


def make_card(title, position, colour):
    """Creates one small stat card (7 cards per row) and returns its number label."""
    card = ctk.CTkFrame(stats_frame, **PANEL_LOOK)
    card.grid(row=position // CARDS_PER_ROW, column=position % CARDS_PER_ROW,
              padx=5, pady=3, sticky="ew")
    value_label = ctk.CTkLabel(card, text="0", font=("Arial", 18, "bold"), text_color=colour)
    value_label.pack(pady=(3, 0))
    ctk.CTkLabel(card, text=title, font=("Arial", 11), text_color=TEXT).pack(pady=(0, 4))
    return value_label


total_students_value = make_card("Total Students", 0, PRIMARY)
total_apps_value = make_card("Total Applications", 1, PRIMARY)
stage_values = {}
for i, stage_name in enumerate(STAGES):
    stage_values[stage_name] = make_card(stage_name, i + 2, ACCENT)

# =====================================================
#  ROW 2 LEFT: FORM PANEL
# =====================================================
form_frame = ctk.CTkFrame(app, **PANEL_LOOK)
form_frame.grid(row=2, column=0, sticky="ns", padx=(15, 7), pady=(0, 15))

form_title = ctk.CTkLabel(form_frame, text="Application Details",
                          font=("Arial", 16, "bold"), text_color=PRIMARY)
form_title.grid(row=0, column=0, columnspan=2, padx=20, pady=(12, 6))

# Text fields (built with a loop)
fields = ["Name", "Phone", "Email", "Course Interested", "Country", "University"]
entries = {}

for i, text in enumerate(fields):
    ctk.CTkLabel(form_frame, text=text + ":", font=("Arial", 12), text_color=TEXT).grid(
        row=i + 1, column=0, sticky="w", padx=(20, 10), pady=3)
    entries[text] = ctk.CTkEntry(form_frame, width=270, **ENTRY_LOOK)
    entries[text].grid(row=i + 1, column=1, padx=(0, 20), pady=3)

# Stage dropdown (user can only pick from the list)
ctk.CTkLabel(form_frame, text="Stage:", font=("Arial", 12), text_color=TEXT).grid(
    row=7, column=0, sticky="w", padx=(20, 10), pady=3)
stage_box = ctk.CTkComboBox(form_frame, values=STAGES, width=270, state="readonly",
                            fg_color=BG_COLOR, border_color=BORDER, border_width=1,
                            text_color=TEXT, button_color=PRIMARY, button_hover_color=ACCENT,
                            dropdown_fg_color=CARD, dropdown_text_color=TEXT,
                            dropdown_hover_color=BG_COLOR)
stage_box.set(STAGES[0])
stage_box.grid(row=7, column=1, padx=(0, 20), pady=3)

# Notes
ctk.CTkLabel(form_frame, text="Notes:", font=("Arial", 12), text_color=TEXT).grid(
    row=8, column=0, sticky="w", padx=(20, 10), pady=3)
entries["Notes"] = ctk.CTkEntry(form_frame, width=270, **ENTRY_LOOK)
entries["Notes"].grid(row=8, column=1, padx=(0, 20), pady=3)

# =====================================================
#  ROW 2 RIGHT: TABLE PANEL
# =====================================================
table_frame = ctk.CTkFrame(app, **PANEL_LOOK)
table_frame.grid(row=2, column=1, sticky="nsew", padx=(7, 15), pady=(0, 15))
table_frame.grid_columnconfigure(0, weight=1)
table_frame.grid_rowconfigure(1, weight=1)

# ---- Top bar: search + export ----
top_bar = ctk.CTkFrame(table_frame, fg_color="transparent")
top_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=15, pady=15)

ctk.CTkLabel(top_bar, text="Student Applications", font=("Arial", 16, "bold"),
             text_color=PRIMARY).pack(side="left")

export_button = ctk.CTkButton(top_bar, text="Export CSV", width=100, **OUTLINE)
export_button.pack(side="right", padx=(8, 0))

show_all_button = ctk.CTkButton(top_bar, text="Show All", width=80, **OUTLINE)
show_all_button.pack(side="right", padx=(8, 0))

search_button = ctk.CTkButton(top_bar, text="Search", width=80, **solid(PRIMARY))
search_button.pack(side="right", padx=(8, 0))

search_entry = ctk.CTkEntry(top_bar, width=220, placeholder_text="Search by name...", **ENTRY_LOOK)
search_entry.pack(side="right")

# ---- Table style (like CSS for the table) ----
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=28, font=("Arial", 10),
                background=CARD, fieldbackground=CARD, foreground=TEXT, borderwidth=1,
                bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
style.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                background=PRIMARY, foreground=CARD, relief="flat", padding=(6, 7))
style.map("Treeview.Heading", background=[("active", PRIMARY)])
style.map("Treeview", background=[("selected", PRIMARY)],
          foreground=[("selected", CARD)])

# ---- The table ----
columns = ("Student ID", "Name", "Phone", "Email", "Course", "Country",
           "University", "Stage", "Notes")

tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
for col in columns:
    alignment = "center" if col == "Student ID" else "w"
    tree.heading(col, text=col, anchor=alignment)            # header text
    tree.column(col, anchor=alignment, stretch=False)        # cell text (same alignment)

tree.tag_configure("even", background=CARD)
tree.tag_configure("odd", background=BG_COLOR)

tree.grid(row=1, column=0, sticky="nsew", padx=(15, 0), pady=(0, 0))

scrollbar = ctk.CTkScrollbar(table_frame, command=tree.yview,
                             button_color=BORDER, button_hover_color=ACCENT)
scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 10))

h_scrollbar = ctk.CTkScrollbar(table_frame, orientation="horizontal", command=tree.xview,
                               button_color=BORDER, button_hover_color=ACCENT)
h_scrollbar.grid(row=2, column=0, sticky="ew", padx=(15, 0), pady=(6, 12))

tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=h_scrollbar.set)


# =====================================================
#  FUNCTIONS
# =====================================================
# A table row (from the database) looks like this:
#   [0] application_id  [1] student_id  [2] name   [3] phone   [4] email
#   [5] course  [6] country  [7] university  [8] stage  [9] notes

cell_font = tkfont.Font(family="Arial", size=10)
header_font = tkfont.Font(family="Arial", size=10, weight="bold")


def fit_columns(event=None):
    """Makes every column just wide enough to show its longest text.
    If the table is wider than that, the free space is given to the Notes column."""
    widths = {}
    for col in columns:
        longest = header_font.measure(col)
        for item in tree.get_children():
            longest = max(longest, cell_font.measure(str(tree.set(item, col))))
        widths[col] = min(longest + 30, 320)        # 30 = breathing space, 320 = maximum
    widths["Notes"] = max(widths["Notes"], 200)

    free_space = tree.winfo_width() - sum(widths.values()) - 4
    if free_space > 0:
        widths["Notes"] += free_space

    for col in columns:
        tree.column(col, width=widths[col], minwidth=60)


def refresh_table(rows=None):
    """Shows applications in the table. If rows is None, shows everything."""
    if rows is None:
        rows = db.get_all_applications()

    tree.delete(*tree.get_children())
    rows_cache.clear()

    for index, row in enumerate(rows):
        clean = ["" if value is None else value for value in row]
        rows_cache[clean[0]] = clean
        tag = "even" if index % 2 == 0 else "odd"
        # the hidden application_id is used as the row's id; the table shows the rest
        tree.insert("", "end", iid=str(clean[0]), values=clean[1:], tags=(tag,))

    fit_columns()


def update_stats():
    """Updates the cards."""
    applications = db.get_all_applications()
    total_apps_value.configure(text=str(len(applications)))
    total_students_value.configure(text=str(len({row[1] for row in applications})))

    counts = {stage: 0 for stage in STAGES}
    for row in applications:
        if row[8] in counts:
            counts[row[8]] += 1

    for stage in STAGES:
        stage_values[stage].configure(text=str(counts[stage]))


def clear_form():
    """Empties all boxes and resets the dropdown."""
    for entry in entries.values():
        entry.delete(0, "end")
    stage_box.set(STAGES[0])
    form_title.configure(text="Application Details")
    tree.selection_remove(tree.selection())


def get_selected_row():
    """Returns the selected table row (as a list), or None."""
    selected = tree.selection()
    if not selected:
        return None
    return rows_cache.get(int(selected[0]))


def fill_form_from_row(event=None):
    """When a row is clicked, copy its data into the form."""
    row = get_selected_row()
    if row is None:
        return

    values = {"Name": row[2], "Phone": row[3], "Email": row[4],
              "Course Interested": row[5], "Country": row[6],
              "University": row[7], "Notes": row[9]}

    for key, value in values.items():
        entries[key].delete(0, "end")
        entries[key].insert(0, value)
    stage_box.set(row[8])
    form_title.configure(text=f"Application Details   |   Student ID: {row[1]}")


def read_form():
    """Reads all the boxes and returns the values as a dictionary."""
    return {
        "name": entries["Name"].get().strip(),
        "phone": entries["Phone"].get().strip(),
        "email": entries["Email"].get().strip(),
        "course": entries["Course Interested"].get().strip(),
        "country": entries["Country"].get().strip(),
        "university": entries["University"].get().strip(),
        "stage": stage_box.get(),
        "notes": entries["Notes"].get().strip(),
    }


def is_valid(data, selected=None):
    """Checks the form data. Shows an error and returns False if something is wrong.
    selected = the row being edited (None when adding a new application)."""
    if data["name"] == "":
        messagebox.showerror("Error", "Name cannot be empty!")
        return False

    if data["university"] == "":
        messagebox.showerror("Error", "University cannot be empty! Each record is one application.")
        return False

    if data["phone"] != "":
        digits = data["phone"].replace(" ", "").replace("-", "").replace("+", "")
        if not digits.isdigit() or not (7 <= len(digits) <= 15):
            messagebox.showerror("Error", "Phone must contain 7 to 15 digits.")
            return False

    if data["email"] != "" and ("@" not in data["email"] or "." not in data["email"]):
        messagebox.showerror("Error", "Please enter a valid email address.")
        return False

    if selected is None:
        # ADDING: does this student already exist, and already applied to this university?
        student_id = db.find_student(data["name"], data["phone"], data["email"])
        if student_id is not None and db.application_exists(student_id, data["university"]):
            messagebox.showerror("Duplicate",
                                 f"{data['name']} (Student ID {student_id}) already has an "
                                 f"application to {data['university']}.\n"
                                 "To add another application, change the University.")
            return False
    else:
        # EDITING: the phone/email must not belong to a different student,
        # and the university must not repeat for the same student.
        application_id, student_id = selected[0], selected[1]
        other = db.find_student(data["name"], data["phone"], data["email"], exclude_id=student_id)
        if other is not None:
            messagebox.showerror("Duplicate",
                                 f"This phone/email already belongs to another student (ID {other}).")
            return False
        if db.application_exists(student_id, data["university"], application_id):
            messagebox.showerror("Duplicate",
                                 f"This student already has an application to {data['university']}.")
            return False

    return True


def make_student(data):
    """Builds a Student object from the form data."""
    return Student(data["name"], data["phone"], data["email"], data["course"],
                   data["country"], data["university"], data["stage"], data["notes"])


def add_student():
    data = read_form()
    if not is_valid(data):
        return

    student_id, is_new = db.add_student(make_student(data))

    if is_new:
        messagebox.showinfo("Success", f"New student added with Student ID {student_id}.")
    else:
        messagebox.showinfo("Success", f"Application added to existing Student ID {student_id}.")

    clear_form()
    refresh_table()
    update_stats()


def update_student():
    selected = get_selected_row()
    if selected is None:
        messagebox.showwarning("Select an application",
                               "Click a row in the table first, edit the details, then click Update.")
        return

    data = read_form()
    if not is_valid(data, selected):
        return

    db.update_application(selected[0], make_student(data))

    messagebox.showinfo("Success", "Updated successfully!\n"
                                   "(Name, phone and email are shared by all applications of this student.)")
    clear_form()
    refresh_table()
    update_stats()


def delete_student():
    selected = get_selected_row()
    if selected is None:
        messagebox.showwarning("Select an application", "Click a row in the table first.")
        return

    if not messagebox.askyesno("Confirm delete",
                               f"Delete the application of '{selected[2]}' to '{selected[7]}'?\n"
                               "(If it is the student's last application, the student is removed too.)"):
        return

    db.delete_application(selected[0])
    clear_form()
    refresh_table()
    update_stats()


def search_student():
    name = search_entry.get().strip()
    if name == "":
        refresh_table()
        return

    results = db.search_student(name)
    refresh_table(results)
    if len(results) == 0:
        messagebox.showinfo("Search", "No matching students found.")


def show_all():
    search_entry.delete(0, "end")
    refresh_table()


def export_csv():
    applications = db.get_all_applications()
    if len(applications) == 0:
        messagebox.showinfo("Export", "There is nothing to export.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV file (opens in Excel)", "*.csv")],
        initialfile="students.csv")
    if file_path == "":
        return

    with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        for row in applications:
            writer.writerow(row[1:])   # skip the hidden application_id

    messagebox.showinfo("Export", "Exported successfully!")


# =====================================================
#  BUTTONS (connected to the functions above)
# =====================================================
button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
button_frame.grid(row=9, column=0, columnspan=2, padx=20, pady=(8, 12))

ctk.CTkButton(button_frame, text="Add Application", width=130, **solid(PRIMARY),
              command=add_student).grid(row=0, column=0, padx=5, pady=3)
ctk.CTkButton(button_frame, text="Update", width=130, **solid(PRIMARY),
              command=update_student).grid(row=0, column=1, padx=5, pady=3)
ctk.CTkButton(button_frame, text="Delete", width=130, **solid(TEXT),
              command=delete_student).grid(row=1, column=0, padx=5, pady=3)
ctk.CTkButton(button_frame, text="Clear Form", width=130, **OUTLINE,
              command=clear_form).grid(row=1, column=1, padx=5, pady=3)

search_button.configure(command=search_student)
show_all_button.configure(command=show_all)
export_button.configure(command=export_csv)

tree.bind("<<TreeviewSelect>>", fill_form_from_row)
tree.bind("<Configure>", fit_columns)   # re-fit when the window is resized
search_entry.bind("<Return>", lambda event: search_student())

# =====================================================
#  SMALL SCREENS: if the form does not fit, shrink everything a little
# =====================================================
widget_scale = 1.0


def fit_to_screen():
    global widget_scale
    app.update_idletasks()
    needed = button_frame.winfo_rooty() + button_frame.winfo_height() - app.winfo_rooty() + 12
    available = app.winfo_height()
    if available > 200 and needed > available:
        widget_scale = max(0.6, widget_scale * available / needed)
        ctk.set_widget_scaling(widget_scale)


# =====================================================
#  START
# =====================================================
refresh_table()
update_stats()
app.after(500, fit_to_screen)   # wait until the window is maximised, then check
app.mainloop()