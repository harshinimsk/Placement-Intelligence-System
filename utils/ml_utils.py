import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


def guess_target_column(df: pd.DataFrame):
    # Try to guess a placement label column
    possible = []
    for col in df.columns:
        low = str(col).strip().lower().replace(" ", "")
        if low in {"placed", "placement", "placementstatus", "status", "placedornot", "isplaced", "placed_status"}:
            possible.append(col)

    for c in possible:
        if df[c].nunique(dropna=True) <= 6:
            return c

    for col in df.columns:
        if df[col].nunique(dropna=True) == 2:
            return col

    return None


def _split_xy(df: pd.DataFrame, target_col: str):
    df = df.copy().dropna(axis=1, how="all")
    y = df[target_col]
    X = df.drop(columns=[target_col])

    mask = y.notna()
    return X.loc[mask], y.loc[mask]


def build_preprocessor(X: pd.DataFrame):
    num_cols = X.select_dtypes(include=["number"]).columns.tolist()
    cat_cols = [c for c in X.columns if c not in num_cols]

    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])

    pre = ColumnTransformer([
        ("num", num_pipe, num_cols),
        ("cat", cat_pipe, cat_cols),
    ], remainder="drop", verbose_feature_names_out=True)

    return pre, num_cols, cat_cols


def build_model(model_name: str):
    if model_name == "Logistic Regression":
        return LogisticRegression(max_iter=1000)
    return RandomForestClassifier(n_estimators=250, random_state=42, n_jobs=-1)


def train_pipeline(df: pd.DataFrame, target_col: str, model_name: str):
    X, y = _split_xy(df, target_col)
    pre, num_cols, cat_cols = build_preprocessor(X)
    model = build_model(model_name)

    pipe = Pipeline([
        ("preprocess", pre),
        ("model", model),
    ])

    strat = y if y.nunique() > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42,
        stratify=strat if strat is not None and strat.nunique() > 1 else None
    )

    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    acc = accuracy_score(y_test, pred)

    try:
        feat_names = pipe.named_steps["preprocess"].get_feature_names_out().tolist()
    except Exception:
        feat_names = []

    imp = {}
    try:
        m = pipe.named_steps["model"]
        if hasattr(m, "feature_importances_") and feat_names:
            vals = m.feature_importances_
            imp = {feat_names[i]: float(vals[i]) for i in range(min(len(vals), len(feat_names)))}
        elif hasattr(m, "coef_") and feat_names:
            vals = np.abs(m.coef_).ravel()
            imp = {feat_names[i]: float(vals[i]) for i in range(min(len(vals), len(feat_names)))}
    except Exception:
        imp = {}

    return pipe, acc, imp, feat_names, num_cols, cat_cols


def normalize_prediction_label(value):
    if isinstance(value, (list, np.ndarray)):
        value = value[0]

    s = str(value).strip().lower()
    if s in {"1", "true", "yes", "placed", "y"}:
        return "Placed"
    if s in {"0", "false", "no", "not placed", "not_placed", "n", "unplaced"}:
        return "Not Placed"
    return str(value)
