# Modern Data Lakehouse Architecture

## Evolution from Data Lakes to Lakehouses
Traditional Data Warehouses offer ACID transactions and fast BI queries but struggle with unstructured data and high storage costs. Data Lakes (e.g., Amazon S3, Azure ADLS) store cheap Parquet files but lack transactional consistency. The **Data Lakehouse** unifies both using open table formats such as **Apache Iceberg** and **Delta Lake**.

## Open Table Formats
Apache Iceberg and Delta Lake add a metadata transaction log atop Parquet files stored in object storage, enabling:
- **ACID Transactions**: Concurrent readers and writers without corrupting tables.
- **Time Travel**: Querying historical table snapshots for reproducibility and auditability.
- **Schema Evolution**: Adding, renaming, or reordering columns safely without rewriting petabytes of data.

## Medallion Architecture
Lakehouse pipelines are commonly organized into three progressive quality tiers:
1. **Bronze Layer (Raw)**: Immutable, append-only ingestion of raw JSON, CSV, or Kafka event streams with ingestion timestamps.
2. **Silver Layer (Cleaned & Conformed)**: Deduplicated, schema-validated, and enriched tables joined with master dimensions.
3. **Gold Layer (Curated Business Aggregates)**: Star-schema fact and dimension tables optimized for Power BI dashboards, executive KPIs, and ML feature stores.

## Compute Engines
Distributed engines like **Apache Spark** process large-scale ETL across Bronze-to-Silver-to-Gold, while **DuckDB** and **Trino** provide low-latency vectorized SQL analytics directly over Iceberg/Parquet tables.
