from tkinter import ttk


class HomeTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=16)
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Placement Intelligence System", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w")

        desc = (
            "This desktop application helps you explore student placement datasets and build a prediction model.\n\n"
            "Modules:\n"
            "• Dataset Overview: load CSV, preview table, show statistics\n"
            "• Visual Analytics: bar/pie/histogram/scatter/heatmap\n"
            "• Prediction: train ML model and predict placement\n"
            "• Insights: key findings + feature importance\n\n"
            "Quick Steps:\n"
            "1) Dataset Overview → Load a CSV file\n"
            "2) Visual Analytics → explore plots\n"
            "3) Prediction → train model and test predictions\n"
        )

        ttk.Label(self, text=desc, justify="left").grid(row=1, column=0, sticky="w", pady=(12, 0))

        ttk.Label(self, text="Tip: Use a dataset with a label column like 'Placed' / 'Status'.").grid(
            row=2, column=0, sticky="w", pady=(14, 0)
        )
