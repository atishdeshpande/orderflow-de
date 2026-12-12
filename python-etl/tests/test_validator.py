from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validator import validate_batch


def test_validate_batch_filters_nulls_negatives_and_duplicates():
    sample = [
        {
            "order_id": "ORD-1",
            "customer_id": "C1",
            "product_id": "P1",
            "quantity": 2,
            "unit_price": 100.0,
            "order_timestamp": "2026-12-12T10:00:00",
        },
        {
            "order_id": "ORD-2",
            "customer_id": None,
            "product_id": "P1",
            "quantity": 1,
            "unit_price": 50.0,
            "order_timestamp": "2026-12-12T10:05:00",
        },
        {
            "order_id": "ORD-3",
            "customer_id": "C2",
            "product_id": "P2",
            "quantity": 1,
            "unit_price": -10.0,
            "order_timestamp": "2026-12-12T10:10:00",
        },
        {
            "order_id": "ORD-1",
            "customer_id": "C1",
            "product_id": "P1",
            "quantity": 2,
            "unit_price": 100.0,
            "order_timestamp": "2026-12-12T10:00:00",
        },
    ]
    res = validate_batch(sample)
    assert res.source_count == 4
    assert len(res.valid_records) == 1
    assert res.valid_records[0]["total_amount"] == 200.0
    assert len(res.quarantined_records) == 3
