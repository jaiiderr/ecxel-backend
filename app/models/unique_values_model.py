# app/models/unique_values_model.py
import pandas as pd

class UniqueValuesModel:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def count_unique(self) -> dict:
        """
        Retorna cantidad de valores únicos por columna
        """
        return {
            col: self.df[col].nunique()
            for col in self.df.columns
        }

    def list_unique_categorical(self) -> dict:
        """
        Retorna lista de valores únicos solo para columnas categóricas
        """
        return {
            col: self.df[col].dropna().unique().tolist()
            for col in self.df.select_dtypes(include="object").columns
        }

    def build(self) -> dict:
        """
        Método unificado para el servicio
        """
        return {
            "uniqueValues": self.count_unique(),
            "uniqueValuesList": self.list_unique_categorical()
        }
