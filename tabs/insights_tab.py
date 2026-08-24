import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt


class InsightsTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.data_manager = data_manager
        self.canvas = None

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.LabelFrame(self, text="Key Findings", padding=8)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)

        self.text = tk.Text(left, wrap="word", bg="#252526", fg="#e6e6e6", insertbackground="#e6e6e6")
        self.text.grid(row=0, column=0, sticky="nsew")

        sy = ttk.Scrollbar(left, orient="vertical", command=self.text.yview)
        sy.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=sy.set)

        right = ttk.LabelFrame(self, text="Feature Importance & Trends", padding=8)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        self.plot_frame = ttk.Frame(right)
        self.plot_frame.grid(row=0, column=0, sticky="nsew")

        ttk.Button(self, text="Refresh", command=self.refresh).grid(row=1, column=1, sticky="e", pady=(10, 0))

    def refresh(self):
        df = self.data_manager.df
        if df is None or df.empty:
            return
        self._write_insights(df)
        self._draw_plots(df)

    def _write_insights(self, df):
        self.text.delete("1.0", tk.END)

        lines = []
        lines.append("Dataset Summary")
        lines.append(f"- Rows: {df.shape[0]}")
        lines.append(f"- Columns: {df.shape[1]}")

        target = self.data_manager.target_col
        if target in df.columns:
            vc = df[target].value_counts(dropna=True)
            lines.append("\nPlacement Distribution")
            lines.append(f"- Target column: {target}")
            lines.append(f"- Counts: {vc.to_dict()}")

        num_cols = df.select_dtypes(include=["number"]).columns.tolist()
        if num_cols:
            lines.append("\nNumeric Highlights")
            for c in num_cols[:4]:
                try:
                    lines.append(f"- {c}: mean={df[c].mean():.2f}, min={df[c].min():.2f}, max={df[c].max():.2f}")
                except Exception:
                    pass

        lines.append("\nModel")
        if self.data_manager.pipeline is None:
            lines.append("- Model not trained yet. Train a model in the Prediction tab.")
        else:
            lines.append(f"- Model: {self.data_manager.model_name}")
            if self.data_manager.accuracy is not None:
                lines.append(f"- Accuracy: {self.data_manager.accuracy:.3f}")

            fi = self.data_manager.feature_importance or {}
            if fi:
                top = sorted(fi.items(), key=lambda x: x[1], reverse=True)[:8]
                lines.append("- Top features:")
                for k, v in top:
                    lines.append(f"  • {k} : {v:.4f}")

        self.text.insert(tk.END, "\n".join(lines))

    def _draw_plots(self, df):
        for w in self.plot_frame.winfo_children():
            w.destroy()

        fig = plt.Figure(figsize=(7.0, 6.0), dpi=100)
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        fi = self.data_manager.feature_importance or {}
        if fi:
            top = sorted(fi.items(), key=lambda x: x[1], reverse=True)[:10]
            labels = [t[0] for t in top][::-1]
            vals = [t[1] for t in top][::-1]
            ax1.barh(labels, vals, color="#3a86ff")
            ax1.set_title("Top Feature Importance")
            ax1.tick_params(axis='y', labelsize=8)
        else:
            ax1.text(0.5, 0.5, "Train the model to view\nfeature importance", ha="center", va="center")
            ax1.set_axis_off()

        target = self.data_manager.target_col
        cat_col = None
        for c in df.columns:
            low = str(c).lower()
            if any(k in low for k in ["department", "dept", "branch", "stream", "gender", "specialization"]):
                cat_col = c
                break

        if target in df.columns and cat_col is not None:
            temp = df[[cat_col, target]].dropna().copy()

            def placed_flag(x):
                s = str(x).strip().lower()
                return 1 if s in {"1", "true", "yes", "placed", "y"} else 0

            temp["_placed_"] = temp[target].apply(placed_flag)
            grp = temp.groupby(cat_col)["_placed_"].mean().sort_values(ascending=False).head(10)

            ax2.bar(grp.index.astype(str), grp.values * 100, color="#2ec4b6")
            ax2.set_title(f"Placement Trend (%Placed) by {cat_col}")
            ax2.set_ylabel("% Placed")
            ax2.tick_params(axis='x', rotation=35)
        else:
            ax2.text(0.5, 0.5, "Trend plot requires a target\nand a categorical column", ha="center", va="center")
            ax2.set_axis_off()

        fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
