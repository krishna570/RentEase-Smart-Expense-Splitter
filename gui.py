
import tkinter as tk
from tkinter import messagebox, ttk
import math
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "rent_bills.db"

# =====================================
# 1. MAIN WINDOW
# =====================================

root = tk.Tk()
root.title("RentEase - Smart Expense Splitter")
root.geometry("1150x750")
root.minsize(1000, 650)
root.configure(bg="#0F172A")

# =====================================
# 2. HEADING
# =====================================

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
# 20. BILL HISTORY WINDOW
# =====================================

def view_history():

    history_window = tk.Toplevel(root)

    history_window.title("RentEase - Bill History")
    history_window.geometry("1100x600")
    history_window.configure(bg="#0F172A")

    history_heading = tk.Label(
        history_window,
        text="Bill History",
        font=("Segoe UI", 28, "bold"),
        bg="#0F172A",
        fg="#8AE0E3"
    )

    history_heading.pack(pady=20)

    # =================================
    # DARK THEME TABLE STYLING
    # =================================

    style = ttk.Style(history_window)

    style.theme_use("clam")

    style.configure(
        "History.Treeview",
        background="#1E293B",
        foreground="#F8FAFC",
        fieldbackground="#1E293B",
        rowheight=38,
        font=("Segoe UI", 11),
        borderwidth=0
    )

    style.configure(
        "History.Treeview.Heading",
        background="#334155",
        foreground="#8AE0E3",
        font=("Segoe UI", 11, "bold"),
        relief="flat"
    )

    style.map(
        "History.Treeview",
        background=[("selected", "#0891B2")],
        foreground=[("selected", "white")]
    )

    style.map(
        "History.Treeview.Heading",
        background=[("active", "#475569")]
    )

    # =================================
    # TABLE COLUMNS
    # =================================

    columns = (
        "ID",
        "Rent",
        "Food",
        "Units",
        "Charge",
        "Persons",
        "Total",
        "Per Person",
        "Date"
    )

    table_frame = tk.Frame(
        history_window,
        bg="#0F172A"
    )

    table_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="History.Treeview"
    )

    for column in columns:

        tree.heading(column, text=column)

        tree.column(
            column,
            width=100,
            anchor="center"
        )

    tree.column("ID", width=50)
    tree.column("Date", width=190)

    # Vertical scrollbar

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    tree.pack(
        fill="both",
        expand=True
    )

    # =================================
    # FETCH SQLITE RECORDS
    # =================================

    if not DB_PATH.is_file():

        messagebox.showerror(
            "Database Error",
            "Database file not found.",
            parent=history_window
        )

        return

    try:

        with closing(sqlite3.connect(DB_PATH)) as conn:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    id,
                    rent,
                    food,
                    electricity_units,
                    charge_per_units,
                    person,
                    total_bill,
                    per_person,
                    created_at
                FROM bills
                ORDER BY id DESC
            """)

            records = cursor.fetchall()

            for record in records:

                tree.insert(
                    "",
                    tk.END,
                    values=record
                )

    except sqlite3.Error as error:

        messagebox.showerror(
            "Database Error",
            str(error),
            parent=history_window
        )

# =====================================
# 21. VIEW HISTORY BUTTON
# =====================================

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

root.mainloop()
