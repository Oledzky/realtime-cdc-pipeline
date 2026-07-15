import requests
import json

url = "http://localhost:8083/connectors"
headers = {"Content-Type": "application/json"}

payload = {
    "name": "postgres-connector",
    "config": {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "database.hostname": "postgres",
        "database.port": "5432",
        "database.user": "user",
        "database.password": "password",
        "database.dbname": "mydb",
        "topic.prefix": "dbserver1",
        "plugin.name": "pgoutput",
        "table.include.list": "public.users,public.products,public.orders",
        "key.converter": "io.confluent.connect.avro.AvroConverter",
        "key.converter.schema.registry.url": "http://schema-registry:8081",
        "value.converter": "io.confluent.connect.avro.AvroConverter",
        "value.converter.schema.registry.url": "http://schema-registry:8081"
    }
}

try:
    # Re-register from scratch if the connector already exists
    check = requests.get(f"{url}/postgres-connector")
    if check.status_code == 200:
        print("Connector already exists, deleting old version...")
        requests.delete(f"{url}/postgres-connector")

    response = requests.post(url, headers=headers, data=json.dumps(payload))

    if response.status_code == 201:
        print("Connector registered, Debezium is now streaming changes.")
    else:
        print(f"Registration failed: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"Connection error: {e}")
