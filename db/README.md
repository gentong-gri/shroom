# Database Layer — Jamur Tiram ERP

Canonical PostgreSQL schema for the multi-tenant SaaS ERP (mushroom cultivation).

> Catatan 2026-12-01: skema di folder ini adalah referensi PostgreSQL yang
> belum disinkronkan dengan seluruh perubahan model Django terkini. Salah satu
> perbedaan terbaru: Django memakai relasi banyak-ke-banyak
> `Material.production_phases`, sedangkan file SQL di sini masih memakai
> `material.production_phase_id`. Sumber kebenaran runtime adalah migrasi
> Django di `tenancy/migrations/`; jangan memakai SQL ini sebagai dasar
> migrasi produksi sampai diselaraskan.

## Overview

- **Schema**: `erp` (all domain + Django tables)
- **Multi-tenancy**: Shared schema + `tenant_id` + PostgreSQL RLS
- **Extensions**: `pgcrypto`, `btree_gist` (in `public`)
- **Roles**: `erp_migrator` (owner), `erp_app` (NOBYPASSRLS, runtime), `erp_ro` (read-only), `platform_admin` (BYPASSRLS)
- **Session context**: `SET LOCAL app.tenant_id = <id>; SET LOCAL app.user_id = <id>;`
- **Function search path**: every function pins `search_path = erp, public`, so callers do not need to set it manually.

## Quick Start

```bash
# Fresh database
createdb -h localhost -p 5432 -U postgres mydb
psql -h localhost -p 5432 -U postgres -d mydb -f db/00_schema.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/10_tables.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/20_identity.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/30_functions.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/40_constraints.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/50_indexes.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/60_foreign_keys.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/70_triggers.sql
psql -h localhost -p 5432 -U postgres -d mydb -f db/80_rls_policies.sql
```

Or use the migration script (it applies all files in one transaction):

```bash
chmod +x scripts/db_migrate.sh
./scripts/db_migrate.sh mydb
```

## File Order (Dependency-Safe)

| File | Contents |
|------|----------|
| `00_schema.sql` | Schema + extensions |
| `10_tables.sql` | All tables (domain + Django) |
| `20_identity.sql` | Sequences / identity columns |
| `30_functions.sql` | PL/pgSQL functions & trigger functions |
| `40_constraints.sql` | PK, UK, CHECK, EXCLUSION |
| `50_indexes.sql` | Indexes + partition index attaches |
| `60_foreign_keys.sql` | FK constraints |
| `70_triggers.sql` | Trigger definitions |
| `80_rls_policies.sql` | RLS enable + policies |

## Key Domain Tables

| Table | Purpose |
|-------|---------|
| `tenant` | Tenant record (slug, name, status) |
| `app_user` | Django-compatible user (password, username, email, is_staff, is_superuser, is_active) |
| `user_profile` | Extended profile (phone, theme, locale, email_verified, failed_login_count) |
| `membership` | User ↔ Tenant (role: owner/operator/viewer) |
| `grade` | Harvest grades per tenant (A, B, C, REJECT) |
| `uom` | Units of measure with conversion factors |
| `variety` | Mushroom varieties |
| `recipe` / `recipe_version` | Production recipes |
| `lot` | Production lot (phases: mixing → … → fruiting → harvested) |
| `harvest` | Harvest events (multi-flush, `flush_no`, `grade_id`, `available_quantity` generated) |
| `material` / `material_balance` | Materials with weighted-average cost |
| `sales_order` / `sales_order_line` | Credit sales (status: draft → confirmed → invoiced) |
| `pos_sale` / `pos_sale_line` | Cash/POS sales (status: draft → posted) |
| `invoice` / `invoice_line` | Polymorphic (source: sales_order_id XOR pos_sale_id) |
| `payment` | Payments with guard (only on issued/partially_paid/overdue) |
| `stock_allocation` | Single source of truth for reservations (`active → consumed/released`) |
| `sync_change_log` | Offline sync changelog (server_seq, tenant_id, entity_type, entity_id, operation, payload) |
| `idempotency_key` | Idempotent API requests |
| `audit_log` | Monthly partitioned audit trail, append-only (retention: drop old partitions) |

## Core Functions

