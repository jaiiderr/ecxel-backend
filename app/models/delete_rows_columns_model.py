import pandas as pd


class DeleteRowsColumnsModel:
    def __init__(self, df: pd.DataFrame, payload: dict):
        self.df = df
        self.payload = payload
        self.deleted_count = 0

    # -------------------------
    # ELIMINAR COLUMNAS
    # -------------------------
    def delete_columns(self):
        columns_to_delete = self.payload.get("columns", [])
        self.df = self.df.drop(columns=columns_to_delete, errors="ignore")

    # -------------------------
    # ELIMINAR FILAS CATEGÓRICAS
    # -------------------------
    def delete_rows_categorical(self):
        column = self.payload["column"]
        values = self.payload.get("values", [])

        before = len(self.df)
        self.df = self.df[~self.df[column].isin(values)]
        self.deleted_count = before - len(self.df)

    # -------------------------
    # ELIMINAR FILAS NUMÉRICAS
    # -------------------------
    def delete_rows_numeric(self):
        column = self.payload["column"]
        condition = self.payload["condition"]
        value = self.payload.get("value")
        min_val = self.payload.get("min")
        max_val = self.payload.get("max")

        series = pd.to_numeric(self.df[column], errors="coerce")
        before = len(self.df)

        if condition == ">":
            self.df = self.df[series <= value]
        elif condition == "<":
            self.df = self.df[series >= value]
        elif condition == ">=":
            self.df = self.df[series < value]
        elif condition == "<=":
            self.df = self.df[series > value]
        elif condition == "between":
            self.df = self.df[(series < min_val) | (series > max_val)]

        self.deleted_count = before - len(self.df)

    # -------------------------
    # EJECUCIÓN GENERAL
    # -------------------------
    def execute(self):
        action = self.payload["action"]

        if action == "columns":
            self.delete_columns()

        elif action == "rows":
            column_type = self.payload["column_type"]

            if column_type == "categorical":
                self.delete_rows_categorical()
            elif column_type == "numeric":
                self.delete_rows_numeric()

        return self.df, self.deleted_count
