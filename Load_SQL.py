import pandas as pd
from sqlalchemy import create_engine
import urllib

# Load the CSV
player = pd.read_csv(r"C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\testing.csv")
team  = pd.read_csv(r"C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\team_stat.csv")

# Define ODBC connection string and encode it
connection_string = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=NFL_Stats;"
    "Trusted_Connection=yes;"
)

# Create proper SQLAlchemy engine
engine = create_engine("mssql+pyodbc:///?odbc_connect=" + connection_string)

# Write to SQL
player.to_sql("NFL_Tackles", con=engine, if_exists="replace", index=False)
team.to_sql("NFL_Team_Stats", con=engine, if_exists="replace", index=False)
# engine.dispose()  # Optional: Close the connection when done