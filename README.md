# Multi-Store E-commerce Automation Hub

A Python sync service that normalizes fake Shopify, marketplace, and wholesale store feeds into one order, inventory, and pricing model.

## Tech Stack

- Python 3
- SQLite
- JSON adapters
- inventory reconciliation
- CLI reporting

## How To Run

```bash
python app.py
```

The script writes a machine-readable report to `outputs/report.json`. Dashboard-oriented projects may also write an HTML file under `outputs/` that can be opened locally.

## Example Output

```text
orders synced: 6
price mismatches:
- MOUSE-01: $29.99 to $37.99
low stock:
- shopify MOUSE-01: 8 units
- marketplace MOUSE-01: 6 units
- wholesale HUB-02: 7 units
```

## Why This Matters

This mirrors the kind of API automation and multi-store cleanup work that reduces manual operations effort across many storefronts.
