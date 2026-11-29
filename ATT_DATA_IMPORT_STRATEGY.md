# ATT 2.0: Safe Data Import Architecture & Execution Strategy
**Institution**: Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project**: Automatic Timetable Generator (ATT)  
**Deliverable**: Task 8 — Data Ingestion & Import Strategy  
**Status**: ARCHITECTED (Non-Destructive)  

---

## 1. Principles of Data Ingestion Safety

To protect live Supabase institutional data and prevent catastrophic foreign-key cascades, data ingestion follows strict transactional guidelines:

1. **Dry-Run Validation First**: Every dataset must pass automated pre-flight checks using `scripts/validation/data_validator.py` before any SQL operation is permitted.
2. **Topological Ingestion**: Records are imported tier-by-tier in accordance with `ATT_IMPORT_ORDER_RECOMMENDED.txt`.
3. **Idempotent Inserts**: All import SQL queries utilize `ON CONFLICT (id) DO NOTHING` or `ON CONFLICT DO UPDATE` to prevent duplicate primary key crashes.
4. **Foreign-Key Safe Transactions**:
   - In Supabase SQL Editor: Wrapping batches in transactions (`BEGIN ... COMMIT`).
   - For bulk migrations: Setting `SET session_replication_role = replica;` during initial seeding, immediately followed by `SET session_replication_role = DEFAULT;`.
5. **No Blind Auth Generation**: `profiles` records link to existing or mocked Supabase Auth UUIDs without programmatically invoking destructive auth deletion APIs.

---

## 2. Ingestion Workflows

### Approach A: 1-Click SQL Batch Seeding (Recommended for Dev/Staging)
- **Source**: `scripts/supabase_import_all_data.sql` (361 KB, 1,357 records).
- **Procedure**:
  1. Open Supabase Project Dashboard -> SQL Editor.
  2. Paste `scripts/supabase_import_all_data.sql`.
  3. Execute in a single atomic transaction.

### Approach B: Scripted API Ingestion with Rollback (Production Data)
- **Tool**: Standalone Python ingestion script (`scripts/import_amrita_data.py`).
- **Procedure**:
  1. Parse CSV rows.
  2. Perform pre-flight referential check in memory.
  3. Insert via PostgREST bulk endpoints in chunks of 100 rows.
  4. Log progress and record audit entries in `admin_activity`.

---

## 3. Rollback & Disaster Recovery Protocol

If an import fails midway:
1. Identify the failing table tier from `admin_activity` logs.
2. The transaction rollback will revert the active batch.
3. If partial tables were committed in non-transactional mode, execute tier-reverse deletion:
   $$\text{Tier 7} \rightarrow \text{Tier 6} \rightarrow \text{Tier 5} \rightarrow \text{Tier 4} \rightarrow \text{Tier 3} \rightarrow \text{Tier 2} \rightarrow \text{Tier 1}$$
   *(Never execute broad `DROP TABLE` or unconstrained `DELETE`).*
