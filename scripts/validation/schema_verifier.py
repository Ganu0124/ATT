"""
schema_verifier.py — Deep verification across:
1. scripts/supabase_migration.sql (PostgreSQL DDL)
2. prisma/schema.prisma (Prisma ORM)
3. backend/app/models/ (SQLAlchemy models)
"""
import re
import ast
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

def parse_sql_schema():
    sql_path = BASE_DIR / "scripts" / "supabase_migration.sql"
    with open(sql_path, "r", encoding="utf-8") as f:
        content = f.read()

    tables = {}
    current_table = None
    
    # Extract CREATE TABLE statements
    for line in content.splitlines():
        m = re.match(r"CREATE TABLE IF NOT EXISTS public\.(\w+)\s*\(", line, re.IGNORECASE)
        if m:
            current_table = m.group(1)
            tables[current_table] = {
                "columns": {},
                "primary_key": [],
                "foreign_keys": [],
                "unique_constraints": [],
            }
            continue
        if current_table:
            if line.strip().startswith(");"):
                current_table = None
                continue
            
            # Check for inline or table constraints
            line_str = line.strip()
            if line_str.upper().startswith("CONSTRAINT") or line_str.upper().startswith("PRIMARY KEY"):
                pk_m = re.search(r"PRIMARY KEY\s*\(([^)]+)\)", line_str, re.IGNORECASE)
                if pk_m:
                    tables[current_table]["primary_key"].extend([c.strip() for c in pk_m.group(1).split(",")])
                continue

            # Column definition
            col_m = re.match(r"^\s*(\w+)\s+([A-Za-z0-9_()\[\]]+)(.*)", line)
            if col_m:
                cname = col_m.group(1)
                ctype = col_m.group(2)
                crest = col_m.group(3)
                if cname.upper() in ("CONSTRAINT", "PRIMARY", "FOREIGN", "UNIQUE", "CHECK"):
                    continue
                
                is_pk = "PRIMARY KEY" in crest.upper()
                is_nullable = "NOT NULL" not in crest.upper() and not is_pk
                is_unique = "UNIQUE" in crest.upper()
                
                # Default
                def_m = re.search(r"DEFAULT\s+([^,]+)", crest, re.IGNORECASE)
                default_val = def_m.group(1).strip() if def_m else None
                
                # References
                ref_m = re.search(r"REFERENCES\s+public\.(\w+)\((\w+)\)", crest, re.IGNORECASE)
                fk = None
                if ref_m:
                    fk = {"target_table": ref_m.group(1), "target_col": ref_m.group(2)}
                    tables[current_table]["foreign_keys"].append({"column": cname, **fk})
                
                if is_pk:
                    tables[current_table]["primary_key"].append(cname)
                if is_unique:
                    tables[current_table]["unique_constraints"].append(cname)

                tables[current_table]["columns"][cname] = {
                    "type": ctype,
                    "nullable": is_nullable,
                    "default": default_val,
                    "is_pk": is_pk,
                    "is_unique": is_unique,
                    "fk": fk,
                }

    # Also parse standalone ALTER TABLE ... ADD CONSTRAINT FOREIGN KEY
    for m in re.finditer(r"ALTER TABLE\s+(?:ONLY\s+)?public\.(\w+)\s+ADD CONSTRAINT\s+\w+\s+FOREIGN KEY\s*\(([^)]+)\)\s+REFERENCES\s+public\.(\w+)\(([^)]+)\)", content, re.IGNORECASE):
        tbl = m.group(1)
        col = m.group(2).strip()
        target_tbl = m.group(3)
        target_col = m.group(4).strip()
        if tbl in tables:
            tables[tbl]["foreign_keys"].append({"column": col, "target_table": target_tbl, "target_col": target_col})

    return tables

def parse_prisma_schema():
    prisma_path = BASE_DIR / "prisma" / "schema.prisma"
    with open(prisma_path, "r", encoding="utf-8") as f:
        content = f.read()

    models = {}
    current_model = None
    
    for line in content.splitlines():
        m = re.match(r"model\s+(\w+)\s*\{", line)
        if m:
            current_model = m.group(1)
            models[current_model] = {
                "fields": {},
                "map": None
            }
            continue
        if current_model:
            line_s = line.strip()
            if line_s.startswith("}"):
                current_model = None
                continue
            if not line_s or line_s.startswith("//"):
                continue
            if line_s.startswith("@@map("):
                map_m = re.search(r'@@map\("([^"]+)"\)', line_s)
                if map_m:
                    models[current_model]["map"] = map_m.group(1)
                continue
            if line_s.startswith("@@"):
                continue
            
            parts = line_s.split()
            if len(parts) >= 2:
                fname = parts[0]
                ftype = parts[1]
                fattrs = " ".join(parts[2:])
                is_id = "@id" in fattrs
                is_unique = "@unique" in fattrs
                is_optional = ftype.endswith("?")
                
                # Check for @map
                map_m = re.search(r'@map\("([^"]+)"\)', fattrs)
                col_name = map_m.group(1) if map_m else fname
                
                # In Prisma, relations are either explicit @relation or the type is a model/enum
                # If it's a relation to another model (not enum/scalar), it doesn't represent a physical column unless it has @relation(fields: [x])
                is_relation = "@relation" in fattrs or (ftype.endswith("[]")) or (ftype[0].isupper() and not ftype in ("String", "Int", "Boolean", "DateTime", "Float", "Decimal", "Json", "Bytes", "BigInt") and "@map" not in fattrs and "@db." not in fattrs and "(" not in ftype)
                
                # But wait, enums like RoomType are upper case and map to column
                if ftype in ("UserRole", "RoomType", "SubjectType", "DayOfWeek", "TimetableStatus", "LeaveStatus", "ConflictType", "NotificationType"):
                    is_relation = False

                models[current_model]["fields"][fname] = {
                    "type": ftype,
                    "db_name": col_name,
                    "is_id": is_id,
                    "is_unique": is_unique,
                    "is_optional": is_optional,
                    "is_relation": is_relation,
                    "raw_attrs": fattrs
                }
    return models

