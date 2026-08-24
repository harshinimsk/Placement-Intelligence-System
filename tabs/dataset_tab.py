import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd


class DatasetOverviewTab(ttk.Frame):
    def __init__(self, parent, data_manager, on_data_loaded=None):
        super().__init__(parent, padding=10)
        self.data_manager = data_manager
        self.on_data_loaded = on_data_loaded

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(3, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(1, weight=1)

        ttk.Button(top, text="Load CSV", command=self.load_csv).grid(row=0, column=0, sticky="w")
        self.file_var = tk.StringVar(value="No file loaded")
        ttk.Label(top, textvariable=self.file_var).grid(row=0, column=1, sticky="w", padx=10)

        info = ttk.LabelFrame(self, text="Dataset Info", padding=10)
        info.grid(row=1, column=0, sticky="ew", pady=(10, 10))
        info.columnconfigure(0, weight=1)

        self.shape_var = tk.StringVar(value="Rows: -    Columns: -")
        ttk.Label(info, textvariable=self.shape_var).grid(row=0, column=0, sticky="w")

        self.cols_var = tk.StringVar(value="Columns: -")
        ttk.Label(info, textvariable=self.cols_var, wraplength=1050).grid(row=1, column=0, sticky="w", pady=(6, 0))

        table_box = ttk.LabelFrame(self, text="Dataset Preview (first 200 rows)", padding=8)
        table_box.grid(row=2, column=0, sticky="nsew")
        table_box.columnconfigure(0, weight=1)
        table_box.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_box, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        yscroll = ttk.Scrollbar(table_box, orient="vertical", command=self.tree.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=yscroll.set)

        xscroll = ttk.Scrollbar(table_box, orient="horizontal", command=self.tree.xview)
        xscroll.grid(row=1, column=0, sticky="ew")
        self.tree.configure(xscrollcommand=xscroll.set)

        stats_box = ttk.LabelFrame(self, text="Basic Statistics", padding=8)
        stats_box.grid(row=3, column=0, sticky="nsew", pady=(10, 0))
        stats_box.columnconfigure(0, weight=1)
        stats_box.rowconfigure(0, weight=1)

        self.stats_text = tk.Text(stats_box, height=10, wrap="word", bg="#252526", fg="#e6e6e6", insertbackground="#e6e6e6")
        self.stats_text.grid(row=0, column=0, sticky="nsew")

        sy = ttk.Scrollbar(stats_box, orient="vertical", command=self.stats_text.yview)
        sy.grid(row=0, column=1, sticky="ns")
        self.stats_text.configure(yscrollcommand=sy.set)

    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select a CSV file",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not path:
            return

        try:
            df = pd.read_csv(path)
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not read CSV file.\n\n{e}")
            return

        if df is None or df.empty:
            messagebox.showwarning("Dataset", "The selected CSV is empty.")
            return

        self.data_manager.set_dataframe(df, path)
        self.file_var.set(path.split("/")[-1])

        self._update_info()
        self._fill_table()
        self._fill_stats()

        if self.on_data_loaded:
            self.on_data_loaded()

    def _update_info(self):
        df = self.data_manager.df
        r, c = df.shape
        self.shape_var.set(f"Rows: {r}    Columns: {c}")
        self.cols_var.set("Columns: " + ", ".join([str(x) for x in df.columns]))

    def _fill_table(self):
        df = self.data_manager.df

        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(df.columns)

        for col in df.columns:
            self.tree.heading(col, text=str(col))
            self.tree.column(col, width=130, anchor="w")

        preview = df.head(200)
        for _, row in preview.iterrows():
            values = []
            for c in df.columns:
                v = row.get(c, "")
                values.append("" if pd.isna(v) else str(v))
            self.tree.insert("", "end", values=values)

    def _fill_stats(self):
        df = self.data_manager.df
        self.stats_text.delete("1.0", tk.END)

        try:
            desc = df.describe(include="all").transpose()
            self.stats_text.insert(tk.END, desc.to_string())
        except Exception as e:
            self.stats_text.insert(tk.END, f"Could not compute statistics.\n{e}")