| Function | Purpose |
|----------|---------|
| `provision_tenant(slug, name, owner_user_id)` | Creates tenant + seeds grade/uom/phase/doc_sequence |
| `next_doc_number(tenant_id, doc_type, date)` | Atomic document numbering (INV-YYYYMM-NNNNN) |
| `confirm_sales_order(order_id)` | Reserves stock via `stock_allocation` |
| `cancel_sales_order(order_id)` | Releases reservations (draft/confirmed only) |
| `post_pos_sale(sale_id)` | Consumes available stock immediately |
| `void_pos_sale(sale_id)` | Reverses posted POS stock (requires any linked invoice to be voided first) |
| `issue_invoice(invoice_id)` | Converts reservations → sold, updates order status |
| `void_invoice(invoice_id)` | Reverses sold quantity, restores reservations and order status |
| `allocate_stock(tenant, harvest, ref_type, ref_id, ref_line_id, qty)` | Low-level reservation |
| `consume_reservation(tenant, order_line_id, qty)` | Converts reservation → sale |
| `ensure_monthly_partitions(parent_regclass, months_ahead)` | Creates timezone-safe monthly partitions on demand, including RLS and id defaults |

## Naming Conventions

| Object | Pattern |
|--------|---------|
| Primary key | `pk_<table>` |
| Foreign key | `fk_<table>__<col1>_<col2>...` |
| Unique constraint | `uq_<table>__<col1>_<col2>...` |
| Check constraint | `ck_<table>__<description>` |
| Exclusion constraint | `ex_<table>__period` |
| Not-null constraint | `nn_<table>__<col>` |
| Index (non-unique) | `ix_<table>__<col1>_<col2>...` |
| Index (unique) | `ux_<table>__<col1>_<col2>...` |
| Partial index | `..._partial` suffix |

## Sync Columns (Offline-First)

Syncable domain tables (those carrying a `trg_<table>__sync` trigger) have:
- `public_id uuid DEFAULT gen_random_uuid()` — stable cross-device ID
- `version int DEFAULT 1` — optimistic lock, bumped by `trg_<table>__bump_version`
- `updated_at timestamptz DEFAULT now()` — server timestamp, maintained by `trg_<table>__updated_at`

Unique index on `(tenant_id, public_id)` (or `public_id` for platform tables).
Append-only logs (`audit_log`, `sync_change_log`) and junction tables do not
participate in offline sync.

## RLS Policy

Default policy `tenant_isolation` on all tables with `tenant_id`:
```sql
USING (tenant_id = current_tenant_id())
WITH CHECK (tenant_id = current_tenant_id())
```

Exceptions:
- `role` — system roles visible to all (`tenant_id IS NULL`)
- `membership` — users see their own memberships
- `user_role` — users see their own roles

## Document Status Machines

**sales_order**: `draft → confirmed → partially_invoiced → invoiced → closed` (or `cancelled` from draft/confirmed)
**pos_sale**: `draft → posted → void` (or `cancelled` from draft)
**invoice**: `draft → issued → partially_paid → paid` (or `overdue`, or `void` from draft/issued/partially_paid/overdue). Payment reversal/void may move `paid` back to `partially_paid`/`issued`/`overdue`.

## Running Tests

```bash
psql -X -h localhost -p 5432 -U postgres -d testdb -v ON_ERROR_STOP=1 \
  -f db/test_domain.sql
```

Tests cover:
1. Tenant provisioning, seed data, and document numbering
2. Multi-flush harvest and lot phase advancement
3. Sales order/POS double-count fix (reservation vs. direct sale)
4. Payment guard and paid/partial/overdue recomputation
5. Lot phase guard (no mixing → harvested jump)
6. Invoice polymorphic source constraint
7. Invoice issue/void with reservation restoration and safe re-invoicing
8. Membership audit trigger and tenant-context cleanup
9. Monthly partition creation (timezone-safe, RLS enabled)
10. Sync columns present
11. POS void reverses sold stock

The test script creates disposable tenants/data with random suffixes. Run it only
against a scratch or test database.

## Migration from Legacy

Legacy `produksi_*` tables/columns/functions were renamed:
- 71 tables renamed (`produksi_tenant` → `tenant`, etc.)
- 50 columns renamed (`qty_in` → `input_quantity`, `subtotal` → `subtotal_amount`, etc.)
- 574 constraints renamed to new convention
- 55 indexes renamed to new convention
- Legacy function bodies rewritten via `pg_dump` + sed pass

## Roles & Grants

```sql
-- erp_app: runtime role (NOBYPASSRLS)
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA erp TO erp_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA erp TO erp_app;
REVOKE UPDATE, DELETE ON audit_log, sync_change_log FROM erp_app;
REVOKE INSERT ON tenant FROM erp_app;  -- use provision_tenant()

-- erp_ro: read-only
GRANT SELECT ON ALL TABLES IN SCHEMA erp TO erp_ro;

-- platform_admin: provisioning (BYPASSRLS)
GRANT EXECUTE ON FUNCTION provision_tenant(text, text, bigint) TO platform_admin;
```

## Version

Canonical rebuild for PostgreSQL 16+ — 103 tables, 98 RLS policies, 0 legacy
`produksi_*` names. All functions pin `erp, public` in `search_path`; migrations
are applied atomically by `scripts/db_migrate.sh`.