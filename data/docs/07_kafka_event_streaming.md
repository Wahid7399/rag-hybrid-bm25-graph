# Event-Driven Architecture with Apache Kafka

## Core Concepts
**Apache Kafka** is a distributed, fault-tolerant event streaming platform used for real-time data pipelines, microservice choreography, and change data capture (CDC).
- **Topics & Partitions**: Topics are logical event streams split into ordered, immutable **partitions** distributed across Kafka brokers for horizontal scalability.
- **Consumer Groups**: Multiple consumer instances share a `group.id` so each partition is processed by exactly one consumer in the group, enabling parallel throughput.

## Delivery Semantics
Kafka supports three message delivery guarantees:
1. **At-Most-Once**: Offsets are committed before processing; messages may be lost on failure but never duplicated.
2. **At-Least-Once**: Offsets are committed after processing; no data loss, but duplicates can occur during consumer rebalancing.
3. **Exactly-Once Semantics (EOS)**: Combines idempotent producers (`enable.idempotence=true`) and transactional writes so each event affects downstream state exactly once.

## Schema Registry & Lakehouse Integration
To prevent breaking changes between producers and consumers, teams pair Kafka with a **Schema Registry** enforcing Avro or Protobuf compatibility rules (Backward, Forward, or Full). Downstream, **Apache Spark Structured Streaming** ingests Kafka topics into the Bronze layer of a Data Lakehouse.
