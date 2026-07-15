from pyspark.sql import SparkSession
from pyspark.sql.functions import col, expr
from pyspark.sql.avro.functions import from_avro

# Debezium envelope schema, defined manually since spark-avro
# doesn't integrate with Schema Registry out of the box.
schema_json = """
{
  "type": "record",
  "name": "Envelope",
  "fields": [
    {
      "name": "after",
      "type": [
        "null",
        {
          "type": "record",
          "name": "Value",
          "fields": [
            {"name": "order_id", "type": "int"},
            {"name": "user_id", "type": ["null", "int"]},
            {"name": "product_id", "type": ["null", "int"]},
            {"name": "quantity", "type": ["null", "int"]},
            {"name": "order_date", "type": ["null", "long"]}
          ]
        }
      ],
      "default": null
    }
  ]
}
"""

spark = SparkSession.builder \
    .appName("KafkaToMinioDelta") \
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
    .config("spark.hadoop.fs.s3a.access.key", "minio_admin") \
    .config("spark.hadoop.fs.s3a.secret.key", "minio_password") \
    .config("spark.hadoop.fs.s3a.path.style.access", "true") \
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

df_kafka = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:29092") \
    .option("subscribe", "dbserver1.public.orders") \
    .option("startingOffsets", "earliest") \
    .load()

# Strip the 5-byte Confluent wire format header (magic byte + schema ID)
# before Avro deserialization. Delete events (null "after") are skipped.
df_processed = df_kafka \
    .withColumn("avro_bytes", expr("substring(value, 6, length(value)-5)")) \
    .withColumn("decoded", from_avro(col("avro_bytes"), schema_json)) \
    .select("decoded.after.*") \
    .filter(col("order_id").isNotNull())

df_processed.printSchema()

query = df_processed.writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", "s3a://warehouse/checkpoints/orders") \
    .option("path", "s3a://warehouse/orders_delta") \
    .start()

print("Streaming started: Kafka -> MinIO (Delta Lake)")
query.awaitTermination()
