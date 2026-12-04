import os
import sys
import sqlite3
from pathlib import Path
from contextlib import closing
import tkinter as tk
from tkinter import messagebox, ttk
import math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

if getattr(sys, "frozen", False):

    DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "RentEase"

else:

    DATA_DIR = Path(__file__).resolve().parent

DATA_DIR.mkdir(parents=True, exist_ok=True)

# =====================================
# DATABASE CONFIGURATION
# =====================================

if getattr(sys, "frozen", False):

    DATA_DIR = Path(os.environ["LOCALAPPDATA"]) / "RentEase"

else:

    DATA_DIR = Path(__file__).resolve().parent

DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "rent_bills.db"


# =====================================
# AUTOMATIC DATABASE INITIALIZATION
# =====================================

def initialize_database():

    with closing(sqlite3.connect(DB_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rent REAL,
                food REAL,
                electricity_units REAL,
                charge_per_units REAL,
                person INTEGER,
                total_bill REAL,
                per_person REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()


initialize_database()

# =====================================
# 1. MAIN WINDOW
# =====================================

root = tk.Tk()
root.withdraw()
root.title("RentEase - Smart Expense Splitter")
root.geometry("1150x850")
root.minsize(1000, 650)
root.configure(bg="#0F172A")
# =====================================
# CUSTOM APPLICATION ICON
# =====================================

ICON_PATH = Path(__file__).resolve().parent / "RentEase.ico"

if ICON_PATH.is_file():
    root.iconbitmap(default=str(ICON_PATH))

# =====================================
# 2. HEADING
# =====================================
from PIL import Image, ImageTk

LOGO_PATH = Path(__file__).resolve().parent / "RentEase.png"

if LOGO_PATH.is_file():

    logo_image = Image.open(LOGO_PATH)

    logo_image = logo_image.resize(
        (75, 75),
        Image.Resampling.LANCZOS
    )

    logo_photo = ImageTk.PhotoImage(logo_image)

    logo_label = tk.Label(
        root,
        image=logo_photo,
        bg="#0F172A"
    )

    logo_label.image = logo_photo

    logo_label.pack(pady=(10, 0))
    
heading = tk.Label(
    root,
    text="RentEase",
    font=("Segoe UI", 32, "bold"),
    bg="#0F172A",
    fg="#8AE0E3"
)
heading.pack(pady=10)

subtitle = tk.Label(
    root,
    text="Smart Rent & Expense Splitter",
    font=("Segoe UI", 14),
    bg="#0F172A",
    fg="#94A3B8"
)
subtitle.pack()

# =====================================
# 3. MAIN FRAME
# =====================================

main_frame = tk.Frame(
    root,
    bg="#1E293B",
    padx=20,
    pady=10
)
main_frame.pack(pady=20)

# =====================================
# 4. INPUT FUNCTION
# =====================================

def create_input(text, row):

    label = tk.Label(
        main_frame,
        text=text,
        font=("Segoe UI", 14),
        bg="#1E293B",
        fg="white"
    )

    label.grid(
        row=row,
        column=0,
        padx=15,
        pady=8,
        sticky="w"
    )

    entry = tk.Entry(
        main_frame,
        font=("Segoe UI", 14),
        bg="#0F172A",
        fg="#8AE0E3",
        insertbackground="white",
        width=22,
        relief="flat"
    )

    entry.grid(
        row=row,
        column=1,
        padx=15,
        pady=8,
        ipady=5
    )

    return entry

# =====================================
# 5. INPUT FIELDS
# =====================================

rent_entry = create_input("Room Rent (₹)", 0)
food_entry = create_input("Food Expenses (₹)", 1)
electricity_entry = create_input("Electricity Units", 2)
charge_entry = create_input("Charge Per Unit (₹)", 3)
persons_entry = create_input("Number of Persons", 4)

entries = (
    rent_entry,
    food_entry,
    electricity_entry,
    charge_entry,
    persons_entry
)

# =====================================
# 6. GLOBAL VARIABLES
# =====================================

animation_job = None
last_bill = None
last_input_values = None
bill_saved = False

# =====================================
# 7. DONUT CHART
# =====================================

def draw_chart(rent, food, electricity, progress):

    chart_canvas.delete("all")

    total = rent + food + electricity

    colors = [
        "#8AE0E3",
        "#818CF8",
        "#FBBF24"
    ]

    expenses = [rent, food, electricity]

    chart_canvas.create_oval(
        30, 30, 270, 270,
        fill="#334155",
        outline=""
    )

    start_angle = 90

    if total > 0:

        for amount, color in zip(expenses, colors):

            angle = (amount / total) * 360 * progress

            if angle >= 360:

                chart_canvas.create_oval(
                    30, 30, 270, 270,
                    fill=color,
                    outline=""
                )

            elif angle > 0:

                chart_canvas.create_arc(
                    30, 30, 270, 270,
                    start=start_angle,
                    extent=-angle,
                    fill=color,
                    outline="",
                    style=tk.PIESLICE
                )

            start_angle -= angle

    chart_canvas.create_oval(
        75, 75, 225, 225,
        fill="#1E293B",
        outline=""
    )

    chart_canvas.create_text(
        150, 130,
        text="Total Expenses",
        fill="#94A3B8",
        font=("Segoe UI", 11)
    )

    chart_canvas.create_text(
        150, 158,
        text=f"₹{total * progress:,.0f}",
        fill="#8AE0E3",
        font=("Segoe UI", 17, "bold")
    )

    if total > 0:

        rent_percentage = rent / total * 100
        food_percentage = food / total * 100
        electricity_percentage = electricity / total * 100

    else:

        rent_percentage = 0
        food_percentage = 0
        electricity_percentage = 0

    rent_legend.config(
        text=f"■ Rent: {rent_percentage:.1f}%"
    )

    food_legend.config(
        text=f"■ Food: {food_percentage:.1f}%"
    )

    electricity_legend.config(
        text=f"■ Electricity: {electricity_percentage:.1f}%"
    )

# =====================================
# 8. MONEY COUNTER ANIMATION
# =====================================

def animate_result(
    rent,
    food,
    electricity,
    total,
    per_person,
    step=0
):

    global animation_job

    total_steps = 60

    progress = step / total_steps

    # Cubic ease-out animation
    progress = 1 - (1 - progress) ** 3

    result_label.config(
        text=f"Electricity Bill: ₹{electricity * progress:,.2f}\n"
             f"Total Bill: ₹{total * progress:,.2f}\n"
             f"Each Person Pays: ₹{per_person * progress:,.2f}"
    )

    draw_chart(
        rent,
        food,
        electricity,
        progress
    )

    if step < total_steps:

        animation_job = root.after(
            20,
            lambda: animate_result(
                rent,
                food,
                electricity,
                total,
                per_person,
                step + 1
            )
        )

    else:

        animation_job = None

# =====================================
# 9. GET INPUT VALUES
# =====================================

def get_input_values():

    return tuple(
        entry.get().strip()
        for entry in entries
    )

# =====================================
# 10. STOP ANIMATION
# =====================================

def stop_animation():

    global animation_job

    if animation_job is not None:

        root.after_cancel(animation_job)

        animation_job = None

# =====================================
# 11. CALCULATE BILL
# =====================================

def calculate_bill():

    global last_bill
    global last_input_values
    global bill_saved

    stop_animation()

    last_bill = None
    last_input_values = None
    bill_saved = False

    result_label.config(
        text="Your bill will appear here"
    )

    draw_chart(0, 0, 0, 0)

    try:

        rent = float(rent_entry.get())
        food = float(food_entry.get())
        units = float(electricity_entry.get())
        charge = float(charge_entry.get())
        persons = int(persons_entry.get())

        if not all(
            math.isfinite(value) and value >= 0
            for value in [rent, food, units, charge]
        ):

            messagebox.showerror(
                "Invalid Input",
                "Enter valid non-negative amounts."
            )

            return

        if persons <= 0:

            messagebox.showerror(
                "Invalid Input",
                "Number of persons must be greater than zero."
            )

            return

        if persons > 2**63 - 1:

            messagebox.showerror(
                "Invalid Input",
                "Number of persons is too large."
            )

            return

        electricity_bill = units * charge

        total_bill = rent + food + electricity_bill

        if not math.isfinite(total_bill):

            messagebox.showerror(
                "Invalid Input",
                "The total amount is too large."
            )

            return

        per_person = total_bill / persons

        last_bill = (
            rent,
            food,
            units,
            charge,
            persons,
            total_bill,
            per_person
        )

        last_input_values = get_input_values()

        animate_result(
            rent,
            food,
            electricity_bill,
            total_bill,
            per_person
        )

    except (ValueError, OverflowError):

        messagebox.showerror(
            "Invalid Input",
            "Please enter valid numbers in all fields."
        )

# =====================================
# 12. CALCULATE BUTTON
# =====================================

calculate_button = tk.Button(
    main_frame,
    text="Calculate Bill",
    font=("Segoe UI", 14, "bold"),
    bg="#8AE0E3",
    fg="#0F172A",
    activebackground="#22D3EE",
    relief="flat",
    cursor="hand2",
    command=calculate_bill
)

calculate_button.grid(
    row=5,
    column=0,
    columnspan=2,
    pady=15,
    ipadx=50,
    ipady=8
)

calculate_button.bind(
    "<Enter>",
    lambda event: calculate_button.config(bg="#22D3EE")
)

calculate_button.bind(
    "<Leave>",
    lambda event: calculate_button.config(bg="#8AE0E3")
)

# =====================================
# 13. RESULT DISPLAY
# =====================================

result_label = tk.Label(
    main_frame,
    text="Your bill will appear here",
    font=("Segoe UI", 14, "bold"),
    bg="#1E293B",
    fg="#8AE0E3",
    justify="center"
)

result_label.grid(
    row=6,
    column=0,
    columnspan=2,
    pady=10
)

# =====================================
# 14. CHART FRAME
# =====================================

chart_frame = tk.Frame(
    main_frame,
    bg="#1E293B"
)

chart_frame.grid(
    row=0,
    column=2,
    rowspan=8,
    padx=20,
    sticky="n"
)

chart_title = tk.Label(
    chart_frame,
    text="Expense Breakdown",
    font=("Segoe UI", 18, "bold"),
    bg="#1E293B",
    fg="#8AE0E3"
)

chart_title.pack(pady=10)

chart_canvas = tk.Canvas(
    chart_frame,
    width=300,
    height=300,
    bg="#1E293B",
    highlightthickness=0
)

chart_canvas.pack()

# =====================================
# 15. CHART LEGENDS
# =====================================

rent_legend = tk.Label(
    chart_frame,
    text="■ Rent: 0%",
    font=("Segoe UI", 12, "bold"),
    bg="#1E293B",
    fg="#8AE0E3"
)

rent_legend.pack(anchor="w", padx=30, pady=3)

food_legend = tk.Label(
    chart_frame,
    text="■ Food: 0%",
    font=("Segoe UI", 12, "bold"),
    bg="#1E293B",
    fg="#818CF8"
)

food_legend.pack(anchor="w", padx=30, pady=3)

electricity_legend = tk.Label(
    chart_frame,
    text="■ Electricity: 0%",
    font=("Segoe UI", 12, "bold"),
    bg="#1E293B",
    fg="#FBBF24"
)

electricity_legend.pack(
    anchor="w",
    padx=30,
    pady=3
)

draw_chart(0, 0, 0, 0)

# =====================================
# 16. RESET FUNCTION
# =====================================

def reset_bill():

    global last_bill
    global last_input_values
    global bill_saved

    stop_animation()

    last_bill = None
    last_input_values = None
    bill_saved = False

    for entry in entries:

        entry.delete(0, tk.END)

    result_label.config(
        text="Your bill will appear here"
    )

    draw_chart(0, 0, 0, 0)

    rent_entry.focus_set()

# =====================================
# 17. RESET BUTTON
# =====================================

reset_button = tk.Button(
    main_frame,
    text="Reset",
    font=("Segoe UI", 12, "bold"),
    bg="#334155",
    fg="white",
    activebackground="#475569",
    relief="flat",
    cursor="hand2",
    command=reset_bill
)

reset_button.grid(
    row=7,
    column=0,
    pady=10,
    ipadx=30,
    ipady=5
)

reset_button.bind(
    "<Enter>",
    lambda event: reset_button.config(bg="#EF4444")
)

reset_button.bind(
    "<Leave>",
    lambda event: reset_button.config(bg="#334155")
)

# =====================================
# 18. SAVE BILL FUNCTION
# =====================================

def save_bill():

    global bill_saved

    if last_bill is None:

        messagebox.showwarning(
            "No Bill",
            "Please calculate the bill first."
        )

        return

    if get_input_values() != last_input_values:

        messagebox.showwarning(
            "Inputs Changed",
            "Please calculate the bill again before saving."
        )

        return

    if bill_saved:

        messagebox.showinfo(
            "Already Saved",
            "This calculation has already been saved."
        )

        return

    if not DB_PATH.is_file():

        messagebox.showerror(
            "Database Error",
            "Database not found. Run setup_db.py first."
        )

        return

    try:

        with closing(sqlite3.connect(DB_PATH)) as conn:

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO bills (
                    rent,
                    food,
                    electricity_units,
                    charge_per_units,
                    person,
                    total_bill,
                    per_person,
                    created_at
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?,
                    CURRENT_TIMESTAMP
                )
            """, last_bill)

            conn.commit()

        bill_saved = True

        messagebox.showinfo(
            "Success",
            "Bill saved successfully!"
        )

    except sqlite3.Error as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

# =====================================
# 19. SAVE BUTTON
# =====================================

save_button = tk.Button(
    main_frame,
    text="Save Bill",
    font=("Segoe UI", 12, "bold"),
    bg="#10B981",
    fg="#0F172A",
    activebackground="#059669",
    relief="flat",
    cursor="hand2",
    command=save_bill
)

save_button.grid(
    row=7,
    column=1,
    pady=10,
    ipadx=30,
    ipady=5
)

save_button.bind(
    "<Enter>",
    lambda event: save_button.config(bg="#34D399")
)

save_button.bind(
    "<Leave>",
    lambda event: save_button.config(bg="#10B981")
)

# =====================================
# 20. UPGRADED BILL HISTORY
# =====================================

# =====================================
# MONTHLY EXPENSE ANALYTICS
# =====================================

def monthly_analytics():

    # FETCH DATA FROM SQLITE

    try:

        if not DB_PATH.is_file():
            raise sqlite3.OperationalError("Database not found.")

        with closing(sqlite3.connect(DB_PATH)) as conn:

            monthly_data = conn.execute("""
                SELECT
                    strftime('%Y-%m', created_at, 'localtime') AS month,
                    SUM(total_bill)
                FROM bills
                WHERE strftime(
                    '%Y-%m', created_at, 'localtime'
                ) IS NOT NULL
                GROUP BY month
                ORDER BY month
            """).fetchall()

            statistics = conn.execute("""
                SELECT
                    COUNT(*),
                    COALESCE(SUM(total_bill), 0),
                    COALESCE(SUM(rent), 0),
                    COALESCE(SUM(food), 0),
                    COALESCE(
                        SUM(electricity_units * charge_per_units), 0
                    )
                FROM bills
            """).fetchone()

    except sqlite3.Error as error:

        messagebox.showerror("Database Error", str(error))
        return

    count, total, rent, food, electricity = statistics

    if count == 0:

        messagebox.showwarning(
            "No Data",
            "Please save at least one bill first."
        )

        return

    average = total / count

    highest_month = max(
        monthly_data,
        key=lambda row: row[1]
    )[0] if monthly_data else "N/A"

    # CREATE ANALYTICS WINDOW

    window = tk.Toplevel(root)

    window.title("RentEase - Monthly Expense Analytics")
    window.geometry("1050x750")
    window.configure(bg="#0F172A")

    tk.Label(
        window,
        text="Monthly Expense Analytics",
        font=("Segoe UI", 26, "bold"),
        bg="#0F172A",
        fg="#8AE0E3"
    ).pack(pady=15)

    # =====================================
    # SUMMARY CARDS
    # =====================================

    cards = tk.Frame(window, bg="#0F172A")
    cards.pack(fill="x", padx=25)

    def create_card(title, value, color):

        card = tk.Frame(cards, bg="#1E293B")

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 12),
            bg="#1E293B",
            fg="#94A3B8"
        ).pack(pady=(12, 0))

        tk.Label(
            card,
            text=value,
            font=("Segoe UI", 22, "bold"),
            bg="#1E293B",
            fg=color
        ).pack(pady=(0, 12))

    create_card(
        "Total Expenses",
        f"₹{total:,.2f}",
        "#8AE0E3"
    )

    create_card(
        "Average Bill",
        f"₹{average:,.2f}",
        "#34D399"
    )

    create_card(
        "Highest Spending Month",
        highest_month,
        "#FBBF24"
    )

    # =====================================
    # MONTHLY BAR CHART
    # =====================================

    tk.Label(
        window,
        text="Monthly Spending Trend",
        font=("Segoe UI", 18, "bold"),
        bg="#0F172A",
        fg="white"
    ).pack(pady=(15, 5))

    canvas = tk.Canvas(
        window,
        width=900,
        height=260,
        bg="#1E293B",
        highlightthickness=0
    )

    canvas.pack(pady=5)

    # Latest six recorded months

    chart_data = monthly_data[-6:]

    if chart_data:

        max_value = max(
            amount for month, amount in chart_data
        )

        scale = max(max_value, 1)

        bar_space = 820 / len(chart_data)

        baseline = 215

        canvas.create_line(
            40, baseline, 860, baseline,
            fill="#64748B"
        )

        for index, (month, amount) in enumerate(chart_data):

            bar_height = amount / scale * 165

            center = 40 + (index + 0.5) * bar_space

            bar_width = min(75, bar_space * 0.6)

            canvas.create_rectangle(
                center - bar_width / 2,
                baseline - bar_height,
                center + bar_width / 2,
                baseline,
                fill="#8AE0E3",
                outline=""
            )

            canvas.create_text(
                center,
                baseline - bar_height - 15,
                text=f"₹{amount:,.0f}",
                fill="white",
                font=("Segoe UI", 11, "bold")
            )

            canvas.create_text(
                center,
                baseline + 20,
                text=month,
                fill="#94A3B8",
                font=("Segoe UI", 11)
            )

    else:

        canvas.create_text(
            450, 130,
            text="No dated records available",
            fill="#94A3B8",
            font=("Segoe UI", 15)
        )

    # =====================================
    # CATEGORY-WISE EXPENSE ANALYSIS
    # =====================================

    tk.Label(
        window,
        text="Category-wise Expenses",
        font=("Segoe UI", 18, "bold"),
        bg="#0F172A",
        fg="white"
    ).pack(pady=(15, 5))

    category_frame = tk.Frame(
        window,
        bg="#1E293B"
    )

    category_frame.pack(
        fill="x",
        padx=40,
        pady=5
    )

    categories = [
        ("Rent", rent, "#8AE0E3"),
        ("Food", food, "#818CF8"),
        ("Electricity", electricity, "#FBBF24")
    ]

    category_total = rent + food + electricity

    for name, amount, color in categories:

        percentage = (
            amount / category_total * 100
            if category_total > 0 else 0
        )

        tk.Label(
            category_frame,
            text=f"{name}: ₹{amount:,.2f} ({percentage:.1f}%)",
            font=("Segoe UI", 12, "bold"),
            bg="#1E293B",
            fg=color
        ).pack(
            anchor="w",
            padx=20,
            pady=(6, 2)
        )

        bar = tk.Canvas(
            category_frame,
            width=800,
            height=10,
            bg="#334155",
            highlightthickness=0
        )

        bar.pack(
            anchor="w",
            padx=20,
            pady=(0, 5)
        )

        bar.create_rectangle(
            0,
            0,
            800 * percentage / 100,
            10,
            fill=color,
            outline=""
        )

    tk.Label(
        window,
        text=f"Analysis based on {count} saved bills",
        font=("Segoe UI", 11),
        bg="#0F172A",
        fg="#94A3B8"
    ).pack(pady=10)

def view_history():
    import csv
    from tkinter import filedialog

    window = tk.Toplevel(root)
    window.title("RentEase - Bill History")
    window.geometry("1100x650")
    window.configure(bg="#0F172A")

    tk.Label(window, text="Bill History",
             font=("Segoe UI", 28, "bold"),
             bg="#0F172A", fg="#8AE0E3").pack(pady=15)

    # SUMMARY

    summary = tk.Label(window, font=("Segoe UI", 14, "bold"),
                       bg="#0F172A", fg="#34D399")
    summary.pack(pady=8)

    # SEARCH BAR

    search = tk.StringVar(master=window)

    tk.Label(window, text="Search by ID, amount or date",
             bg="#0F172A", fg="white").pack()

    tk.Entry(window, textvariable=search, width=40,
             font=("Segoe UI", 13), bg="#1E293B",
             fg="white", insertbackground="white").pack(pady=8, ipady=5)

    # DARK TABLE STYLE

    style = ttk.Style(window)
    style.theme_use("clam")

    style.configure("History.Treeview", background="#1E293B",
                    foreground="white", fieldbackground="#1E293B",
                    rowheight=35, font=("Segoe UI", 11))

    style.configure("History.Treeview.Heading", background="#334155",
                    foreground="#8AE0E3", font=("Segoe UI", 11, "bold"))

    style.map("History.Treeview",
              background=[("selected", "#0891B2")],
              foreground=[("selected", "white")])

    columns = ("ID", "Rent", "Food", "Units", "Charge",
               "Persons", "Total", "Per Person", "Date")

    # ACTION BUTTON FRAME

    actions = tk.Frame(window, bg="#0F172A")
    actions.pack(side="bottom", pady=15)

    status = tk.Label(window, bg="#0F172A", fg="#94A3B8")
    status.pack(side="bottom")

    # TABLE FRAME

    frame = tk.Frame(window, bg="#0F172A")
    frame.pack(fill="both", expand=True, padx=20, pady=10)

    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        style="History.Treeview", selectmode="browse")

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=100, anchor="center")

    tree.column("ID", width=55)
    tree.column("Date", width=190)

    # SCROLLBARS

    vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)

    horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)

    tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")

    records = []
    visible = []

    # LIVE SEARCH FUNCTION

    def filter_bills(*args):

        query = search.get().strip().casefold()

        visible[:] = [r for r in records
                      if any(query in str(v).casefold() for v in r)]

        for item in tree.get_children():
            tree.delete(item)

        for r in visible:
            tree.insert("", "end", iid=str(r[0]), values=r)

        status.config(text=f"Showing {len(visible)} of {len(records)} bills")

    # REFRESH FUNCTION

    def refresh():

        try:

            if not DB_PATH.is_file():
                raise sqlite3.OperationalError("Database not found.")

            with closing(sqlite3.connect(DB_PATH)) as conn:

                records[:] = conn.execute("""
                    SELECT id, rent, food, electricity_units,
                           charge_per_units, person, total_bill,
                           per_person, created_at
                    FROM bills ORDER BY id DESC
                """).fetchall()

        except sqlite3.Error as error:

            records.clear()

            messagebox.showerror("Database Error", str(error), parent=window)

        total = sum(r[6] or 0 for r in records)

        latest = (records[0][7] or 0) if records else 0

        summary.config(text=f"Saved Bills: {len(records)}    |    "
                            f"Total: ₹{total:,.2f}    |    "
                            f"Latest Per Person: ₹{latest:,.2f}")

        filter_bills()

    # DELETE FUNCTION

    def delete_bill():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning("Select Bill", "Select a bill first.",
                                   parent=window)
            return

        bill_id = int(selected[0])

        if not messagebox.askyesno("Confirm Delete",
                                   f"Permanently delete bill #{bill_id}?",
                                   parent=window):
            return

        try:

            if not DB_PATH.is_file():
                raise sqlite3.OperationalError("Database not found.")

            with closing(sqlite3.connect(DB_PATH)) as conn:

                conn.execute("DELETE FROM bills WHERE id = ?", (bill_id,))

                conn.commit()

            refresh()

        except sqlite3.Error as error:

            messagebox.showerror("Database Error", str(error), parent=window)

    # EXPORT CSV FUNCTION

    def export_csv():

        if not visible:

            messagebox.showwarning("No Bills", "No displayed bills to export.",
                                   parent=window)
            return

        path = filedialog.asksaveasfilename(
            parent=window,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="RentEase_Bills.csv"
        )

        if not path:
            return

        try:

            if Path(path).resolve() == DB_PATH.resolve():
                raise OSError("Choose a different file from the database.")

            with open(path, "w", newline="", encoding="utf-8-sig") as file:

                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows(visible)

            messagebox.showinfo("Success", "CSV exported successfully!",
                                parent=window)

        except OSError as error:

            messagebox.showerror("Export Error", str(error), parent=window)

    # =====================================
    # EXPORT PDF FUNCTION
    # =====================================

    def export_pdf():

        selected = tree.selection()

        if not selected:

            messagebox.showwarning(
                "Select Bill",
                "Please select a bill to export.",
                parent=window
            )
            return

        bill_id = int(selected[0])

        try:

            if not DB_PATH.is_file():
                raise sqlite3.OperationalError(
                    "Database not found."
                )

            with closing(sqlite3.connect(DB_PATH)) as conn:

                record = conn.execute("""
                    SELECT id, rent, food,
                           electricity_units,
                           charge_per_units, person,
                           total_bill, per_person,
                           created_at
                    FROM bills
                    WHERE id = ?
                """, (bill_id,)).fetchone()

            if record is None:

                messagebox.showwarning(
                    "Bill Not Found",
                    "This bill no longer exists.",
                    parent=window
                )
                refresh()
                return

        except sqlite3.Error as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=window
            )
            return

        (
            bill_id,
            rent,
            food,
            units,
            charge,
            persons,
            total,
            per_person,
            created_at
        ) = record

        electricity = units * charge

        # SELECT PDF SAVE LOCATION

        path = filedialog.asksaveasfilename(
            parent=window,
            defaultextension=".pdf",
            filetypes=[("PDF Documents", "*.pdf")],
            initialfile=f"RentEase_Bill_{bill_id}.pdf"
        )

        if not path:
            return

        if Path(path).suffix.lower() != ".pdf":

            messagebox.showerror(
                "Invalid File",
                "Please choose a PDF filename.",
                parent=window
            )
            return

        # CREATE PDF

        try:

            pdf = canvas.Canvas(path, pagesize=A4)

            width, height = A4

            pdf.setTitle(f"RentEase Bill {bill_id}")
            pdf.setAuthor("RentEase")

            # HEADER

            pdf.setFillColor(HexColor("#0F172A"))

            pdf.rect(
                0, height - 150,
                width, 150,
                fill=1, stroke=0
            )

            pdf.setFillColor(HexColor("#8AE0E3"))
            pdf.setFont("Helvetica-Bold", 32)

            pdf.drawString(
                40, height - 60, "RentEase"
            )

            pdf.setFillColor(HexColor("#FFFFFF"))
            pdf.setFont("Helvetica", 13)

            pdf.drawString(
                40, height - 85,
                "Smart Expense Splitter"
            )

            pdf.setFont("Helvetica-Bold", 16)

            pdf.drawString(
                40, height - 120,
                "EXPENSE RECEIPT"
            )

            # BILL INFORMATION

            pdf.setFillColor(HexColor("#0F172A"))
            pdf.setFont("Helvetica-Bold", 12)

            pdf.drawString(
                40, height - 185,
                f"Bill ID: RE-{bill_id:04d}"
            )

            pdf.setFont("Helvetica", 11)

            pdf.drawString(
                40, height - 210,
                f"Saved Date (UTC): {created_at or 'N/A'}"
            )

            # TABLE HEADER

            y = height - 260

            pdf.setFillColor(HexColor("#1E293B"))

            pdf.rect(
                40, y - 10,
                width - 80, 30,
                fill=1, stroke=0
            )

            pdf.setFillColor(HexColor("#FFFFFF"))
            pdf.setFont("Helvetica-Bold", 12)

            pdf.drawString(55, y, "Description")

            pdf.drawRightString(
                width - 55, y, "Value"
            )

            # EXPENSE DETAILS

            details = [
                ("Room Rent", f"INR {rent:,.2f}"),
                ("Food Expenses", f"INR {food:,.2f}"),
                ("Electricity Units", f"{units:,.2f}"),
                ("Charge Per Unit", f"INR {charge:,.2f}"),
                ("Electricity Bill", f"INR {electricity:,.2f}"),
                ("Number of Persons", str(persons))
            ]

            y -= 40

            for description, value in details:

                pdf.setFillColor(HexColor("#0F172A"))
                pdf.setFont("Helvetica", 12)

                pdf.drawString(55, y, description)

                pdf.drawRightString(
                    width - 55, y, value
                )

                pdf.setStrokeColor(HexColor("#CBD5E1"))

                pdf.line(
                    40, y - 12,
                    width - 40, y - 12
                )

                y -= 38

            # TOTAL EXPENSES

            pdf.setFont("Helvetica-Bold", 15)

            pdf.drawString(
                55, y, "Total Expenses"
            )

            pdf.drawRightString(
                width - 55, y,
                f"INR {total:,.2f}"
            )

            # PER PERSON PAYMENT

            y -= 100

            pdf.setFillColor(HexColor("#E2E8F0"))

            pdf.roundRect(
                40, y,
                width - 80, 75,
                10, fill=1, stroke=0
            )

            pdf.setFillColor(HexColor("#0F172A"))
            pdf.setFont("Helvetica", 12)

            pdf.drawCentredString(
                width / 2, y + 50,
                "Amount Payable Per Person"
            )

            pdf.setFillColor(HexColor("#0F766E"))
            pdf.setFont("Helvetica-Bold", 24)

            pdf.drawCentredString(
                width / 2, y + 20,
                f"INR {per_person:,.2f}"
            )

            # FOOTER

            pdf.setFillColor(HexColor("#64748B"))
            pdf.setFont("Helvetica", 10)

            pdf.drawCentredString(
                width / 2, 65,
                "Automatically generated by RentEase"
            )

            pdf.drawCentredString(
                width / 2, 48,
                "Smart Expense Management System"
            )

            pdf.showPage()
            pdf.save()

            messagebox.showinfo(
                "PDF Exported",
                "Bill PDF generated successfully!",
                parent=window
            )

        except Exception as error:

            messagebox.showerror(
                "PDF Export Error",
                str(error),
                parent=window
            )


    # CREATE BUTTONS

    for label, color, action in (

        ("Refresh", "#334155", refresh),
        ("Delete Bill", "#B91C1C", delete_bill),
        ("Export CSV", "#059669", export_csv),
        ("Analytics", "#6366F1", monthly_analytics),
        ("Export PDF", "#0891B2", export_pdf)

    ):

        tk.Button(actions, text=label, command=action, bg=color,
                  fg="white", font=("Segoe UI", 11, "bold"),
                  relief="flat", cursor="hand2").pack(
                      side="left", padx=8, ipadx=15, ipady=6)

    search.trace_add("write", filter_bills)

    refresh()




history_button = tk.Button(
    chart_frame,
    text="View Bill History",
    font=("Segoe UI", 12, "bold"),
    bg="#818CF8",
    fg="#0F172A",
    relief="flat",
    cursor="hand2",
    command=view_history
)

history_button.pack(
    pady=15,
    ipadx=25,
    ipady=8
)

history_button.bind(
    "<Enter>",
    lambda event: history_button.config(bg="#A5B4FC")
)

history_button.bind(
    "<Leave>",
    lambda event: history_button.config(bg="#818CF8")
)

# =====================================
# 22. RUN APPLICATION
# =====================================

# =====================================
# ANIMATED SPLASH SCREEN
# =====================================

def show_splash():

    splash = tk.Toplevel(root)

    splash.overrideredirect(True)
    splash.configure(bg="#0F172A")

    width = 550
    height = 420

    screen_width = splash.winfo_screenwidth()
    screen_height = splash.winfo_screenheight()

    x = (screen_width - width) // 2
    y = (screen_height - height) // 2

    splash.geometry(f"{width}x{height}+{x}+{y}")

    splash.attributes("-topmost", True)

    # APPLICATION LOGO

    if LOGO_PATH.is_file():

        image = Image.open(LOGO_PATH)

        image = image.resize(
            (110, 110),
            Image.Resampling.LANCZOS
        )

        photo = ImageTk.PhotoImage(image)

        logo = tk.Label(
            splash,
            image=photo,
            bg="#0F172A"
        )

        logo.image = photo

        logo.pack(pady=(30, 5))

    # APPLICATION NAME

    tk.Label(
        splash,
        text="RentEase",
        font=("Segoe UI", 36, "bold"),
        bg="#0F172A",
        fg="#8AE0E3"
    ).pack()

    # TAGLINE

    tk.Label(
        splash,
        text="Split Smart. Live Easy.",
        font=("Segoe UI", 13),
        bg="#0F172A",
        fg="#94A3B8"
    ).pack(pady=5)

    # PROGRESS BAR

    progress_canvas = tk.Canvas(
        splash,
        width=350,
        height=12,
        bg="#334155",
        highlightthickness=0
    )

    progress_canvas.pack(pady=(25, 10))

    progress_bar = progress_canvas.create_rectangle(
        0, 0, 0, 12,
        fill="#8AE0E3",
        outline=""
    )

    # LOADING STATUS

    loading_label = tk.Label(
        splash,
        text="Starting RentEase...",
        font=("Segoe UI", 11),
        bg="#0F172A",
        fg="#94A3B8"
    )

    loading_label.pack()

    # VERSION

    tk.Label(
        splash,
        text="VERSION 1.0",
        font=("Segoe UI", 10),
        bg="#0F172A",
        fg="#64748B"
    ).pack(pady=15)

    # LOADING ANIMATION

    def animate_loading(progress=0):

        progress_canvas.coords(
            progress_bar,
            0, 0,
            350 * progress / 100,
            12
        )

        if progress < 30:

            message = "Starting RentEase..."

        elif progress < 60:

            message = "Preparing dashboard..."

        elif progress < 90:

            message = "Almost ready..."

        else:

            message = "Ready to launch!"

        loading_label.config(
            text=f"{message} {progress}%"
        )

        if progress < 100:

            splash.after(
                25,
                lambda: animate_loading(progress + 1)
            )

        else:

            splash.after(300, launch_app)

    def launch_app():

        splash.destroy()

        root.deiconify()

        root.lift()

    animate_loading()


show_splash()


root.mainloop()
