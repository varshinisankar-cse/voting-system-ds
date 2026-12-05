
import tkinter as tk
from tkinter import ttk
from db_manager import get_connection


# ---------------- COLORS ----------------

BG = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
PURPLE = "#7C3AED"
ORANGE = "#D97706"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"


# ---------------- DATABASE ----------------

def fetch_data():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM voters")
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM voters WHERE has_voted = TRUE"
        )
        voted = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM candidates")
        candidate_count = cursor.fetchone()[0]

        cursor.execute(
            "SELECT name, party, votes FROM candidates ORDER BY votes DESC"
        )
        candidates = cursor.fetchall()

        cursor.execute(
            "SELECT voter_id, name, has_voted FROM voters ORDER BY voter_id"
        )
        voters = cursor.fetchall()

        cursor.execute(
            "SELECT entry FROM audit_log ORDER BY id DESC"
        )
        audit = cursor.fetchall()

        return total, voted, candidate_count, candidates, voters, audit

    finally:
        cursor.close()
        conn.close()


# ---------------- WINDOW ----------------

root = tk.Tk()
root.title("Voting System | Admin Dashboard")
root.geometry("1250x850")
root.minsize(950, 650)
root.configure(bg=BG)


# ---------------- STYLE ----------------

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=32,
    fieldbackground=WHITE,
    font=("Segoe UI", 10),
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background="#E8EEF8",
    foreground=NAVY,
    font=("Segoe UI", 10, "bold"),
    padding=10
)

style.map(
    "Treeview",
    background=[("selected", "#DBEAFE")],
    foreground=[("selected", NAVY)]
)

style.configure(
    "Vertical.TScrollbar",
    background="#CBD5E1",
    troughcolor=BG,
    borderwidth=0
)


# ---------------- HEADER ----------------

header = tk.Frame(root, bg=NAVY, height=100)
header.pack(fill="x")
header.pack_propagate(False)

header_left = tk.Frame(header, bg=NAVY)
header_left.pack(side="left", padx=30, pady=18)

tk.Label(
    header_left,
    text="VOTING SYSTEM",
    font=("Segoe UI", 23, "bold"),
    bg=NAVY,
    fg=WHITE
).pack(anchor="w")

tk.Label(
    header_left,
    text="Election Monitoring & Results Dashboard",
    font=("Segoe UI", 10),
    bg=NAVY,
    fg="#CBD5E1"
).pack(anchor="w")


status_label = tk.Label(
    header,
    text="● CONNECTING",
    font=("Segoe UI", 10, "bold"),
    bg=NAVY,
    fg="#FBBF24"
)
status_label.pack(side="right", padx=30)


# ---------------- STATISTIC CARDS ----------------

stats_frame = tk.Frame(root, bg=BG)
stats_frame.pack(fill="x", padx=25, pady=22)

stats_frame.grid_columnconfigure(
    (0, 1, 2, 3), weight=1, uniform="cards"
)


def create_card(column, title, color):
    card = tk.Frame(
        stats_frame,
        bg=WHITE,
        highlightbackground="#E2E8F0",
        highlightthickness=1
    )

    card.grid(
        row=0,
        column=column,
        padx=8,
        sticky="nsew",
        ipady=10
    )

    tk.Frame(card, bg=color, height=5).pack(fill="x")

    tk.Label(
        card,
        text=title,
        font=("Segoe UI", 11),
        bg=WHITE,
        fg=MUTED
    ).pack(anchor="w", padx=17, pady=(12, 3))

    value = tk.Label(
        card,
        text="0",
        font=("Segoe UI", 27, "bold"),
        bg=WHITE,
        fg=color
    )
    value.pack(anchor="w", padx=17, pady=(0, 10))

    return value


total_value = create_card(0, "TOTAL VOTERS", BLUE)
voted_value = create_card(1, "VOTES CAST", GREEN)
candidate_value = create_card(2, "CANDIDATES", PURPLE)
pending_value = create_card(3, "PENDING VOTES", ORANGE)


# ---------------- MAIN CONTENT ----------------

main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=25, pady=5)

main.grid_columnconfigure(0, weight=1)
main.grid_columnconfigure(1, weight=1)
main.grid_rowconfigure(0, weight=1)


# ---------------- PANEL HELPER ----------------

