import pandas as pd


class DataManager:
    # Shared application state

    def __init__(self):
        self.df: pd.DataFrame | None = None
        self.file_path: str | None = None

        # ML state
        self.target_col: str | None = None
        self.model_name: str = "Random Forest"
        self.pipeline = None
        self.accuracy: float | None = None
        self.feature_importance: dict[str, float] = {}
        self.feature_names: list[str] = []
        self.numeric_cols: list[str] = []
        self.categorical_cols: list[str] = []

    def set_dataframe(self, df: pd.DataFrame, file_path: str):
        self.df = df
        self.file_path = file_path
        self.reset_model()

    def reset_model(self):
        self.target_col = None
        self.pipeline = None
        self.accuracy = None
        self.feature_importance = {}
        self.feature_names = []
        self.numeric_cols = []
        self.categorical_cols = []
