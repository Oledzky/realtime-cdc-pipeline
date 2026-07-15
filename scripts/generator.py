import time
import pandas as pd
from sqlalchemy import create_engine

DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "mydb"
DB_USER = "user"
DB_PASS = "password"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)


def load_data(file_path):
    return pd.read_csv(file_path)


def simulate_process():
    print("Starting simulation...")

    try:
        users = load_data('../data/users.csv')
        products = load_data('../data/products.csv')

        print("Loading users and products...")
        users.to_sql('users', engine, if_exists='replace', index=False)
        products.to_sql('products', engine, if_exists='replace', index=False)
        print("Static data loaded.")
    except Exception as e:
        print(f"Error loading static data: {e}")
        return

    try:
        orders = load_data('../data/orders.csv')
        print("Simulating orders (one insert every 2 seconds)...")

        # Recreate an empty orders table to define the schema
        orders.head(0).to_sql('orders', engine, if_exists='replace', index=False)

        # Insert row by row so Debezium emits a separate CDC event per order
        for index, row in orders.iterrows():
            pd.DataFrame([row]).to_sql('orders', engine, if_exists='append', index=False)
            print(f"Inserted order id={row['order_id']}")
            time.sleep(2)

    except Exception as e:
        print(f"Error inserting orders: {e}")


if __name__ == "__main__":
    simulate_process()
