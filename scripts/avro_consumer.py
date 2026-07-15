from confluent_kafka import Consumer
from confluent_kafka.serialization import SerializationContext, MessageField
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroDeserializer

conf = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'python-consumer-group-1',
    'auto.offset.reset': 'earliest'
}

schema_registry_client = SchemaRegistryClient({'url': 'http://localhost:8081'})
avro_deserializer = AvroDeserializer(schema_registry_client)

consumer = Consumer(conf)
topic = "dbserver1.public.orders"
consumer.subscribe([topic])

print(f"Listening on topic: {topic}")

try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue
        if msg.error():
            print(f"Consumer error: {msg.error()}")
            continue

        try:
            record = avro_deserializer(msg.value(), SerializationContext(topic, MessageField.VALUE))

            if record is not None:
                # Debezium envelope: "after" holds the new row state (null for deletes)
                payload = record.get('after')

                if payload:
                    print(f"New order: id={payload['order_id']}, product={payload['product_id']}, quantity={payload['quantity']}")
                else:
                    print(f"Non-insert event: {record}")

        except Exception as e:
            print(f"Deserialization error: {e}")

except KeyboardInterrupt:
    print("Consumer stopped.")
finally:
    consumer.close()
