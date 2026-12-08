import pyodbc


def get_connection():
    connection = pyodbc.connect(
        "DRIVER={SQL Server};"
        "SERVER=localhost\\SQLEXPRESS;"
        "DATABASE=MiniAgriassistDB;"
        "Trusted_Connection=yes;"
    )
    return connection