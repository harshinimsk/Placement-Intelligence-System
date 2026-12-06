import tkinter as tk
from tkinter import ttk, messagebox

from utils.data_manager import DataManager
from utils.theme import apply_theme, COLORS

from tabs.home_tab import HomeTab
from tabs.dataset_tab import DatasetOverviewTab
from tabs.visual_tab import VisualAnalyticsTab
from tabs.prediction_tab import PredictionTab
from tabs.insights_tab import InsightsTab

NAV_ITEMS = [
    ("\u2302",  "Home",              "home"),
    ("\u2637",  "Dataset Overview",  "dataset"),
    ("\u2609",  "Visual Analytics",  "visual"),
    ("\u2316",  "Prediction",        "prediction"),
    ("\u2261",  "Insights",          "insights"),
]

SIDEBAR_FIXED = 220


class PlacementIntelligenceApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Placement Intelligence System")
        self.geometry("1340x800")
        self.minsize(1100, 700)

        self.data_manager = DataManager()
        apply_theme(self)

        self._active_page = "home"
        self._sidebar_open = True
        self._nav_rows = []

        self._build_ui()

        # Auto-load data after UI is built
        self.after(100, self._load_data)

    def _load_data(self):
        try:
            self.data_manager.load_and_preprocess()
            # Refresh tabs that need data
            self.dataset_tab.refresh()
            self.visual_tab.refresh()
            self.prediction_tab.refresh()
            self.insights_tab.refresh()
            self.home_tab.refresh(self.data_manager)
        except Exception as e:
            messagebox.showerror("Data Load Error",
                                 f"Failed to load datasets.\n\n{e}")

    def _build_ui(self):
        C = COLORS
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # ── Sidebar ─────────────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=C["panel"], width=SIDEBAR_FIXED)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        self._glow = tk.Frame(self.sidebar, bg=C["glow"], width=2)
        self._glow.pack(side=tk.RIGHT, fill="y")

        inner_sb = tk.Frame(self.sidebar, bg=C["panel"])
        inner_sb.pack(side=tk.LEFT, fill="both", expand=True)

        # Logo
        brand = tk.Frame(inner_sb, bg=C["panel"])
        brand.pack(fill="x", pady=(14, 20))

        self.logo_lbl = tk.Label(brand, text="\U0001F393",
                                 font=("Segoe UI", 18),
                                 bg="#ffffff", fg=C["primary"],
                                 width=2, height=1)
        self.logo_lbl.pack(side=tk.LEFT, padx=(10, 8))

        self.brand_text = tk.Label(brand, text="Placement IQ",
                                   font=("Segoe UI", 11, "bold"),
                                   bg=C["panel"], fg="#f4f7fb",
                                   justify="left")
        self.brand_text.pack(side=tk.LEFT, padx=(0, 8))

        # Nav rows
        for icon_char, label, key in NAV_ITEMS:
            row_frm = tk.Frame(inner_sb, bg=C["panel"], cursor="hand2")
            row_frm.pack(fill="x", pady=1)

            icon_lbl = tk.Label(row_frm, text=icon_char,
                                font=("Segoe UI", 15),
                                bg=C["panel"], fg=C["muted"],
                                width=3, anchor="center")
            icon_lbl.pack(side=tk.LEFT, padx=(6, 0), pady=8)

            text_lbl = tk.Label(row_frm, text=label,
                                font=("Segoe UI", 10),
                                bg=C["panel"], fg=C["muted"],
                                anchor="w")
            text_lbl.pack(side=tk.LEFT, padx=(4, 10), pady=8)

            self._nav_rows.append((row_frm, icon_lbl, text_lbl, key))

            for widget in (row_frm, icon_lbl, text_lbl):
                widget.bind("<Button-1>", lambda e, k=key: self._navigate(k))

        # Bottom label
        tk.Label(inner_sb, text="Built with Python + Tkinter",
                 font=("Segoe UI", 7), bg=C["panel"],
                 fg=C["muted"]).pack(side=tk.BOTTOM, pady=(0, 12))

        # ── Content area ────────────────────────────────────────
        content = tk.Frame(self, bg=C["bg"])
        content.grid(row=0, column=1, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(1, weight=1)

        header = tk.Frame(content, bg=C["panel"], height=48)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.columnconfigure(0, weight=1)

        hdr_inner = tk.Frame(header, bg=C["panel"])
        hdr_inner.pack(fill="x", padx=20)

        self.page_title_var = tk.StringVar(value="Home")
        tk.Label(hdr_inner, textvariable=self.page_title_var,
                 font=("Segoe UI", 13, "bold"), bg=C["panel"],
                 fg="#ffffff").pack(side=tk.LEFT, pady=10)

        tk.Label(hdr_inner, text="Placement Intelligence System",
                 font=("Segoe UI", 9), bg=C["panel"],
                 fg=C["muted"]).pack(side=tk.RIGHT, pady=10)

        tk.Frame(content, bg=C["primary"], height=2).grid(
            row=0, column=0, sticky="sew")

        self.page_container = tk.Frame(content, bg=C["bg"])
        self.page_container.grid(row=1, column=0, sticky="nsew", padx=14, pady=10)
        self.page_container.columnconfigure(0, weight=1)
        self.page_container.rowconfigure(0, weight=1)

        # ── Create pages ────────────────────────────────────────
        self.pages = {}

        self.home_tab = HomeTab(self.page_container)
        self.dataset_tab = DatasetOverviewTab(self.page_container, self.data_manager)
        self.visual_tab = VisualAnalyticsTab(self.page_container, self.data_manager)
        self.prediction_tab = PredictionTab(self.page_container, self.data_manager)
        self.insights_tab = InsightsTab(self.page_container, self.data_manager)

        self.pages["home"]       = self.home_tab
        self.pages["dataset"]    = self.dataset_tab
        self.pages["visual"]     = self.visual_tab
        self.pages["prediction"] = self.prediction_tab
        self.pages["insights"]   = self.insights_tab

        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self._navigate("home")

    def _expand_sidebar(self):
        return

    def _collapse_sidebar(self):
        return

    def _navigate(self, key):
        C = COLORS
        self._active_page = key
        self.pages[key].tkraise()

        title_map = {k: label for _, label, k in NAV_ITEMS}
        self.page_title_var.set(title_map.get(key, ""))

        for row_frm, icon_lbl, text_lbl, rk in self._nav_rows:
            if rk == key:
                row_frm.configure(bg=C["primary_dim"])
                icon_lbl.configure(bg=C["primary_dim"], fg="#ffffff")
                text_lbl.configure(bg=C["primary_dim"], fg="#ffffff")
            else:
                row_frm.configure(bg=C["panel"])
                icon_lbl.configure(bg=C["panel"], fg=C["muted"])
                text_lbl.configure(bg=C["panel"], fg=C["muted"])


if __name__ == "__main__":
    app = PlacementIntelligenceApp()
    app.mainloop()