def parse_sqla_models():
    models = {}
    
    for fname in ["backend/app/models/profile.py", "backend/app/models/models.py"]:
        fpath = BASE_DIR / fname
        with open(fpath, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())
        
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                tablename = None
                cols = {}
                relations = []
                for item in node.body:
                    if isinstance(item, ast.Assign):
                        for target in item.targets:
                            if isinstance(target, ast.Name) and target.id == "__tablename__":
                                if isinstance(item.value, ast.Constant):
                                    tablename = item.value.value
                    elif isinstance(item, ast.AnnAssign):
                        if isinstance(item.target, ast.Name):
                            cname = item.target.id
                            ann_str = ast.unparse(item.annotation)
                            val_str = ast.unparse(item.value) if item.value else ""
                            if "relationship(" in val_str:
                                relations.append(cname)
                            else:
                                is_pk = "primary_key=True" in val_str
                                is_unique = "unique=True" in val_str
                                is_nullable = "nullable=True" in val_str or "| None" in ann_str
                                fk_m = re.search(r'ForeignKey\("([^"]+)"\)', val_str)
                                fk = fk_m.group(1) if fk_m else None
                                cols[cname] = {
                                    "annotation": ann_str,
                                    "col_def": val_str,
                                    "is_pk": is_pk,
                                    "is_unique": is_unique,
                                    "is_nullable": is_nullable,
                                    "fk": fk
                                }
                if tablename:
                    models[tablename] = {
                        "class_name": node.name,
                        "columns": cols,
                        "relationships": relations
                    }
    return models

def main():
    sql = parse_sql_schema()
    prisma = parse_prisma_schema()
    sqla = parse_sqla_models()

    # Map prisma model to table name
    prisma_by_table = {}
    for mname, mdata in prisma.items():
        tbl = mdata["map"]
        if not tbl:
            # Snake case fallback
            tbl = re.sub(r'(?<!^)(?=[A-Z])', '_', mname).lower()
            # Handle pluralization
            if not tbl.endswith("s") and not tbl.endswith("data") and not tbl.endswith("activity"):
                tbl += "s"
        prisma_by_table[tbl] = (mname, mdata)

    print("=" * 80)
    print("SCHEMA VERIFICATION SUMMARY")
    print("=" * 80)
    print(f"Total Tables in SQL Migration: {len(sql)}")
    print(f"Total Models in Prisma:         {len(prisma)}")
    print(f"Total Models in SQLAlchemy:     {len(sqla)}")
    print()

    # Table-by-table matrix
    all_table_names = sorted(set(list(sql.keys()) + list(prisma_by_table.keys()) + list(sqla.keys())))
    
    diff_report = []

    for tbl in all_table_names:
        in_sql = tbl in sql
        in_prisma = tbl in prisma_by_table
        in_sqla = tbl in sqla

        sql_cols = set(sql[tbl]["columns"].keys()) if in_sql else set()
        
        prisma_cols = set()
        if in_prisma:
            p_mname, p_data = prisma_by_table[tbl]
            prisma_cols = {f["db_name"] for f in p_data["fields"].values() if not f["is_relation"]}
        
        sqla_cols = set(sqla[tbl]["columns"].keys()) if in_sqla else set()

        # Differences
        missing_in_prisma = sql_cols - prisma_cols
        missing_in_sqla = sql_cols - sqla_cols
        extra_in_prisma = prisma_cols - sql_cols
        extra_in_sqla = sqla_cols - sql_cols

        diff_report.append({
            "table": tbl,
            "in_sql": in_sql,
            "in_prisma": in_prisma,
            "in_sqla": in_sqla,
            "sql_col_count": len(sql_cols),
            "prisma_col_count": len(prisma_cols),
            "sqla_col_count": len(sqla_cols),
            "missing_in_prisma": sorted(list(missing_in_prisma)),
            "missing_in_sqla": sorted(list(missing_in_sqla)),
            "extra_in_prisma": sorted(list(extra_in_prisma)),
            "extra_in_sqla": sorted(list(extra_in_sqla)),
            "foreign_keys": sql[tbl]["foreign_keys"] if in_sql else []
        })

    with open(BASE_DIR / "scripts" / "validation" / "schema_diff.json", "w", encoding="utf-8") as f:
        json.dump(diff_report, f, indent=2)

    for item in diff_report:
        status = "MATCH" if item["in_sql"] and item["in_prisma"] and item["in_sqla"] and not item["missing_in_sqla"] and not item["missing_in_prisma"] else "MISMATCH"
        print(f"[{status:8}] Table: {item['table']:<25} | SQL: {'YES' if item['in_sql'] else 'NO '} ({item['sql_col_count']:2}) | Prisma: {'YES' if item['in_prisma'] else 'NO '} ({item['prisma_col_count']:2}) | SQLAlchemy: {'YES' if item['in_sqla'] else 'NO '} ({item['sqla_col_count']:2})")
        if item["missing_in_sqla"]:
            print(f"           --> Missing in SQLAlchemy: {item['missing_in_sqla']}")
        if item["missing_in_prisma"]:
            print(f"           --> Missing in Prisma:     {item['missing_in_prisma']}")

if __name__ == "__main__":
    main()
