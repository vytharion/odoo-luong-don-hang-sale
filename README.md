# odoo-luong-don-hang-sale

Companion repository for the article at <https://odoo.nicedx.com/odoo-luong-don-hang-sale/>.

A small Odoo 19 addon (`sale_workflow_demo`) that walks the full Sale Order pipeline — Quotation, Sales Order, Invoice, Payment — and bolts on three pieces of automation that most production deployments need: a computed workflow stage badge on the order form, an auto-invoice toggle that fires the moment the order is confirmed, and a scheduled action that nudges salespeople when payments slip past their due date.

## What this project demonstrates

1. Lesson 1 — Module scaffold (`__manifest__.py`, `__init__.py`, package layout) that depends on the upstream `sale_management` and `account` modules.
2. Lesson 2 — Extending `sale.order` with a computed `workflow_stage` field that mirrors the document lifecycle without writing to the database on every recompute.
3. Lesson 3 — Overriding `action_confirm` to automatically create a draft invoice when a customer-side checkbox is enabled, without breaking the standard flow.
4. Lesson 4 — XML view inheritance to surface the new field as a colored badge in the form header and a sortable column in the tree view.
5. Lesson 5 — A `ir.cron` scheduled action that scans overdue invoices linked to sale orders and posts an internal note to the salesperson responsible for the deal.

## Tech stack

- Python 3.10+
- Odoo 19 (Community Edition)
- XML view inheritance + ORM domain language
- Standard `unittest`-based Odoo tests (run via `odoo-bin --test-enable`)

## Prerequisites

- Python 3.10 or newer
- An Odoo 19 source checkout, see <https://github.com/odoo/odoo> (branch `19.0`)
- PostgreSQL 14+ running locally on port 5432
- Optional: Docker + `docker compose` for the disposable test environment

## Quick start

```bash
git clone https://github.com/vytharion/odoo-luong-don-hang-sale
cd odoo-luong-don-hang-sale

# Symlink the addon into your Odoo addons-path, then:
odoo-bin -c odoo.conf -i sale_workflow_demo --stop-after-init -d test_db

# Or run the manifest sanity check without Odoo:
python3 -c "import ast; ast.literal_eval(open('sale_workflow_demo/__manifest__.py').read()); print('manifest OK')"
```

Expected output: `manifest OK` (without Odoo) or a clean install log ending in `Modules loaded.`

## Commit walkthrough

Step through the lessons chronologically. Each commit leaves the addon installable.

| Step | Commit | Description |
|---|---|---|
| 1 | [`5cc8a13`](https://github.com/vytharion/odoo-luong-don-hang-sale/commit/5cc8a13) | Addon scaffold: manifest + package layout |
| 2 | [`6f11cbf`](https://github.com/vytharion/odoo-luong-don-hang-sale/commit/6f11cbf) | `workflow_stage` computed field on sale.order |
| 3 | [`35c3431`](https://github.com/vytharion/odoo-luong-don-hang-sale/commit/35c3431) | Auto-invoice via `action_confirm` override |
| 4 | [`10d7dfc`](https://github.com/vytharion/odoo-luong-don-hang-sale/commit/10d7dfc) | Form + tree + search XML view inheritance |
| 5 | [`5e0dc44`](https://github.com/vytharion/odoo-luong-don-hang-sale/commit/5e0dc44) | Payment follow-up `ir.cron` scheduled action |

To replay a specific step:

```bash
git checkout 5cc8a13   # lesson 1
odoo-bin -c odoo.conf -i sale_workflow_demo --stop-after-init -d test_db
```

See the [article](https://odoo.nicedx.com/odoo-luong-don-hang-sale/) for the narrative.

## Repo layout

```
sale_workflow_demo/
  __manifest__.py        — addon descriptor (name, version, depends, data)
  __init__.py            — Python package marker
  models/
    __init__.py
    sale_order.py        — extension of sale.order with workflow_stage + auto-invoice
  views/
    sale_order_views.xml — form + tree inherited views
  data/
    ir_cron.xml          — scheduled action: payment follow-up
  security/
    ir.model.access.csv  — access rules (read-only — we extend an existing model)
```

## License

MIT.
