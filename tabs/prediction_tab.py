import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from utils.theme import COLORS
from utils.plot_utils import new_figure, _style_ax


class PredictionTab(ttk.Frame):
    def __init__(self, parent, data_manager):
        super().__init__(parent, padding=10)
        self.dm = data_manager
        self._gauge_canvas = None
        self._build_ui()

    def _build_ui(self):
        C = COLORS
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ── Info banner ─────────────────────────────────────────
        info = tk.Frame(self, bg=C["info_bg"], highlightbackground=C["border"],
                        highlightthickness=1)
        info.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        tk.Label(info,
                 text="Fill in the student profile below. The Random Forest model "
                      "will predict the placement outcome with a probability score.",
                 font=("Segoe UI", 9), bg=C["info_bg"], fg=C["fg"],
                 wraplength=900, justify="left").pack(padx=16, pady=10)

        # ── Scrollable content ──────────────────────────────────
        self._canvas = None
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
        self._inner.columnconfigure(1, weight=1)
        self._inner.columnconfigure(2, weight=1)

        # ── Column 1: Academic Profile ──────────────────────────
        col1 = tk.Frame(self._inner, bg=C["card"], highlightbackground=C["border"],
                        highlightthickness=1)
        col1.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        tk.Label(col1, text="Academic Profile", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["accent"]).pack(anchor="w", padx=14, pady=(12, 6))

        self.cgpa_var = tk.DoubleVar(value=7.5)
        self.internships_var = tk.IntVar(value=1)
        self.projects_var = tk.IntVar(value=2)
        self.certifications_var = tk.IntVar(value=1)

        self._slider(col1, "CGPA", self.cgpa_var, 5.0, 10.0, 0.01)
        self._slider_int(col1, "Internships", self.internships_var, 0, 5)
        self._slider_int(col1, "Projects", self.projects_var, 0, 8)
        self._slider_int(col1, "Certifications", self.certifications_var, 0, 6)

        # ── Column 2: Skills & Scores ───────────────────────────
        col2 = tk.Frame(self._inner, bg=C["card"], highlightbackground=C["border"],
                        highlightthickness=1)
        col2.grid(row=0, column=1, sticky="nsew", padx=4, pady=4)

        tk.Label(col2, text="Skills & Scores", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["accent"]).pack(anchor="w", padx=14, pady=(12, 6))

        self.coding_var = tk.IntVar(value=6)
        self.aptitude_var = tk.IntVar(value=6)
        self.soft_var = tk.IntVar(value=6)
        self.backlogs_var = tk.IntVar(value=0)

        self._slider_int(col2, "Coding Skills (1-10)", self.coding_var, 1, 10)
        self._slider_int(col2, "Aptitude Score (1-10)", self.aptitude_var, 1, 10)
        self._slider_int(col2, "Soft Skills (1-10)", self.soft_var, 1, 10)
        self._slider_int(col2, "Backlogs", self.backlogs_var, 0, 5)

        # ── Column 3: Activities ────────────────────────────────
        col3 = tk.Frame(self._inner, bg=C["card"], highlightbackground=C["border"],
                        highlightthickness=1)
        col3.grid(row=0, column=2, sticky="nsew", padx=4, pady=4)

        tk.Label(col3, text="Activities", font=("Segoe UI", 11, "bold"),
                 bg=C["card"], fg=C["accent"]).pack(anchor="w", padx=14, pady=(12, 6))

        self.workshops_var = tk.IntVar(value=2)
        self.hackathons_var = tk.IntVar(value=1)
        self.comm_var = tk.StringVar(value="High")

        self._slider_int(col3, "Workshops Attended", self.workshops_var, 0, 10)
        self._slider_int(col3, "Hackathons", self.hackathons_var, 0, 6)

        tk.Label(col3, text="Communication Level:",
                 font=("Segoe UI", 9), bg=C["card"],
                 fg=C["fg"]).pack(anchor="w", padx=14, pady=(8, 2))
        ttk.Combobox(col3, textvariable=self.comm_var,
                     values=["Low", "Medium", "High", "Excellent"],
                     state="readonly", width=18).pack(anchor="w", padx=14, pady=(0, 14))

        # ── Predict button ──────────────────────────────────────
        btn_frm = tk.Frame(self._inner, bg=C["bg"])
        btn_frm.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(10, 6))
        ttk.Button(btn_frm, text="\U0001F52E  Predict Placement",
                   command=self._predict).pack(fill="x", padx=4)

        # ── Results area ────────────────────────────────────────
        self.results_frame = tk.Frame(self._inner, bg=C["bg"])
        self.results_frame.grid(row=2, column=0, columnspan=3, sticky="ew")

    def _on_canvas_resize(self, event):
        self._scroll_canvas.itemconfig(self._inner_id, width=event.width)

    def _slider(self, parent, label, var, from_, to, resolution):
        C = COLORS
        frm = tk.Frame(parent, bg=C["card"])
        frm.pack(fill="x", padx=14, pady=(4, 2))

        top = tk.Frame(frm, bg=C["card"])
        top.pack(fill="x")
        tk.Label(top, text=label, font=("Segoe UI", 9), bg=C["card"],
                 fg=C["fg"]).pack(side=tk.LEFT)
        val_lbl = tk.Label(top, text=f"{var.get():.2f}", font=("Segoe UI", 9, "bold"),
                           bg=C["card"], fg=C["accent"])
        val_lbl.pack(side=tk.RIGHT)

        scale = tk.Scale(frm, from_=from_, to=to, resolution=resolution,
                         orient="horizontal", variable=var,
                         bg=C["card"], fg=C["fg"], troughcolor="#9fb7d3",
                         activebackground=C["primary"],
                         highlightthickness=0, bd=0, sliderrelief="flat",
                         showvalue=False, length=200,
                         command=lambda v: val_lbl.configure(text=f"{float(v):.2f}"))
        scale.pack(fill="x")

    def _slider_int(self, parent, label, var, from_, to):
        C = COLORS
        frm = tk.Frame(parent, bg=C["card"])
        frm.pack(fill="x", padx=14, pady=(4, 2))

        top = tk.Frame(frm, bg=C["card"])
        top.pack(fill="x")
        tk.Label(top, text=label, font=("Segoe UI", 9), bg=C["card"],
                 fg=C["fg"]).pack(side=tk.LEFT)
        val_lbl = tk.Label(top, text=str(var.get()), font=("Segoe UI", 9, "bold"),
                           bg=C["card"], fg=C["accent"])
        val_lbl.pack(side=tk.RIGHT)

        scale = tk.Scale(frm, from_=from_, to=to, resolution=1,
                         orient="horizontal", variable=var,
                         bg=C["card"], fg=C["fg"], troughcolor="#9fb7d3",
                         activebackground=C["primary"],
                         highlightthickness=0, bd=0, sliderrelief="flat",
                         showvalue=False, length=200,
                         command=lambda v: val_lbl.configure(text=str(int(float(v)))))
        scale.pack(fill="x")

    def refresh(self):
        pass  # sliders are always ready

    def _predict(self):
        C = COLORS
        if not self.dm.loaded:
            messagebox.showwarning("Predict", "Data not loaded yet.")
            return

        comm_map = {"Low": 1, "Medium": 2, "High": 3, "Excellent": 4}
        comm_enc = comm_map[self.comm_var.get()]

        user_input = np.array([[
            self.cgpa_var.get(),
            self.internships_var.get(),
            self.projects_var.get(),
            self.certifications_var.get(),
            self.coding_var.get(),
            self.aptitude_var.get(),
            self.soft_var.get(),
            self.workshops_var.get(),
            self.hackathons_var.get(),
            self.backlogs_var.get(),
            comm_enc,
        ]])

        rf_model = self.dm.pp_results["Random Forest"]["model"]
        scaled = self.dm.pp_scaler.transform(user_input)
        pred = rf_model.predict(scaled)[0]
        prob = rf_model.predict_proba(scaled)[0]
        placed_prob = prob[1] * 100
        not_placed_prob = prob[0] * 100

        # Clear results area
        for w in self.results_frame.winfo_children():
            w.destroy()

        # ── Metrics row ─────────────────────────────────────────
        mrow = tk.Frame(self.results_frame, bg=C["bg"])
        mrow.pack(fill="x", pady=(10, 6))
        for i in range(3):
            mrow.columnconfigure(i, weight=1)

        pred_text = "\u2705 PLACED" if pred == 1 else "\u274c NOT PLACED"
        for i, (label, val) in enumerate([
            ("Prediction", pred_text),
            ("Placed Prob.", f"{placed_prob:.1f}%"),
            ("Not Placed Prob.", f"{not_placed_prob:.1f}%"),
        ]):
            frm = tk.Frame(mrow, bg=C["card2"],
                           highlightbackground=C["border"], highlightthickness=1)
            frm.grid(row=0, column=i, sticky="ew", padx=3)
            tk.Label(frm, text=label, font=("Segoe UI", 9),
                     bg=C["card2"], fg=C["muted"]).pack(padx=10, pady=(8, 2))
            tk.Label(frm, text=val, font=("Segoe UI", 14, "bold"),
                     bg=C["card2"], fg=C["accent"]).pack(padx=10, pady=(0, 8))

        # ── Result banner ───────────────────────────────────────
        if pred == 1:
            banner_bg = "#dfeaf7"
            banner_text = "\U0001F389 Congratulations! Likely to be Placed"
            conf_text = f"Model Confidence: {placed_prob:.1f}%"
        else:
            banner_bg = "#f3dede"
            banner_text = "\u26a0\ufe0f Placement Risk Detected"
            conf_text = f"Placement Probability: {placed_prob:.1f}%"

        banner = tk.Frame(self.results_frame, bg=banner_bg,
                          highlightbackground=C["border"], highlightthickness=1)
        banner.pack(fill="x", pady=(6, 6))
        tk.Label(banner, text=banner_text, font=("Segoe UI", 14, "bold"),
                 bg=banner_bg, fg=C["accent"]).pack(pady=(12, 2))
        tk.Label(banner, text=conf_text, font=("Segoe UI", 10),
                 bg=banner_bg, fg=C["fg"]).pack(pady=(0, 12))

        # ── Gauge chart ─────────────────────────────────────────
        gauge_frm = tk.Frame(self.results_frame, bg=C["card"],
                             highlightbackground=C["border"], highlightthickness=1)
        gauge_frm.pack(fill="x", pady=(0, 6))

        fig = new_figure(figsize=(6, 2.5), dpi=100)
        ax = fig.add_subplot(111, polar=True)
        ax.set_facecolor(C["card"])

        # semi-circle gauge
        theta_range = np.linspace(np.pi, 0, 100)
        colors_gauge = []
        for t in np.linspace(0, 100, 100):
            if t < 40:
                colors_gauge.append("#d98b8b")
            elif t < 70:
                colors_gauge.append("#a9bed3")
            else:
                colors_gauge.append("#274c77")

        for i in range(len(theta_range) - 1):
            ax.barh(1, theta_range[i] - theta_range[i + 1],
                    left=theta_range[i + 1], height=0.4,
                    color=colors_gauge[i], edgecolor="none")

        # needle
        needle_angle = np.pi - (placed_prob / 100) * np.pi
        ax.plot([needle_angle, needle_angle], [0, 1.2], color=C["primary"],
                linewidth=2.5)
        ax.plot(needle_angle, 1.25, "o", color=C["primary"], markersize=6)

        ax.set_ylim(0, 1.6)
        ax.set_thetamin(0)
        ax.set_thetamax(180)
        ax.set_rticks([])
        ax.set_thetagrids([])
        ax.spines["polar"].set_visible(False)
        ax.set_title(f"Placement Probability: {placed_prob:.1f}%",
                     color=C["fg"], fontsize=10, fontweight="bold", pad=10)

        fig.tight_layout()
        self._gauge_canvas = FigureCanvasTkAgg(fig, master=gauge_frm)
        self._gauge_canvas.draw()
        self._gauge_canvas.get_tk_widget().pack(fill=tk.X, padx=4, pady=4)

        # ── Recommendations ─────────────────────────────────────
        tk.Label(self.results_frame, text="Personalised Recommendations",
                 font=("Segoe UI", 12, "bold"), bg=C["bg"],
                 fg=C["primary"]).pack(anchor="w", pady=(6, 4))

        recs = []
        if self.cgpa_var.get() < 7.5:
            recs.append(("CGPA", "Your CGPA is below 7.5. Focus on core subjects and seek academic support."))
        if self.internships_var.get() < 2:
            recs.append(("Internships", "Aim for at least 2 internships via LinkedIn, Internshala, or campus portals."))
        if self.certifications_var.get() < 2:
            recs.append(("Certifications", "Add relevant certifications (AWS, Google, Coursera) to strengthen your profile."))
        if self.coding_var.get() < 7:
            recs.append(("Coding Skills", "Practice daily on LeetCode / HackerRank to sharpen coding ability."))
        if self.soft_var.get() < 7:
            recs.append(("Soft Skills", "Join debate clubs, presentation workshops, or group discussions."))
        if self.hackathons_var.get() < 1:
            recs.append(("Hackathons", "Participate in at least one hackathon for problem-solving showcase."))
        if self.backlogs_var.get() > 0:
            recs.append(("Backlogs", f"Clear your {self.backlogs_var.get()} active backlog(s) immediately."))
        if self.workshops_var.get() < 2:
            recs.append(("Workshops", "Attend industry workshops and webinars to stay current."))

        if not recs:
            ok_frm = tk.Frame(self.results_frame, bg=C["card2"],
                              highlightbackground=C["border"], highlightthickness=1)
            ok_frm.pack(fill="x", pady=2)
            tk.Label(ok_frm, text="\u2b50 Excellent profile! Keep maintaining your performance.",
                     font=("Segoe UI", 10, "bold"), bg=C["card2"],
                     fg=C["accent"]).pack(padx=14, pady=10)
        else:
            for title, msg in recs:
                rb = tk.Frame(self.results_frame, bg=C["info_bg"],
                              highlightbackground=C["border"], highlightthickness=1)
                rb.pack(fill="x", pady=2)
                tk.Label(rb, text=title, font=("Segoe UI", 9, "bold"),
                         bg=C["info_bg"], fg=C["accent"]).pack(anchor="w", padx=14, pady=(8, 0))
                tk.Label(rb, text=msg, font=("Segoe UI", 9),
                         bg=C["info_bg"], fg=C["fg"], wraplength=700,
                         justify="left").pack(anchor="w", padx=14, pady=(2, 8))
