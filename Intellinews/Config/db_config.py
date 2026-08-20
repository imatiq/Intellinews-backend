import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

driver = os.getenv("driver")
server = os.getenv("server")
database = os.getenv("database")
uid = os.getenv("uid")
pswd = os.getenv("pswd")

connection_string = f"{driver + server + database + uid + pswd}"
print(connection_string)

def get_connection():
    conn = pyodbc.connect(connection_string)
    return conn
print('done 5')
get_connection()
