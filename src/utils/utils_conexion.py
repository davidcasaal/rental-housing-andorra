import duckdb
import pandas as pd
import logging

def duckdb_to_df(absolute_path,tabla) -> pd.DataFrame:
    """
    Convierte Duckdb a un DataFrame de pandas.
    """
    try:
        conn = duckdb.connect(absolute_path)    
        conn.execute("")
        df = pd.read_sql(f"SELECT * FROM {tabla}", conn)
        logging.info(f"Se ha importado {tabla} desde: {absolute_path}")
        return df
    except Exception as e:
        logging.error(f"Error al convertir DuckDB a DataFrame: {e}")
        return pd.DataFrame()