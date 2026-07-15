import os
import csv

scripts_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(scripts_dir)
data_dir = os.path.join(project_dir, 'data')

os.makedirs(data_dir, exist_ok=True)

users_data = [
    ["user_id", "name", "email", "country"],
    [1, "Jan Kowalski", "jan@example.com", "PL"],
    [2, "Anna Nowak", "anna@test.com", "PL"],
    [3, "John Doe", "john@usa.com", "USA"],
    [4, "Alice Smith", "alice@uk.co", "UK"],
    [5, "Marek Zegarek", "marek@pl.pl", "PL"]
]

products_data = [
    ["product_id", "product_name", "category", "price"],
    [101, "Laptop Dell", "Electronics", 3500.00],
    [102, "Myszka Logitech", "Electronics", 150.50],
    [103, "Krzeslo biurowe", "Furniture", 800.00],
    [104, "Monitor Samsung", "Electronics", 1200.00],
    [105, "Biurko", "Furniture", 600.00]
]

orders_data = [
    ["order_id", "user_id", "product_id", "quantity", "order_date"],
    [5001, 1, 101, 1, "2024-01-20 10:00:00"],
    [5002, 2, 102, 2, "2024-01-20 10:15:00"],
    [5003, 1, 103, 1, "2024-01-20 10:30:00"],
    [5004, 3, 101, 1, "2024-01-20 11:00:00"],
    [5005, 4, 105, 1, "2024-01-20 11:45:00"],
    [5006, 5, 102, 5, "2024-01-20 12:00:00"]
]


def write_csv(filename, data):
    filepath = os.path.join(data_dir, filename)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerows(data)
    print(f"Created {filepath}")


write_csv('users.csv', users_data)
write_csv('products.csv', products_data)
write_csv('orders.csv', orders_data)

print("Done. You can now run generator.py")
