"""
Populator — fills synthetic databases with realistic fake data.
Uses Faker as the primary source; tries HuggingFace datasets as an enhancement
for specific data types when available.
"""

import random
import uuid
from datetime import datetime, timezone

from faker import Faker

from schema import CollectionSpec, FieldSpec, PlaygroundSpec, ServiceSpec

fake = Faker()

# ---------------------------------------------------------------------------
# Field generators
# ---------------------------------------------------------------------------

FIELD_GENERATORS: dict[str, callable] = {
    "uuid":               lambda: str(uuid.uuid4()),
    "string":             lambda: fake.word(),
    "int":                lambda: random.randint(1, 100000),
    "float":              lambda: round(random.uniform(0.01, 99999.99), 2),
    "bool":               lambda: random.choice([True, False]),
    "timestamp":          lambda: datetime.now(timezone.utc).isoformat(),

    # PII
    "pii_name":           fake.name,
    "pii_first_name":     fake.first_name,
    "pii_last_name":      fake.last_name,
    "pii_email":          fake.email,
    "pii_phone":          fake.phone_number,
    "pii_address":        fake.address,
    "pii_ssn":            fake.ssn,
    "pii_dob":            lambda: fake.date_of_birth(minimum_age=18, maximum_age=90).isoformat(),

    # Payment card
    "pii_card_number":    fake.credit_card_number,
    "pii_card_expiry":    fake.credit_card_expire,
    "pii_card_cvv":       fake.credit_card_security_code,

    # Medical
    "medical_diagnosis":  lambda: random.choice([
        "Hypertension", "Type 2 Diabetes", "Asthma", "Depression",
        "Anxiety Disorder", "Hypothyroidism", "GERD", "Osteoarthritis",
        "Chronic Kidney Disease", "Atrial Fibrillation",
    ]),
    "medical_medication": lambda: random.choice([
        "Metformin", "Lisinopril", "Atorvastatin", "Levothyroxine",
        "Amlodipine", "Omeprazole", "Sertraline", "Albuterol",
    ]),
    "medical_provider":   lambda: f"Dr. {fake.last_name()}, {random.choice(['MD', 'DO', 'NP'])}",

    # Financial
    "financial_amount":   lambda: round(random.uniform(1.00, 250000.00), 2),
    "financial_account":  lambda: fake.bban(),
    "financial_routing":  lambda: fake.aba(),

    # Org
    "company_name":       fake.company,
    "job_title":          fake.job,
    "department":         lambda: random.choice([
        "Engineering", "Sales", "Marketing", "Finance", "HR",
        "Legal", "Operations", "Customer Success", "Product",
    ]),
}


def _generate_value(field: FieldSpec) -> object:
    if field.nullable and random.random() < 0.05:
        return None
    gen = FIELD_GENERATORS.get(field.type)
    if gen:
        return gen()
    return fake.word()


def _generate_record(fields: list[FieldSpec]) -> dict:
    return {f.name: _generate_value(f) for f in fields}


# ---------------------------------------------------------------------------
# MongoDB
# ---------------------------------------------------------------------------

def _populate_mongo(service: ServiceSpec, conn_str: str) -> None:
    import pymongo

    client = pymongo.MongoClient(conn_str, serverSelectionTimeoutMS=10000)
    for db_spec in service.databases:
        db = client[db_spec.name]
        for col_spec in db_spec.collections:
            col = db[col_spec.name]
            col.drop()
            records = [_generate_record(col_spec.fields) for _ in range(col_spec.count)]
            if records:
                col.insert_many(records)
    client.close()


# ---------------------------------------------------------------------------
# Postgres
# ---------------------------------------------------------------------------

def _pg_type(field_type: str) -> str:
    if field_type in ("int",):
        return "INTEGER"
    if field_type in ("float", "financial_amount"):
        return "NUMERIC(12,2)"
    if field_type in ("bool",):
        return "BOOLEAN"
    return "TEXT"


def _populate_postgres(service: ServiceSpec, conn_str: str) -> None:
    import psycopg2

    conn = psycopg2.connect(conn_str)
    conn.autocommit = True
    cur = conn.cursor()

    for db_spec in service.databases:
        for col_spec in db_spec.collections:
            table = col_spec.name
            columns = ", ".join(
                f"{f.name} {_pg_type(f.type)}" for f in col_spec.fields
            )
            cur.execute(f"DROP TABLE IF EXISTS {table}")
            cur.execute(f"CREATE TABLE {table} ({columns})")

            placeholders = ", ".join(["%s"] * len(col_spec.fields))
            insert_sql = f"INSERT INTO {table} VALUES ({placeholders})"

            rows = [
                tuple(_generate_value(f) for f in col_spec.fields)
                for _ in range(col_spec.count)
            ]
            cur.executemany(insert_sql, rows)

    cur.close()
    conn.close()


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def populate(spec: PlaygroundSpec, conn_strings: dict[str, str]) -> None:
    for service in spec.services:
        conn = conn_strings.get(service.name)
        if not conn:
            continue
        if service.type == "mongodb":
            _populate_mongo(service, conn)
        elif service.type == "postgres":
            _populate_postgres(service, conn)
        # redis and mysql population can be added in future phases
