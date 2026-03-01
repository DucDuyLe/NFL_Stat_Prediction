from sqlalchemy import create_engine
import urllib

conn_str = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=NFL_Stats;"
    "Trusted_Connection=yes;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={conn_str}")

import pandas as pd

df = pd.read_sql("SELECT * FROM Final_Tackle_Base", con=engine)

df.to_csv("Final_Tackle_Base.csv", index=False)