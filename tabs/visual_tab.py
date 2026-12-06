import tkinter as tk
from tkinter import ttk
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.theme import COLORS
from utils.plot_utils import CHART_COLORS, new_figure, _style_ax


class VisualAnalyticsTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.dm = data_manager
        self._canvas = None
        self._build_ui()

    def _build_ui(self):
        C = COLORS
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ── Chart selector (card) ───────────────────────────────
        ctrl = tk.Frame(self, bg=C["card"], highlightbackground=C["border"],
                        highlightthickness=1)
        ctrl.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ci = tk.Frame(ctrl, bg=C["card"])
        ci.pack(fill="x", padx=14, pady=10)

        tk.Label(ci, text="Chart Category:", font=("Segoe UI", 10, "bold"),
                 bg=C["card"], fg=C["fg"]).pack(side=tk.LEFT)

        self.chart_var = tk.StringVar(value="CGPA & Placement")
        cats = ["CGPA & Placement", "Internships & Skills",
                "Work Experience", "Salary Distribution",
                "Correlation Heatmap"]
        ttk.Combobox(ci, textvariable=self.chart_var, values=cats,
                     state="readonly", width=25).pack(side=tk.LEFT, padx=(10, 14))

        ttk.Button(ci, text="Update Charts",
                   command=self._draw).pack(side=tk.LEFT)

        # ── Plot area ───────────────────────────────────────────
        self.plot_frame = tk.Frame(self, bg=C["card"],
                                   highlightbackground=C["border"],
                                   highlightthickness=1)
        self.plot_frame.grid(row=1, column=0, sticky="nsew")

    def refresh(self):
        self._draw()

    def _draw(self):
        if not self.dm.loaded:
            return
        for w in self.plot_frame.winfo_children():
            w.destroy()

        cat = self.chart_var.get()
        C = COLORS
        sp = self.dm.sp_proc
        cr = self.dm.cr_proc
        pp = self.dm.pp_proc

        if cat == "CGPA & Placement":
            fig = new_figure(figsize=(11, 6), dpi=100)
            ax1 = fig.add_subplot(221)
            ax2 = fig.add_subplot(222)
            ax3 = fig.add_subplot(212)
            for ax in (ax1, ax2, ax3):
                _style_ax(ax)

            # Box plot
            for status, color in [("Placed", CHART_COLORS[0]),
                                  ("Not Placed", CHART_COLORS[3])]:
                sub = sp[sp["Placement_Status"] == status]["CGPA"].dropna()
                if len(sub) > 0:
                    bp = ax1.boxplot([sub.values], positions=[0 if status == "Placed" else 1],
                                     patch_artist=True, widths=0.5)
                    bp["boxes"][0].set_facecolor(color)
                    bp["boxes"][0].set_edgecolor("#ffffff")
                    bp["medians"][0].set_color("#ffffff")
            ax1.set_xticks([0, 1])
            ax1.set_xticklabels(["Placed", "Not Placed"])
            ax1.set_title("CGPA Distribution by Status")
            ax1.set_ylabel("CGPA")

            # Histogram
            for status, color in [("Placed", CHART_COLORS[0]),
                                  ("Not Placed", CHART_COLORS[3])]:
                sub = sp[sp["Placement_Status"] == status]["CGPA"].dropna()
                ax2.hist(sub, bins=15, alpha=0.65, label=status, color=color,
                         edgecolor=C["card"])
            ax2.set_title("CGPA Histogram by Status")
            ax2.legend(facecolor=C["card"], edgecolor=C["border"],
                       labelcolor=C["fg"])

            # CGPA band placement rate
            sp2 = sp.copy()
            sp2["CGPA_Band"] = pd.cut(sp2["CGPA"],
                                       bins=[0, 6, 7, 8, 9, 10],
                                       labels=["<6", "6-7", "7-8", "8-9", "9-10"])
            band = sp2.groupby("CGPA_Band", observed=True)["Placed"].mean() * 100
            bars = ax3.bar(band.index.astype(str), band.values,
                           color=CHART_COLORS[:len(band)])
            ax3.set_title("Placement Rate by CGPA Band")
            ax3.set_ylabel("Placement Rate (%)")
            for b in bars:
                ax3.text(b.get_x() + b.get_width() / 2, b.get_height() + 1,
                         f"{b.get_height():.1f}%", ha="center",
                         color=C["fg"], fontsize=8)

        elif cat == "Internships & Skills":
            fig = new_figure(figsize=(11, 6), dpi=100)
            ax1 = fig.add_subplot(221)
            ax2 = fig.add_subplot(222)
            ax3 = fig.add_subplot(212)
            for ax in (ax1, ax2, ax3):
                _style_ax(ax)

            # Internship rate
            ir = sp.groupby("Internships")["Placed"].mean() * 100
            ax1.bar(ir.index.astype(str), ir.values, color=CHART_COLORS[:len(ir)])
            ax1.set_title("Placement Rate vs Internships")
            ax1.set_ylabel("%")

            # Skills rate
            sr = sp.groupby("Skills")["Placed"].mean() * 100
            ax2.plot(sr.index, sr.values, marker="o", color=CHART_COLORS[1],
                     linewidth=2, markersize=6)
            ax2.set_title("Placement Rate vs Skills Count")
            ax2.set_ylabel("%")

            # Scatter: CGPA vs Skills
            placed = sp[sp["Placed"] == 1]
            not_placed = sp[sp["Placed"] == 0]
            ax3.scatter(placed["CGPA"], placed["Skills"],
                        s=placed["Aptitude_Score"] * 3.5,
                        alpha=0.6, color=CHART_COLORS[0], label="Placed")
            ax3.scatter(not_placed["CGPA"], not_placed["Skills"],
                        s=not_placed["Aptitude_Score"] * 3.5,
                        alpha=0.6, color=CHART_COLORS[3], label="Not Placed")
            ax3.set_title("CGPA vs Skills")
            ax3.set_xlabel("CGPA")
            ax3.set_ylabel("Skills")
            ax3.legend(facecolor=C["card"], edgecolor=C["border"],
                       labelcolor=C["fg"])

        elif cat == "Work Experience":
            fig = new_figure(figsize=(11, 6), dpi=100)
            ax1 = fig.add_subplot(221)
            ax2 = fig.add_subplot(222)
            ax3 = fig.add_subplot(212)
            for ax in (ax1, ax2, ax3):
                _style_ax(ax)

            # Pie: work experience placement rate
            we = cr.groupby("workex")["Placed"].mean() * 100
            ax1.pie(we.values, labels=we.index, autopct="%.1f%%",
                    colors=CHART_COLORS[:len(we)],
                    textprops={"color": C["fg"], "fontsize": 9},
                    wedgeprops={"width": 0.55})
            ax1.set_title("Placement Rate by Work Experience")

            # Box: MBA % by work exp & status
            for i, status in enumerate(["Placed", "Not Placed"]):
                for j, we_val in enumerate(cr["workex"].unique()):
                    sub = cr[(cr["status"] == status) & (cr["workex"] == we_val)]["mba_p"]
                    if len(sub) > 0:
                        pos = j * 3 + i
                        bp = ax2.boxplot([sub.values], positions=[pos],
                                         patch_artist=True, widths=0.6)
                        bp["boxes"][0].set_facecolor(
                            CHART_COLORS[0] if status == "Placed" else CHART_COLORS[3])
                        bp["boxes"][0].set_edgecolor("#ffffff")
                        bp["medians"][0].set_color("#ffffff")
            ax2.set_title("MBA % by Work Exp & Status")

            # Extra curricular
            ec = sp.groupby("Extra_Curricular")["Placed"].mean() * 100
            ax3.bar(ec.index.astype(str), ec.values, color=CHART_COLORS[:len(ec)])
            ax3.set_title("Placement Rate: Extra-Curricular Activities")
            ax3.set_ylabel("%")

        elif cat == "Salary Distribution":
            fig = new_figure(figsize=(11, 6), dpi=100)
            ax1 = fig.add_subplot(221)
            ax2 = fig.add_subplot(222)
            ax3 = fig.add_subplot(212)
            for ax in (ax1, ax2, ax3):
                _style_ax(ax)

            placed_cr = cr[cr["status"] == "Placed"]

            ax1.hist(placed_cr["salary"].dropna(), bins=20,
                     color=CHART_COLORS[0], edgecolor=C["card"])
            ax1.set_title("Salary Distribution (Placed)")
            ax1.set_xlabel("Salary")

            # Salary by specialisation
            for i, spec in enumerate(placed_cr["specialisation"].unique()):
                sub = placed_cr[placed_cr["specialisation"] == spec]["salary"].dropna()
                if len(sub) > 0:
                    bp = ax2.boxplot([sub.values], positions=[i],
                                     patch_artist=True, widths=0.5)
                    bp["boxes"][0].set_facecolor(CHART_COLORS[i % len(CHART_COLORS)])
                    bp["boxes"][0].set_edgecolor("#ffffff")
                    bp["medians"][0].set_color("#ffffff")
            specs = list(placed_cr["specialisation"].unique())
            ax2.set_xticks(range(len(specs)))
            ax2.set_xticklabels(specs)
            ax2.set_title("Salary by MBA Specialisation")

            ax3.scatter(placed_cr["mba_p"], placed_cr["salary"],
                        c=CHART_COLORS[0], alpha=0.6, s=20,
                        edgecolors=CHART_COLORS[1], linewidths=0.3)
            ax3.set_title("MBA % vs Salary")
            ax3.set_xlabel("MBA %")
            ax3.set_ylabel("Salary")

        elif cat == "Correlation Heatmap":
            fig = new_figure(figsize=(10, 7), dpi=100)
            ax = fig.add_subplot(111)
            _style_ax(ax)

            num_df = sp[self.dm.sp_feat + ["Placed"]]
            corr = num_df.corr()
            sns.heatmap(corr, ax=ax, cmap="Blues", center=0,
                        annot=True, fmt=".2f",
                        annot_kws={"size": 8, "color": C["fg"]},
                        linewidths=0.5, linecolor=C["border"])
            ax.set_title("Feature Correlation Heatmap (Student Placement)")
            ax.tick_params(axis="x", rotation=45)
            ax.tick_params(axis="y", rotation=0)

        else:
            return

        fig.tight_layout()
        self._canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        self._canvas.draw()
        self._canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
