import pandas as pd
import math


class ColumnOperationModel:
    def __init__(
        self,
        df: pd.DataFrame,
        left_column: str,
        operator: str,
        right_column: str | None = None,
        right_value: float | None = None,
        new_column_name: str = "resultado",
        insert_after: str | None = None
    ):
        self.df = df
        self.left_column = left_column
        self.operator = operator
        self.right_column = right_column
        self.right_value = right_value
        self.new_column_name = new_column_name
        self.insert_after = insert_after

    # -------------------------
    # OPERACIÓN MATEMÁTICA
    # -------------------------
    def calculate(self):
        left = pd.to_numeric(self.df[self.left_column], errors="coerce")

        if self.right_column:
            right = pd.to_numeric(self.df[self.right_column], errors="coerce")
        else:
            right = self.right_value

        if self.operator == "+":
            result = left + right
        elif self.operator == "-":
            result = left - right
        elif self.operator == "*":
            result = left * right
        elif self.operator == "/":
            result = left / right
        else:
            raise ValueError("Operador no soportado")

        result.replace([math.inf, -math.inf], pd.NA, inplace=True)

        return result

    # -------------------------
    # INSERCIÓN DE COLUMNA
    # -------------------------
    def insert_column(self, result: pd.Series):
        if self.insert_after and self.insert_after in self.df.columns:
            idx = self.df.columns.get_loc(self.insert_after) + 1
            self.df.insert(idx, self.new_column_name, result)
        else:
            self.df[self.new_column_name] = result

    # -------------------------
    # EJECUCIÓN GENERAL
    # -------------------------
    def execute(self):
        result = self.calculate()
        error_count = int(result.isna().sum())

        self.insert_column(result)

        return self.df, error_count
