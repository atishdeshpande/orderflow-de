from dataclasses import dataclass
from typing import Any, Dict, List, Set, Tuple

REQUIRED_FIELDS = [
    "order_id",
    "customer_id",
    "product_id",
    "quantity",
    "unit_price",
    "order_timestamp",
]

@dataclass
class ValidationResult:
    valid_records: List[Dict[str, Any]]
    quarantined_records: List[Tuple[Dict[str, Any], str]]
    source_count: int

def validate_batch(records: List[Dict[str, Any]]) -> ValidationResult:
    valid: List[Dict[str, Any]] = []
    quarantined: List[Tuple[Dict[str, Any], str]] = []
    seen_order_ids: Set[str] = set()

    for rec in records:
        missing = [f for f in REQUIRED_FIELDS if rec.get(f) in (None, "")]
        if missing:
            quarantined.append((rec, f"Missing required fields: {', '.join(missing)}"))
            continue

        order_id = str(rec["order_id"]).strip()
        if order_id in seen_order_ids:
            quarantined.append((rec, f"Duplicate order_id in batch: {order_id}"))
            continue

        try:
            qty = int(rec["quantity"])
            price = float(rec["unit_price"])
        except (TypeError, ValueError):
            quarantined.append((rec, "Invalid numeric type for quantity or unit_price"))
            continue

        if qty <= 0:
            quarantined.append((rec, f"Non-positive quantity: {qty}"))
            continue
        if price <= 0:
            quarantined.append((rec, f"Non-positive unit_price: {price}"))
            continue

        seen_order_ids.add(order_id)
        enriched = dict(rec)
        enriched["quantity"] = qty
        enriched["unit_price"] = round(price, 2)
        enriched["total_amount"] = round(qty * price, 2)
        valid.append(enriched)

    return ValidationResult(
        valid_records=valid,
        quarantined_records=quarantined,
        source_count=len(records),
    )
