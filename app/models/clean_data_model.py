import pandas as pd


class CleanDataModel:
    def __init__(self, df: pd.DataFrame, payload: dict):
        self.df = df
        self.payload = payload
        self.report = {}

    # -------------------------
    # DUPLICADOS
    # -------------------------
    def remove_duplicates(self):
        duplicated_before = int(self.df.duplicated().sum())

        if self.payload.get("remove_duplicates"):
            self.df = self.df.drop_duplicates()

        self.report["duplicated_rows"] = duplicated_before

    # -------------------------
    # COLUMNAS CATEGÓRICAS
    # -------------------------
    def clean_categorical(self):
        categorical_cfg = self.payload.get("categorical", {})

        for col, cfg in categorical_cfg.items():
            if col not in self.df.columns:
                continue

            mode_series = self.df[col].mode(dropna=True)
            if mode_series.empty:
                continue

            mode_value = mode_series.iloc[0]

            if cfg.get("fill_empty_with_mode"):
                self.df[col] = self.df[col].fillna(mode_value)

            replace_values = cfg.get("replace_values", [])
            for val in replace_values:
                self.df.loc[self.df[col] == val, col] = mode_value

            self.report[col] = {
                "mode": mode_value
            }

    # -------------------------
    # COLUMNAS NUMÉRICAS
    # -------------------------
    def clean_numeric(self):
        numeric_cfg = self.payload.get("numeric", {})

        for col, cfg in numeric_cfg.items():
            if col not in self.df.columns:
                continue

            series = pd.to_numeric(self.df[col], errors="coerce")

            if cfg.get("strategy") == "mean":
                fill_value = series.mean()
            else:
                fill_value = series.median()

            self.df[col] = series.fillna(fill_value)

            self.report[col] = {
                "filled_with": fill_value
            }

    # -------------------------
    # EJECUCIÓN GENERAL
    # -------------------------
    def execute(self):
        self.remove_duplicates()
        self.clean_categorical()
        self.clean_numeric()

        return self.df, self.report
