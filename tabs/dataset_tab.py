import tkinter as tk
from tkinter import ttk
import pandas as pd

from utils.theme import COLORS


class DatasetOverviewTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.dm = data_manager
        self._build_ui()

    def _build_ui(self):
        C = COLORS
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(3, weight=1)

        # ── Dataset selector (card) ─────────────────────────────
        top = tk.Frame(self, bg=C["card"], highlightbackground=C["border"],
                       highlightthickness=1)
        top.grid(row=0, column=0, sticky="ew")

        ti = tk.Frame(top, bg=C["card"])
        ti.pack(fill="x", padx=14, pady=10)

        tk.Label(ti, text="Select a Dataset to Explore:",
                 font=("Segoe UI", 10, "bold"), bg=C["card"],
                 fg=C["fg"]).pack(side=tk.LEFT)

        self.ds_var = tk.StringVar(value="Student Placement Dataset")
        self.ds_combo = ttk.Combobox(
            ti, textvariable=self.ds_var,
            values=["Student Placement Dataset",
                    "Campus Recruitment Dataset",
                    "Placement Prediction Dataset"],
            state="readonly", width=35)
        self.ds_combo.pack(side=tk.LEFT, padx=(10, 0))
        self.ds_combo.bind("<<ComboboxSelected>>", lambda e: self._on_select())

        # ── Metrics row ─────────────────────────────────────────
        info = tk.Frame(self, bg=C["bg"])
        info.grid(row=1, column=0, sticky="ew", pady=(10, 10))
        for i in range(3):
            info.columnconfigure(i, weight=1)

        self._metric_labels = {}
        for i, label in enumerate(["Rows", "Columns", "Missing Values"]):
            frm = tk.Frame(info, bg=C["card2"],
                           highlightbackground=C["border"], highlightthickness=1)
            frm.grid(row=0, column=i, sticky="ew", padx=3)
            tk.Label(frm, text=label, font=("Segoe UI", 9),
                     bg=C["card2"], fg=C["muted"]).pack(padx=10, pady=(8, 2))
            vlbl = tk.Label(frm, text="—", font=("Segoe UI", 14, "bold"),
                            bg=C["card2"], fg=C["primary"])
            vlbl.pack(padx=10, pady=(0, 8))
            self._metric_labels[label] = vlbl

        # ── Treeview table ──────────────────────────────────────
        table_box = ttk.LabelFrame(self, text="  Dataset Preview  ", padding=6)
        table_box.grid(row=2, column=0, sticky="nsew")
        table_box.columnconfigure(0, weight=1)
        table_box.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_box, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        ys = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        ys.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=ys.set)
        xs = ttk.Scrollbar(table_box, orient="horizontal", command=self.tree.xview)
        xs.grid(row=1, column=0, sticky="ew")
        self.tree.configure(xscrollcommand=xs.set)

        # ── Statistics text ─────────────────────────────────────
        stats_box = ttk.LabelFrame(self, text="  Descriptive Statistics  ", padding=6)
        stats_box.grid(row=3, column=0, sticky="nsew", pady=(10, 0))
        stats_box.columnconfigure(0, weight=1)
        stats_box.rowconfigure(0, weight=1)

        self.stats_text = tk.Text(stats_box, height=10, wrap="none",
                                  bg=C["card"], fg=C["fg"],
                                  insertbackground=C["accent"],
                                  selectbackground=C["primary"],
                                  font=("Consolas", 9),
                                  relief="flat", bd=0)
        self.stats_text.grid(row=0, column=0, sticky="nsew")
        sy = ttk.Scrollbar(stats_box, orient="vertical", command=self.stats_text.yview)
        sy.grid(row=0, column=1, sticky="ns")
        self.stats_text.configure(yscrollcommand=sy.set)
        sx = ttk.Scrollbar(stats_box, orient="horizontal", command=self.stats_text.xview)
        sx.grid(row=1, column=0, sticky="ew")
        self.stats_text.configure(xscrollcommand=sx.set)

    def refresh(self):
        self._on_select()

    def _on_select(self):
        name = self.ds_var.get()
        if not self.dm.loaded or name not in self.dm.raw_dfs:
            return
        df = self.dm.raw_dfs[name]
        r, c = df.shape
        miss = int(df.isnull().sum().sum())
        self._metric_labels["Rows"].configure(text=str(r))
        self._metric_labels["Columns"].configure(text=str(c))
        self._metric_labels["Missing Values"].configure(text=str(miss))
        self._fill_table(df)
        self._fill_stats(df)

    def _fill_table(self, df):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(df.columns)
        for col in df.columns:
            self.tree.heading(col, text=str(col))
            self.tree.column(col, width=120, anchor="w")
        for _, row in df.head(200).iterrows():
            vals = ["" if pd.isna(row.get(c, "")) else str(row.get(c, ""))
                    for c in df.columns]
            self.tree.insert("", "end", values=vals)

    def _fill_stats(self, df):
        self.stats_text.delete("1.0", tk.END)
        try:
            desc = df.describe(include="all").transpose()
            self.stats_text.insert(tk.END, desc.to_string())
        except Exception as e:
            self.stats_text.insert(tk.END, f"Error: {e}")
