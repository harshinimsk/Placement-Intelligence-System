import tkinter as tk
from tkinter import ttk, messagebox

from utils.data_manager import DataManager
from utils.theme import apply_dark_theme

from tabs.home_tab import HomeTab
from tabs.dataset_tab import DatasetOverviewTab
from tabs.visual_tab import VisualAnalyticsTab
from tabs.prediction_tab import PredictionTab
from tabs.insights_tab import InsightsTab


class PlacementIntelligenceApp(tk.Tk):
    # Main application window

    def __init__(self):
        super().__init__()

        self.title("Placement Intelligence System")
        self.geometry("1200x740")
        self.minsize(1050, 650)

        # Shared data across tabs
        self.data_manager = DataManager()

        # Apply a simple dark theme
        apply_dark_theme(self)

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=(14, 10))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        title = ttk.Label(header, text="Placement Intelligence System", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w")

        subtitle = ttk.Label(
            header,
            text="Predictive analytics + visualization for student placement datasets",
            style="SubTitle.TLabel",
        )
        subtitle.grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)

        # Tabs
        self.home_tab = HomeTab(self.notebook)
        self.dataset_tab = DatasetOverviewTab(self.notebook, self.data_manager, on_data_loaded=self.on_data_loaded)
        self.visual_tab = VisualAnalyticsTab(self.notebook, self.data_manager)
        self.prediction_tab = PredictionTab(self.notebook, self.data_manager, on_model_trained=self.on_model_trained)
        self.insights_tab = InsightsTab(self.notebook, self.data_manager)

        self.notebook.add(self.home_tab, text="Home")
        self.notebook.add(self.dataset_tab, text="Dataset Overview")
        self.notebook.add(self.visual_tab, text="Visual Analytics")
        self.notebook.add(self.prediction_tab, text="Prediction")
        self.notebook.add(self.insights_tab, text="Insights")

        self._set_tabs_enabled(data_ready=False)

    def _set_tabs_enabled(self, data_ready: bool):
        # Home + dataset always enabled
        self.notebook.tab(0, state="normal")
        self.notebook.tab(1, state="normal")

        state = "normal" if data_ready else "disabled"
        self.notebook.tab(2, state=state)
        self.notebook.tab(3, state=state)
        self.notebook.tab(4, state=state)

    def on_data_loaded(self):
        # Called after user loads dataset successfully
        if self.data_manager.df is None or self.data_manager.df.empty:
            messagebox.showwarning("Dataset", "Dataset is empty or not loaded correctly.")
            self._set_tabs_enabled(False)
            return

        self._set_tabs_enabled(True)

        # Refresh dependent tabs
        self.visual_tab.refresh()
        self.prediction_tab.refresh()
        self.insights_tab.refresh()

        self.notebook.select(2)

    def on_model_trained(self):
        # Called after model training to refresh insights
        self.insights_tab.refresh()


if __name__ == "__main__":
    app = PlacementIntelligenceApp()
    app.mainloop()
