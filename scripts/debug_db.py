import psycopg2
from psycopg2 import OperationalError

DB_HOST = "127.0.0.1"
DB_PORT = "5432"
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASS = "postgres"

print(f"Connecting to {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME} ...")

try:
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )
    print("Connected.")

    cur = conn.cursor()
    cur.execute("SELECT version();")
    print(f"Server version: {cur.fetchone()[0]}")

    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
    print("Tables:", [t[0] for t in cur.fetchall()])

    conn.close()

except OperationalError as e:
    print("Connection failed:")
    print(e)
    if "password authentication" in str(e):
        print("Hint: wrong username or password.")
    elif "Connection refused" in str(e):
        print("Hint: nothing listening on this host/port - is the container running?")
    elif "database" in str(e) and "does not exist" in str(e):
        print(f"Hint: database '{DB_NAME}' does not exist.")
