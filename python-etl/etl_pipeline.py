import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from config import PipelineConfig
from validator import validate_batch


def init_sqlite_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS dim_customer (
            customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            customer_city TEXT
        );
        CREATE TABLE IF NOT EXISTS dim_product (
            product_key INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT UNIQUE NOT NULL,
            product_name TEXT NOT NULL,
            category TEXT
        );
        CREATE TABLE IF NOT EXISTS dim_date (
            date_key INTEGER PRIMARY KEY,
            full_date TEXT UNIQUE NOT NULL,
            year_num INTEGER NOT NULL,
            month_num INTEGER NOT NULL,
            day_num INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS fact_orders (
            order_id TEXT PRIMARY KEY,
            customer_key INTEGER NOT NULL,
            product_key INTEGER NOT NULL,
            date_key INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            batch_id TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS quarantine_orders (
            quarantine_id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_payload TEXT NOT NULL,
            order_id TEXT,
            failure_reason TEXT NOT NULL,
            batch_id TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS dq_audit_log (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            source_count INTEGER NOT NULL,
            valid_count INTEGER NOT NULL,
            quarantined_count INTEGER NOT NULL,
            loaded_count INTEGER NOT NULL,
            reconciliation_status TEXT NOT NULL
        );
        """
    )
    conn.commit()


def load_to_sqlite(conn: sqlite3.Connection, batch_id: str, records: List[Dict[str, Any]]) -> Dict[str, int]:
    result = validate_batch(records)
    cur = conn.cursor()
    loaded_count = 0

    for rec in result.valid_records:
        cur.execute(
            """
            INSERT INTO dim_customer (customer_id, customer_name, customer_city)
            VALUES (?, ?, ?)
            ON CONFLICT(customer_id) DO UPDATE SET
                customer_name = excluded.customer_name,
                customer_city = excluded.customer_city
            """,
            (rec["customer_id"], rec.get("customer_name", "Unknown"), rec.get("customer_city")),
        )
        cur.execute("SELECT customer_key FROM dim_customer WHERE customer_id = ?", (rec["customer_id"],))
        customer_key = cur.fetchone()[0]

        cur.execute(
            """
            INSERT INTO dim_product (product_id, product_name, category)
            VALUES (?, ?, ?)
            ON CONFLICT(product_id) DO UPDATE SET
                product_name = excluded.product_name,
                category = excluded.category
            """,
            (rec["product_id"], rec.get("product_name", "Unknown"), rec.get("category")),
        )
        cur.execute("SELECT product_key FROM dim_product WHERE product_id = ?", (rec["product_id"],))
        product_key = cur.fetchone()[0]

        dt = datetime.fromisoformat(rec["order_timestamp"])
        date_key = int(dt.strftime("%Y%m%d"))
        cur.execute(
            """
            INSERT OR IGNORE INTO dim_date (date_key, full_date, year_num, month_num, day_num)
            VALUES (?, ?, ?, ?, ?)
            """,
            (date_key, dt.strftime("%Y-%m-%d"), dt.year, dt.month, dt.day),
        )

        cur.execute(
            """
            INSERT INTO fact_orders (order_id, customer_key, product_key, date_key, quantity, unit_price, total_amount, batch_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET
                quantity = excluded.quantity,
                unit_price = excluded.unit_price,
                total_amount = excluded.total_amount,
                batch_id = excluded.batch_id
            """,
            (
                rec["order_id"],
                customer_key,
                product_key,
                date_key,
                rec["quantity"],
                rec["unit_price"],
                rec["total_amount"],
                batch_id,
            ),
        )
        loaded_count += 1

    for bad_rec, reason in result.quarantined_records:
        cur.execute(
            """
            INSERT INTO quarantine_orders (raw_payload, order_id, failure_reason, batch_id)
            VALUES (?, ?, ?, ?)
            """,
            (json.dumps(bad_rec), bad_rec.get("order_id"), reason, batch_id),
        )

    recon_ok = (
        loaded_count == len(result.valid_records)
        and result.source_count == (len(result.valid_records) + len(result.quarantined_records))
    )
    status = "PASS" if recon_ok else "MISMATCH"
    cur.execute(
        """
        INSERT INTO dq_audit_log (batch_id, source_count, valid_count, quarantined_count, loaded_count, reconciliation_status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            batch_id,
            result.source_count,
            len(result.valid_records),
            len(result.quarantined_records),
            loaded_count,
            status,
        ),
    )
    conn.commit()
    return {
        "source_count": result.source_count,
        "valid_count": len(result.valid_records),
        "quarantined_count": len(result.quarantined_records),
        "loaded_count": loaded_count,
        "status": status,
    }


def run_local(cfg: PipelineConfig) -> None:
    raw_path = Path(cfg.raw_dir)
    batch_files = sorted(raw_path.glob("*.json"))
    if not batch_files:
        raise FileNotFoundError(f"No JSON batch files found in {raw_path.resolve()}")

    Path(cfg.sqlite_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(cfg.sqlite_path)
    init_sqlite_schema(conn)

    for bf in batch_files:
        records = json.loads(bf.read_text(encoding="utf-8"))
        summary = load_to_sqlite(conn, bf.stem, records)
        print(f"[{bf.name}] -> {summary}")
    conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OrderFlow-DE ETL & Data Validation Runner")
    parser.add_argument("--mode", choices=["local", "mysql"], default="local")
    args = parser.parse_args()

    config = PipelineConfig(mode=args.mode)
    if args.mode == "local":
        run_local(config)
    else:
        raise NotImplementedError("Use mysql-connector-python with sql/01_schema.sql in AWS RDS/Docker mode.")
