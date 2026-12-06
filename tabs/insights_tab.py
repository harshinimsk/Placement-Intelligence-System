import tkinter as tk
from tkinter import ttk
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.theme import COLORS
from utils.plot_utils import CHART_COLORS, new_figure, _style_ax


class InsightsTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.dm = data_manager
        self._canvas = None
        self._build_ui()

    def _build_ui(self):
        C = COLORS
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ── Dataset selector ────────────────────────────────────
        ctrl = tk.Frame(self, bg=C["card"], highlightbackground=C["border"],
                        highlightthickness=1)
        ctrl.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ci = tk.Frame(ctrl, bg=C["card"])
        ci.pack(fill="x", padx=14, pady=10)

        tk.Label(ci, text="Choose dataset for insights:",
                 font=("Segoe UI", 10, "bold"), bg=C["card"],
                 fg=C["fg"]).pack(side=tk.LEFT)

        self.ds_var = tk.StringVar(value="Student Placement")
        ttk.Combobox(ci, textvariable=self.ds_var,
                     values=["Student Placement", "Placement Prediction"],
                     state="readonly", width=25).pack(side=tk.LEFT, padx=(10, 14))

        ttk.Button(ci, text="Refresh Insights",
                   command=self.refresh).pack(side=tk.LEFT)

        # ── Scrollable content area ─────────────────────────────
        self._scroll_canvas = tk.Canvas(self, bg=C["bg"], highlightthickness=0, bd=0)
        self._scroll_canvas.grid(row=1, column=0, sticky="nsew")
        sb = ttk.Scrollbar(self, orient="vertical", command=self._scroll_canvas.yview)
        sb.grid(row=1, column=1, sticky="ns")
        self._scroll_canvas.configure(yscrollcommand=sb.set)

        self._inner = tk.Frame(self._scroll_canvas, bg=C["bg"])
        self._inner_id = self._scroll_canvas.create_window((0, 0), window=self._inner, anchor="nw")

        self._inner.bind("<Configure>",
                         lambda e: self._scroll_canvas.configure(scrollregion=self._scroll_canvas.bbox("all")))
        self._scroll_canvas.bind("<Configure>", self._on_canvas_resize)

        # Scoped mousewheel: only scroll when cursor is over this canvas
        def _bind_wheel(e):
            self._scroll_canvas.bind_all("<MouseWheel>", _on_wheel)
        def _unbind_wheel(e):
            self._scroll_canvas.unbind_all("<MouseWheel>")
        def _on_wheel(e):
            self._scroll_canvas.yview_scroll(-1 * (e.delta // 120), "units")

        self._scroll_canvas.bind("<Enter>", _bind_wheel)
        self._scroll_canvas.bind("<Leave>", _unbind_wheel)

        self._inner.columnconfigure(0, weight=1)

    def _on_canvas_resize(self, event):
        self._scroll_canvas.itemconfig(self._inner_id, width=event.width)

    def refresh(self):
        if not self.dm.loaded:
            return
        for w in self._inner.winfo_children():
            w.destroy()
        self._scroll_canvas.yview_moveto(0)

        C = COLORS
        choice = self.ds_var.get()
        if choice == "Student Placement":
            results = self.dm.sp_results
            imp_df = self.dm.sp_imp
        else:
            results = self.dm.pp_results
            imp_df = self.dm.pp_imp

        # ── 1. Model Accuracy Comparison ────────────────────────
        tk.Label(self._inner, text="Model Performance Comparison",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(8, 6))

        acc_data = {name: res["accuracy"] * 100 for name, res in results.items()}

        # Metric cards
        mrow = tk.Frame(self._inner, bg=C["bg"])
        mrow.pack(fill="x", pady=(0, 8))
        for i in range(3):
            mrow.columnconfigure(i, weight=1)

        for i, (name, acc) in enumerate(acc_data.items()):
            frm = tk.Frame(mrow, bg=C["card2"],
                           highlightbackground=C["border"], highlightthickness=1)
            frm.grid(row=0, column=i, sticky="ew", padx=3)
            tk.Label(frm, text=name, font=("Segoe UI", 9),
                     bg=C["card2"], fg=C["muted"]).pack(padx=10, pady=(8, 2))
            tk.Label(frm, text=f"{acc:.1f}%", font=("Segoe UI", 14, "bold"),
                     bg=C["card2"], fg=C["primary"]).pack(padx=10, pady=(0, 8))

        # Accuracy bar chart
        fig1 = new_figure(figsize=(9, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        _style_ax(ax1)
        names = list(acc_data.keys())
        vals = list(acc_data.values())
        bars = ax1.bar(names, vals, color=CHART_COLORS[:len(names)])
        ax1.set_ylim(0, 105)
        ax1.set_title("Model Accuracy Comparison (%)")
        ax1.set_ylabel("Accuracy (%)")
        for b in bars:
            ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 1,
                     f"{b.get_height():.1f}%", ha="center",
                     color=C["fg"], fontsize=9)
        fig1.tight_layout()
        c1 = FigureCanvasTkAgg(fig1, master=self._inner)
        c1.draw()
        c1.get_tk_widget().pack(fill=tk.X, pady=(0, 10))

        # ── 2. Confusion Matrix ─────────────────────────────────
        tk.Label(self._inner, text="Confusion Matrix \u2014 Random Forest",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(8, 6))

        rf_res = results["Random Forest"]
        cm = rf_res["cm"]

        fig2 = new_figure(figsize=(5, 3.5), dpi=100)
        ax2 = fig2.add_subplot(111)
        _style_ax(ax2)
        sns.heatmap(cm, ax=ax2, annot=True, fmt="d", cmap="Greys",
                    xticklabels=["Not Placed", "Placed"],
                    yticklabels=["Not Placed", "Placed"],
                    annot_kws={"size": 12, "color": C["fg"]},
                    linewidths=0.5, linecolor=C["border"])
        ax2.set_xlabel("Predicted")
        ax2.set_ylabel("Actual")
        ax2.set_title("Random Forest \u2014 Confusion Matrix")
        fig2.tight_layout()
        c2 = FigureCanvasTkAgg(fig2, master=self._inner)
        c2.draw()
        c2.get_tk_widget().pack(fill=tk.X, pady=(0, 10))

        # ── 3. Classification Report ────────────────────────────
        tk.Label(self._inner, text="Classification Report \u2014 Random Forest",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(8, 6))

        report = rf_res["report"]
        report_df = pd.DataFrame(report).T
        report_df = report_df[report_df.index.isin(
            ["0", "1", "macro avg", "weighted avg"])]
        rename_map = {"0": "Not Placed", "1": "Placed",
                      "macro avg": "Macro Avg", "weighted avg": "Weighted Avg"}
        report_df.index = report_df.index.map(lambda x: rename_map.get(x, x))

        rpt_box = tk.Frame(self._inner, bg=C["card"],
                           highlightbackground=C["border"], highlightthickness=1)
        rpt_box.pack(fill="x", pady=(0, 10))
        rpt_text = tk.Text(rpt_box, height=6, wrap="none",
                           bg=C["card"], fg=C["fg"],
                           font=("Consolas", 9), relief="flat", bd=0)
        rpt_text.pack(fill="x", padx=10, pady=8)
        rpt_text.insert("1.0", report_df.round(3).to_string())
        rpt_text.configure(state="disabled")

        # ── 4. Feature Importance ───────────────────────────────
        tk.Label(self._inner, text="Feature Importance \u2014 Random Forest",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(8, 6))

        fig3 = new_figure(figsize=(9, 4), dpi=100)
        ax3 = fig3.add_subplot(111)
        _style_ax(ax3)
        sorted_imp = imp_df.sort_values("Importance", ascending=True)
        colors = [CHART_COLORS[i % len(CHART_COLORS)]
                  for i in range(len(sorted_imp))]
        ax3.barh(sorted_imp["Feature"], sorted_imp["Importance"], color=colors)
        ax3.set_title("Feature Importance for Placement Prediction")
        ax3.set_xlabel("Importance")
        for i, (_, row) in enumerate(sorted_imp.iterrows()):
            ax3.text(row["Importance"] + 0.002, i, f"{row['Importance']:.3f}",
                     va="center", color=C["fg"], fontsize=8)
        fig3.tight_layout()
        c3 = FigureCanvasTkAgg(fig3, master=self._inner)
        c3.draw()
        c3.get_tk_widget().pack(fill=tk.X, pady=(0, 10))

        # ── 5. Top 5 Factors ────────────────────────────────────
        tk.Label(self._inner, text="Top 5 Factors Affecting Placement",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(8, 6))

        top5 = imp_df.head(5)
        for i, (_, row) in enumerate(top5.iterrows(), 1):
            fb = tk.Frame(self._inner, bg=C["info_bg"],
                          highlightbackground=C["border"], highlightthickness=1)
            fb.pack(fill="x", pady=2)
            tk.Label(fb, text=f"#{i} {row['Feature']}  \u2014  "
                              f"Importance: {row['Importance']:.3f}",
                     font=("Segoe UI", 9, "bold"), bg=C["info_bg"],
                     fg=C["primary"]).pack(anchor="w", padx=14, pady=8)

        # ── 6. Key Takeaways ────────────────────────────────────
        tk.Label(self._inner, text="Key Takeaways",
                 font=("Segoe UI", 13, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(12, 6))

        top_feature = imp_df.iloc[0]["Feature"]
        second_feature = imp_df.iloc[1]["Feature"]
        best_model = max(acc_data, key=acc_data.get)
        best_acc = acc_data[best_model]

        takeaway = (
            f"Most Influential Factor: {top_feature}\n\n"
            f"Best Model: {best_model} achieved {best_acc:.1f}% accuracy.\n\n"
            f"Strategy: Students should prioritise {top_feature} and "
            f"{second_feature} to significantly improve placement chances."
        )

        tk_frm = tk.Frame(self._inner, bg=C["info_bg"],
                          highlightbackground=C["border"], highlightthickness=1)
        tk_frm.pack(fill="x", pady=(0, 14))
        tk.Label(tk_frm, text=takeaway, font=("Segoe UI", 10),
                 bg=C["info_bg"], fg=C["fg"], justify="left",
                 wraplength=800).pack(padx=16, pady=14, anchor="w")
