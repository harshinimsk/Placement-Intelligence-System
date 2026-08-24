import tkinter as tk
from tkinter import ttk, messagebox

import pandas as pd

from utils.ml_utils import guess_target_column, train_pipeline, normalize_prediction_label


class PredictionTab(ttk.Frame):
    def __init__(self, parent, data_manager, on_model_trained=None):
        super().__init__(parent, padding=10)
        self.data_manager = data_manager
        self.on_model_trained = on_model_trained

        self.target_var = tk.StringVar(value="")
        self.model_var = tk.StringVar(value="Random Forest")
        self.acc_var = tk.StringVar(value="Model Accuracy: -")

        self.result_var = tk.StringVar(value="Prediction: -")
        self.prob_var = tk.StringVar(value="Confidence: -")

        self.input_widgets = {}

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        train_box = ttk.LabelFrame(self, text="Training", padding=10)
        train_box.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(train_box, text="Target column:").grid(row=0, column=0, sticky="w")
        self.target_combo = ttk.Combobox(train_box, textvariable=self.target_var, values=[], state="readonly", width=26)
        self.target_combo.grid(row=0, column=1, padx=8, sticky="w")

        ttk.Label(train_box, text="Model:").grid(row=0, column=2, sticky="w")
        ttk.Combobox(
            train_box,
            textvariable=self.model_var,
            values=["Random Forest", "Logistic Regression"],
            state="readonly",
            width=22
        ).grid(row=0, column=3, padx=8, sticky="w")

        ttk.Button(train_box, text="Train Model", command=self.train).grid(row=0, column=4, padx=8)

        ttk.Label(train_box, textvariable=self.acc_var).grid(row=1, column=0, columnspan=5, sticky="w", pady=(8, 0))

        self.form_box = ttk.LabelFrame(self, text="Prediction Input", padding=10)
        self.form_box.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        self.form_box.columnconfigure(1, weight=1)

        bottom = ttk.Frame(self)
        bottom.grid(row=2, column=0, sticky="ew")

        ttk.Button(bottom, text="Predict", command=self.predict).pack(side=tk.LEFT)

        style = ttk.Style(self)
        style.configure("TitleSmall.TLabel", font=("Segoe UI", 12, "bold"))

        self.result_label = ttk.Label(bottom, textvariable=self.result_var, style="TitleSmall.TLabel")
        self.result_label.pack(side=tk.LEFT, padx=12)

        ttk.Label(bottom, textvariable=self.prob_var).pack(side=tk.LEFT, padx=6)

    def refresh(self):
        df = self.data_manager.df
        if df is None or df.empty:
            return

        cols = list(df.columns)
        self.target_combo["values"] = cols

        guessed = guess_target_column(df)
        self.target_var.set(guessed if guessed else cols[-1])

        self.data_manager.target_col = self.target_var.get()
        self._build_form()

    def _build_form(self):
        for w in self.form_box.winfo_children():
            w.destroy()
        self.input_widgets.clear()

        df = self.data_manager.df
        target = self.target_var.get()

        if target not in df.columns:
            ttk.Label(self.form_box, text="Select a valid target column.").grid(row=0, column=0, sticky="w")
            return

        features = [c for c in df.columns if c != target]

        r = 0
        for col in features:
            ttk.Label(self.form_box, text=str(col) + ":").grid(row=r, column=0, sticky="w", pady=3)

            uniques = df[col].dropna().unique()
            if len(uniques) <= 12:
                w = ttk.Combobox(self.form_box, values=[str(u) for u in uniques], width=28)
                w.set(str(uniques[0]) if len(uniques) else "")
            else:
                w = ttk.Entry(self.form_box, width=30)

            w.grid(row=r, column=1, sticky="w", padx=10, pady=3)
            self.input_widgets[col] = w
            r += 1

        ttk.Label(self.form_box, text="Leave blank if unsure (missing values are handled).")\
            .grid(row=r, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def train(self):
        df = self.data_manager.df
        if df is None or df.empty:
            messagebox.showwarning("Train", "Load a dataset first.")
            return

        target = self.target_var.get()
        if not target or target not in df.columns:
            messagebox.showwarning("Train", "Select a valid target column.")
            return

        model_name = self.model_var.get()

        try:
            pipe, acc, imp, feat_names, num_cols, cat_cols = train_pipeline(df, target, model_name)
        except Exception as e:
            messagebox.showerror("Training Error", f"Model training failed.\n\n{e}")
            return

        self.data_manager.target_col = target
        self.data_manager.model_name = model_name
        self.data_manager.pipeline = pipe
        self.data_manager.accuracy = acc
        self.data_manager.feature_importance = imp
        self.data_manager.feature_names = feat_names
        self.data_manager.numeric_cols = num_cols
        self.data_manager.categorical_cols = cat_cols

        self.acc_var.set(f"Model Accuracy: {acc:.3f}   (Model: {model_name})")
        self.result_var.set("Prediction: -")
        self.prob_var.set("Confidence: -")

        messagebox.showinfo("Training", "Model trained successfully!")
        if self.on_model_trained:
            self.on_model_trained()

    def predict(self):
        if self.data_manager.pipeline is None:
            messagebox.showwarning("Predict", "Train the model first.")
            return

        row = {}
        for col, w in self.input_widgets.items():
            raw = w.get().strip()
            if raw == "":
                row[col] = None
            else:
                try:
                    row[col] = float(raw)
                except ValueError:
                    row[col] = raw

        X_new = pd.DataFrame([row])

        try:
            pred = self.data_manager.pipeline.predict(X_new)
        except Exception as e:
            messagebox.showerror("Prediction Error", f"Prediction failed.\n\n{e}")
            return

        label = normalize_prediction_label(pred)
        self.result_var.set(f"Prediction: {label}")

        conf_text = "-"
        try:
            proba = self.data_manager.pipeline.predict_proba(X_new)
            conf_text = f"{float(proba.max())*100:.1f}%"
        except Exception:
            pass

        self.prob_var.set(f"Confidence: {conf_text}")

        if label.strip().lower() == "placed":
            self.result_label.configure(foreground="#2ec4b6")
        elif label.strip().lower() == "not placed":
            self.result_label.configure(foreground="#ff595e")
        else:
            self.result_label.configure(foreground="#e6e6e6")
