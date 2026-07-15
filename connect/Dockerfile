FROM confluentinc/cp-kafka-connect:7.5.0

USER root

# Install the Debezium Postgres connector from Maven Central
# into a path already on the Connect plugin.path
RUN mkdir -p /usr/share/confluent-hub-components/debezium-connector-postgres \
    && curl -L https://repo1.maven.org/maven2/io/debezium/debezium-connector-postgres/2.5.0.Final/debezium-connector-postgres-2.5.0.Final-plugin.tar.gz -o /tmp/plugin.tar.gz \
    && tar -xf /tmp/plugin.tar.gz -C /usr/share/confluent-hub-components/debezium-connector-postgres --strip-components=1 \
    && rm /tmp/plugin.tar.gz \
    && chmod -R 755 /usr/share/confluent-hub-components/

USER appuser