def create_panel(parent, title):
    panel = tk.Frame(
        parent,
        bg=WHITE,
        highlightbackground="#E2E8F0",
        highlightthickness=1
    )

    tk.Label(
        panel,
        text=title,
        font=("Segoe UI", 13, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(anchor="w", padx=18, pady=15)

    return panel


# ---------------- CANDIDATE RESULTS ----------------

candidate_panel = create_panel(
    main, "CANDIDATE VOTE RESULTS"
)
candidate_panel.grid(
    row=0, column=0, sticky="nsew", padx=(0, 10), pady=5
)

chart_frame = tk.Frame(candidate_panel, bg=WHITE)
chart_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

chart_canvas = tk.Canvas(
    chart_frame,
    bg=WHITE,
    highlightthickness=0
)

chart_scroll = ttk.Scrollbar(
    chart_frame,
    orient="vertical",
    command=chart_canvas.yview
)

chart_canvas.configure(yscrollcommand=chart_scroll.set)

chart_scroll.pack(side="right", fill="y")
chart_canvas.pack(side="left", fill="both", expand=True)


def draw_chart(candidates):
    chart_canvas.delete("all")

    width = max(chart_canvas.winfo_width(), 350)
    row_height = 85
    height = max(260, len(candidates) * row_height + 20)

    max_votes = max(
        [int(c[2]) for c in candidates] or [0]
    )
    max_votes = max(max_votes, 1)

    for i, (name, party, votes) in enumerate(candidates):
        y = 15 + i * row_height

        chart_canvas.create_text(
            10, y,
            text=name,
            anchor="nw",
            font=("Segoe UI", 11, "bold"),
            fill=TEXT
        )

        chart_canvas.create_text(
            10, y + 23,
            text=party,
            anchor="nw",
            font=("Segoe UI", 9),
            fill=MUTED
        )

        bar_x = 10
        bar_y = y + 48
        bar_width = max(width - 85, 100)

        chart_canvas.create_rectangle(
            bar_x, bar_y,
            bar_x + bar_width, bar_y + 13,
            fill="#E8EEF8",
            outline=""
        )

        actual_width = int(
            bar_width * int(votes) / max_votes
        )

        if int(votes) > 0:
            chart_canvas.create_rectangle(
                bar_x, bar_y,
                bar_x + actual_width, bar_y + 13,
                fill=BLUE,
                outline=""
            )

        chart_canvas.create_text(
            width - 12, bar_y + 6,
            text=str(votes),
            anchor="e",
            font=("Segoe UI", 10, "bold"),
            fill=NAVY
        )

    chart_canvas.configure(
        scrollregion=(0, 0, width, height)
    )


# ---------------- VOTER DETAILS ----------------

voter_panel = create_panel(main, "REGISTERED VOTERS")

voter_panel.grid(
    row=0, column=1, sticky="nsew", padx=(10, 0), pady=5
)

voter_table_frame = tk.Frame(voter_panel, bg=WHITE)
voter_table_frame.pack(
    fill="both", expand=True, padx=12, pady=(0, 12)
)

voter_table = ttk.Treeview(
    voter_table_frame,
    columns=("id", "name", "status"),
    show="headings"
)

voter_table.heading("id", text="VOTER ID")
voter_table.heading("name", text="NAME")
voter_table.heading("status", text="STATUS")

voter_table.column("id", width=100, anchor="center")
voter_table.column("name", width=130)
voter_table.column("status", width=120, anchor="center")

voter_scroll = ttk.Scrollbar(
    voter_table_frame,
    orient="vertical",
    command=voter_table.yview
)

voter_table.configure(yscrollcommand=voter_scroll.set)

voter_table.pack(side="left", fill="both", expand=True)
voter_scroll.pack(side="right", fill="y")

voter_table.tag_configure("voted", foreground=GREEN)
voter_table.tag_configure("pending", foreground=ORANGE)


# ---------------- AUDIT LOG ----------------

audit_panel = create_panel(root, "VOTING AUDIT HISTORY")
audit_panel.pack(
    fill="both", expand=True, padx=25, pady=12
)

audit_frame = tk.Frame(audit_panel, bg=WHITE)
audit_frame.pack(
    fill="both", expand=True, padx=12, pady=(0, 12)
)

audit_table = ttk.Treeview(
    audit_frame,
    columns=("activity",),
    show="headings"
)

audit_table.heading(
    "activity", text="RECORDED VOTING ACTIVITY"
)
audit_table.column("activity", width=1000)

audit_scroll = ttk.Scrollbar(
    audit_frame,
    orient="vertical",
    command=audit_table.yview
)

audit_table.configure(yscrollcommand=audit_scroll.set)

audit_table.pack(side="left", fill="both", expand=True)
audit_scroll.pack(side="right", fill="y")


# ---------------- REFRESH FUNCTION ----------------

def refresh_dashboard():
    try:
        total, voted, count, candidates, voters, audit = fetch_data()

        total_value.config(text=str(total))
        voted_value.config(text=str(voted))
        candidate_value.config(text=str(count))
        pending_value.config(text=str(total - voted))

        draw_chart(candidates)

        # Update voters
        for item in voter_table.get_children():
            voter_table.delete(item)

        for voter_id, name, has_voted in voters:
            status = "VOTED" if has_voted else "PENDING"

            voter_table.insert(
                "",
                "end",
                values=(voter_id, name, status),
                tags=("voted" if has_voted else "pending",)
            )

        # Update audit history
        for item in audit_table.get_children():
            audit_table.delete(item)

        for entry in audit:
            audit_table.insert(
                "", "end", values=(entry[0],)
            )

        status_label.config(
            text="● DATABASE CONNECTED",
            fg="#6EE7B7"
        )

    except Exception as e:
        status_label.config(
            text="● CONNECTION ERROR",
            fg="#FCA5A5"
        )
        print("Dashboard error:", e)

    # Automatically refresh every 5 seconds
    root.after(5000, refresh_dashboard)


# ---------------- START ----------------

root.after(300, refresh_dashboard)
root.mainloop()
