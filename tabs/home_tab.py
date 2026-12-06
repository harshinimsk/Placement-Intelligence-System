import tkinter as tk
from tkinter import ttk
from utils.theme import COLORS


class HomeTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=16)
        self._build()

    def _build(self):
        C = COLORS
        self.columnconfigure(0, weight=1)

        # ── Gradient hero banner ─────────────────────────────────
        hero = tk.Canvas(self, height=110, highlightthickness=0, bd=0,
                         bg=C["bg"])
        hero.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        def _draw_hero(event=None):
            hero.delete("all")
            w = max(hero.winfo_width(), 1)
            h = 110
            for i in range(h):
                t = i / max(h - 1, 1)
                rv = int(0x26 - (0x26 - 0x16) * t)
                gv = int(0x22 - (0x22 - 0x12) * t)
                bv = int(0x22 - (0x22 - 0x12) * t)
                color = f"#{rv:02x}{gv:02x}{bv:02x}"
                hero.create_line(0, i, w, i, fill=color)
            hero.create_line(0, h - 1, w, h - 1,
                             fill=C["primary"], width=2)
            cx = w / 2
            hero.create_text(
                cx, 40,
                text="\U0001F393 Multi-Factor Placement Intelligence System",
                font=("Segoe UI", 20, "bold"), fill="#ffffff")
            hero.create_text(
                cx, 74,
                text="Predictive Analytics for Campus Placement Outcomes",
                font=("Segoe UI", 11), fill="#888888")

        hero.bind("<Configure>", _draw_hero)

        # ── Quick stats ──────────────────────────────────────────
        stats_row = tk.Frame(self, bg=C["bg"])
        stats_row.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        for i in range(4):
            stats_row.columnconfigure(i, weight=1)

        self._stat_labels = {}
        for i, (label, val) in enumerate([
            ("Total Students", "900"),
            ("Datasets Analysed", "3"),
            ("Prediction Mode", "Live"),
            ("Placement Rate", "—"),
        ]):
            frm = tk.Frame(stats_row, bg=C["card2"],
                           highlightbackground=C["border"], highlightthickness=1)
            frm.grid(row=0, column=i, sticky="nsew", padx=4)

            tk.Label(frm, text=label, font=("Segoe UI", 9),
                     bg=C["card2"], fg=C["muted"]).pack(padx=14, pady=(10, 2))
            lbl = tk.Label(frm, text=val, font=("Segoe UI", 16, "bold"),
                           bg=C["card2"], fg=C["primary"])
            lbl.pack(padx=14, pady=(0, 10))
            self._stat_labels[label] = lbl

        # ── Two-column layout ────────────────────────────────────
        cols = tk.Frame(self, bg=C["bg"])
        cols.grid(row=2, column=0, sticky="nsew")
        cols.columnconfigure(0, weight=1)
        cols.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        # LEFT: Description + Objectives
        left = tk.Frame(cols, bg=C["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self._section_header(left, "Project Description", 0)
        desc_box = tk.Frame(left, bg=C["info_bg"],
                            highlightbackground=C["border"], highlightthickness=1)
        desc_box.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        tk.Label(desc_box,
                 text="This dashboard provides a comprehensive, data-driven approach\n"
                      "to predicting campus placement outcomes. By combining three\n"
                      "diverse real-world datasets and a suite of ML algorithms, it\n"
                      "surfaces the key factors that determine placement — and turns\n"
                      "those insights into actionable recommendations.",
                 font=("Segoe UI", 9), bg=C["info_bg"], fg=C["fg"],
                 justify="left", wraplength=420).pack(padx=16, pady=14, anchor="w")

        self._section_header(left, "Objectives", 2)
        objectives = [
            "1. Analyse multi-dimensional student profiles across 3 datasets",
            "2. Apply EDA to uncover hidden placement patterns",
            "3. Train & compare Logistic Regression, Decision Tree, Random Forest",
            "4. Deliver real-time prediction with probability scores",
            "5. Generate personalised improvement recommendations",
        ]
        obj_box = tk.Frame(left, bg=C["card"],
                           highlightbackground=C["border"], highlightthickness=1)
        obj_box.grid(row=3, column=0, sticky="ew")
        for o in objectives:
            tk.Label(obj_box, text=o, font=("Segoe UI", 9),
                     bg=C["card"], fg=C["fg"], anchor="w").pack(
                         anchor="w", padx=16, pady=2)
        tk.Label(obj_box, text="", bg=C["card"]).pack(pady=4)

        # RIGHT: Datasets + Tech
        right = tk.Frame(cols, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self._section_header(right, "Datasets Used", 0)
        datasets = [
            ("Student Placement Dataset",
             "300 students \u00b7 10 features \u00b7 CGPA, skills, aptitude, extra-curriculars"),
            ("Campus Recruitment Dataset",
             "300 records \u00b7 14 features \u00b7 academic scores, work experience, salary"),
            ("Placement Prediction Dataset",
             "300 records \u00b7 12 features \u00b7 certifications, hackathons, backlogs"),
        ]
        for idx, (name, desc) in enumerate(datasets):
            db = tk.Frame(right, bg=C["info_bg"],
                          highlightbackground=C["border"], highlightthickness=1)
            db.grid(row=idx + 1, column=0, sticky="ew", pady=(0, 4))
            tk.Label(db, text=f"\U0001F4C1 {name}", font=("Segoe UI", 9, "bold"),
                     bg=C["info_bg"], fg=C["primary"]).pack(anchor="w", padx=14, pady=(8, 0))
            tk.Label(db, text=desc, font=("Segoe UI", 8),
                     bg=C["info_bg"], fg=C["fg"]).pack(anchor="w", padx=14, pady=(2, 8))


    def _section_header(self, parent, text, row):
        C = COLORS
        lbl = tk.Label(parent, text=text, font=("Segoe UI", 13, "bold"),
                       bg=C["bg"], fg=C["primary"])
        lbl.grid(row=row, column=0, sticky="w", pady=(8, 4))

    def refresh(self, data_manager):
        sp = data_manager.sp_proc
        if sp is not None:
            rate = f"{sp['Placed'].mean() * 100:.1f}%"
            self._stat_labels["Placement Rate"].configure(text=rate)
