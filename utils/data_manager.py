import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _csv_path(name):
    return os.path.join(BASE_DIR, name)


class DataManager:

    def __init__(self):
        self.raw_dfs = {}
        self.sp_proc = None
        self.cr_proc = None
        self.pp_proc = None

        self.sp_results = {}
        self.sp_scaler = None
        self.sp_feat = []
        self.sp_imp = None

        self.pp_results = {}
        self.pp_scaler = None
        self.pp_feat = []
        self.pp_imp = None

        self.loaded = False

    def load_and_preprocess(self):
        sp_raw = pd.read_csv(_csv_path("student_placement_dataset.csv"))
        cr_raw = pd.read_csv(_csv_path("campus_recruitment_dataset.csv"))
        pp_raw = pd.read_csv(_csv_path("placement_prediction_dataset.csv"))

        self.raw_dfs = {
            "Student Placement Dataset":    sp_raw,
            "Campus Recruitment Dataset":   cr_raw,
            "Placement Prediction Dataset": pp_raw,
        }

        # ── Handle missing values ──
        cr_proc = cr_raw.copy()
        for col in cr_proc.select_dtypes(include="number").columns:
            cr_proc[col] = cr_proc[col].fillna(cr_proc[col].median())
        for col in cr_proc.select_dtypes(include="object").columns:
            cr_proc[col] = cr_proc[col].fillna(cr_proc[col].mode()[0])

        sp_proc = sp_raw.copy()
        pp_proc = pp_raw.copy()

        # ── Encode categoricals ──
        le = LabelEncoder()

        sp_proc["Extra_Curricular_enc"] = le.fit_transform(sp_proc["Extra_Curricular"])
        sp_proc["Placed"] = (sp_proc["Placement_Status"] == "Placed").astype(int)

        cat_cols_cr = ["gender", "ssc_b", "hsc_b", "hsc_s",
                       "degree_t", "workex", "specialisation"]
        for c in cat_cols_cr:
            cr_proc[c + "_enc"] = le.fit_transform(cr_proc[c].astype(str))
        cr_proc["Placed"] = (cr_proc["status"] == "Placed").astype(int)

        comm_map = {"Low": 1, "Medium": 2, "High": 3, "Excellent": 4}
        pp_proc["Communication_Level_enc"] = pp_proc["Communication_Level"].map(comm_map)
        pp_proc["Placed"] = (pp_proc["Placement_Status"] == "Placed").astype(int)

        self.sp_proc = sp_proc
        self.cr_proc = cr_proc
        self.pp_proc = pp_proc

        # ── Feature sets ──
        self.sp_feat = [
            "CGPA", "Internships", "Projects", "Skills",
            "Aptitude_Score", "Communication_Skills",
            "Technical_Skills", "Extra_Curricular_enc",
        ]
        self.pp_feat = [
            "CGPA", "Internships", "Projects", "Certifications",
            "Coding_Skills", "Aptitude_Score", "Soft_Skills",
            "Workshops_Attended", "Hackathons", "Backlogs",
            "Communication_Level_enc",
        ]

        # ── Train models ──
        self.sp_results, self.sp_scaler, self.sp_imp = \
            self._build_models(sp_proc, self.sp_feat)
        self.pp_results, self.pp_scaler, self.pp_imp = \
            self._build_models(pp_proc, self.pp_feat)

        self.loaded = True

    @staticmethod
    def _build_models(df, feature_cols, target="Placed"):
        X = df[feature_cols]
        y = df[target]
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y)

        models = {
            "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
            "Decision Tree":       DecisionTreeClassifier(max_depth=6, random_state=42),
            "Random Forest":       RandomForestClassifier(n_estimators=100, random_state=42),
        }
        results = {}
        for name, model in models.items():
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            results[name] = {
                "model":    model,
                "accuracy": accuracy_score(y_test, y_pred),
                "cm":       confusion_matrix(y_test, y_pred),
                "report":   classification_report(y_test, y_pred, output_dict=True),
            }
        rf = results["Random Forest"]["model"]
        importance = pd.DataFrame({
            "Feature":    feature_cols,
            "Importance": rf.feature_importances_,
        }).sort_values("Importance", ascending=False)

        return results, scaler, importance
