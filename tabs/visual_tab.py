import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.plot_utils import auto_dashboard_figure, single_plot_figure


class VisualAnalyticsTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.data_manager = data_manager

        self.canvas_selected = None
        self.canvas_dashboard = None

        self.plot_type = tk.StringVar(value="Bar")
        self.xcol = tk.StringVar(value="")
        self.ycol = tk.StringVar(value="")

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        controls = ttk.LabelFrame(self, text="Plot Controls", padding=10)
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(controls, text="Plot type:").grid(row=0, column=0, sticky="w")
        ttk.Combobox(
            controls,
            textvariable=self.plot_type,
            values=["Bar", "Pie", "Histogram", "Scatter", "Heatmap"],
            state="readonly",
            width=18
        ).grid(row=0, column=1, padx=8, sticky="w")

        ttk.Label(controls, text="X column:").grid(row=0, column=2, sticky="w")
        self.x_combo = ttk.Combobox(controls, textvariable=self.xcol, values=[], width=22)
        self.x_combo.grid(row=0, column=3, padx=8, sticky="w")

        ttk.Label(controls, text="Y column:").grid(row=0, column=4, sticky="w")
        self.y_combo = ttk.Combobox(controls, textvariable=self.ycol, values=[], width=22)
        self.y_combo.grid(row=0, column=5, padx=8, sticky="w")

        ttk.Button(controls, text="Update Selected Plot", command=self.update_selected_plot).grid(row=0, column=6, padx=8)
        ttk.Button(controls, text="Refresh Dashboard", command=self.refresh).grid(row=0, column=7)

        self.paned = ttk.Panedwindow(self, orient=tk.VERTICAL)
        self.paned.grid(row=1, column=0, sticky="nsew")

        self.selected_frame = ttk.LabelFrame(self.paned, text="Selected Plot", padding=8)
        self.dashboard_frame = ttk.LabelFrame(self.paned, text="Auto Dashboard", padding=8)

        self.paned.add(self.selected_frame, weight=1)
        self.paned.add(self.dashboard_frame, weight=2)

    def refresh(self):
        df = self.data_manager.df
        if df is None or df.empty:
            return

        cols = list(df.columns)
        self.x_combo["values"] = [""] + cols
        self.y_combo["values"] = [""] + cols

        fig_dash = auto_dashboard_figure(df, target_col=self.data_manager.target_col)
        self._draw_dashboard(fig_dash)

        self.update_selected_plot(silent=True)

    def update_selected_plot(self, silent=False):
        df = self.data_manager.df
        if df is None or df.empty:
            if not silent:
                messagebox.showwarning("Visuals", "Load a dataset first.")
            return

        ptype = self.plot_type.get()
        x = self.xcol.get().strip() or None
        y = self.ycol.get().strip() or None

        fig = single_plot_figure(df, ptype, xcol=x, ycol=y, target_col=self.data_manager.target_col)
        self._draw_selected(fig)

    def _draw_selected(self, fig):
        for w in self.selected_frame.winfo_children():
            w.destroy()

        self.canvas_selected = FigureCanvasTkAgg(fig, master=self.selected_frame)
        self.canvas_selected.draw()
        self.canvas_selected.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _draw_dashboard(self, fig):
        for w in self.dashboard_frame.winfo_children():
            w.destroy()

        self.canvas_dashboard = FigureCanvasTkAgg(fig, master=self.dashboard_frame)
        self.canvas_dashboard.draw()
        self.canvas_dashboard.get_tk_widget().pack(fill=tk.BOTH, expand=True)
