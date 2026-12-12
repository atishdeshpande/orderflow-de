# OrderFlow-DE: End-to-End Data Pipeline & Quality Platform

An end-to-end Data Engineering portfolio project demonstrating **Java**, **Python**, **SQL**, **MySQL**, **ETL**, **Data Validation**, **Data Modelling**, and **AWS (S3, Lambda, RDS)**.

## Architecture
1. **Java Ingestion Producer (`java-producer/`)**: Generates realistic e-commerce order & customer JSON batches (including intentional dirty records for QA testing) and writes to local staging or AWS S3.
2. **Python ETL & Data Validation Engine (`python-etl/`)**: Extracts raw JSON batches, enforces schema/null/range/duplicate rules, routes failed records to a quarantine table, loads valid records into a **Star Schema**, and logs source-to-target reconciliation metrics.
3. **MySQL Star Schema (`sql/`)**: `dim_customer`, `dim_product`, `dim_date`, `fact_orders`, `stg_orders`, `quarantine_orders`, and `dq_audit_log`.
4. **AWS Integration**: `lambda_handler.py` provides an S3-triggered AWS Lambda entrypoint targeting S3 + RDS MySQL.

## Quick Start (Local)
### 1. Run Python ETL & Validation Demo (Zero Setup)
```bash
cd python-etl
python3 etl_pipeline.py --mode local
pytest -v
```

### 2. Run with MySQL via Docker
```bash
docker compose up -d
# MySQL initializes automatically using sql/01_schema.sql
```
Set `DB_BACKEND=mysql` and run:
```bash
python3 python-etl/etl_pipeline.py --mode mysql
```

### 3. Build & Run Java Producer
```bash
cd java-producer
mvn clean package
java -jar target/order-producer-1.0.0.jar ../data/raw
```
