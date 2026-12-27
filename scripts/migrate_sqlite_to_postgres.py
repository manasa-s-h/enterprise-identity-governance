from sqlalchemy import create_engine, inspect, select, text

from app.core.database import Base, engine as postgres_engine

# Register all models
from app.models.employee import Employee
from app.models.role import Role
from app.models.permission import Permission
from app.models.audit_log import AuditLog
from app.models.access_request import AccessRequest
from app.models.access_review import AccessReview


SQLITE_URL = "sqlite:///./identity_governance.db"

TABLE_ORDER = [
    "employees",
    "roles",
    "permissions",
    "employee_roles",
    "role_permissions",
    "access_requests",
    "access_reviews",
    "audit_logs",
]

SEQUENCE_TABLES = [
    "employees",
    "roles",
    "permissions",
    "access_requests",
    "access_reviews",
    "audit_logs",
]


def verify_source_database(sqlite_engine):
    """Verify that the source SQLite database has all required tables."""

    source_tables = set(inspect(sqlite_engine).get_table_names())

    missing_tables = set(TABLE_ORDER) - source_tables

    if missing_tables:
        raise RuntimeError(
            f"Required SQLite tables are missing: {sorted(missing_tables)}"
        )

    print("SQLite source database verified.")


def verify_target_database():
    """Ensure PostgreSQL does not already contain tables."""

    existing_tables = set(
        inspect(postgres_engine).get_table_names()
    )

    if existing_tables:
        raise RuntimeError(
            "PostgreSQL already contains tables. "
            "Migration stopped to protect existing data."
        )

    print("PostgreSQL destination is empty.")


def migrate():
    print("Starting SQLite to PostgreSQL migration...\n")

    sqlite_engine = create_engine(SQLITE_URL)

    try:
        # Step 1: Validate source and destination.
        verify_source_database(sqlite_engine)
        verify_target_database()

        # Step 2: Create PostgreSQL tables.
        Base.metadata.create_all(bind=postgres_engine)

        manager_updates = []

        # Step 3: Migrate all records in one transaction.
        with sqlite_engine.connect() as source_connection:

            with postgres_engine.begin() as target_connection:

                for table_name in TABLE_ORDER:

                    table = Base.metadata.tables[table_name]

                    records = source_connection.execute(
                        select(table)
                    ).mappings().all()

                    rows = [
                        dict(record)
                        for record in records
                    ]

                    # Temporarily remove manager references.
                    # This avoids self-referencing foreign-key issues.
                    if table_name == "employees":

                        for row in rows:

                            manager_updates.append(
                                (row["id"], row["manager_id"])
                            )

                            row["manager_id"] = None

                    # Insert records.
                    if rows:

                        target_connection.execute(
                            table.insert(),
                            rows
                        )

                    print(
                        f"Migrated {table_name}: "
                        f"{len(rows)} records"
                    )

                # Step 4: Restore employee-manager relationships.
                employee_table = Base.metadata.tables["employees"]

                for employee_id, manager_id in manager_updates:

                    if manager_id is not None:

                        target_connection.execute(
                            employee_table.update()
                            .where(
                                employee_table.c.id == employee_id
                            )
                            .values(
                                manager_id=manager_id
                            )
                        )

                print("\nManager relationships restored.")

                # Step 5: Reset PostgreSQL ID sequences.
                for table_name in SEQUENCE_TABLES:

                    statement = text(
                        f"""
                        SELECT setval(
                            pg_get_serial_sequence(
                                '{table_name}', 'id'
                            ),
                            COALESCE(MAX(id), 1),
                            COUNT(*) > 0
                        )
                        FROM {table_name}
                        """
                    )

                    target_connection.execute(statement)

                print("PostgreSQL ID sequences reset.")

        # Step 6: Verify record counts and every field.
        print("\nVerifying migration...")

        with sqlite_engine.connect() as source_connection:

            with postgres_engine.connect() as target_connection:

                for table_name in TABLE_ORDER:

                    table = Base.metadata.tables[table_name]

                    source_records = source_connection.execute(
                        select(table).order_by(table.c.id)
                    ).mappings().all()

                    target_records = target_connection.execute(
                        select(table).order_by(table.c.id)
                    ).mappings().all()

                    source_rows = [
                        dict(record)
                        for record in source_records
                    ]

                    target_rows = [
                        dict(record)
                        for record in target_records
                    ]

                    # Compare record counts.
                    if len(source_rows) != len(target_rows):

                        raise RuntimeError(
                            f"Record count mismatch: {table_name}"
                        )

                    # Compare every column in every record.
                    for source_row, target_row in zip(
                        source_rows,
                        target_rows
                    ):

                        if source_row != target_row:

                            raise RuntimeError(
                                f"Data mismatch in {table_name}, "
                                f"record ID {source_row.get('id')}"
                            )

                    print(
                        f"{table_name}: "
                        f"{len(source_rows)} records "
                        "[COUNT + FIELD CHECK PASS]"
                    )

        print("\nMigration completed successfully!")

    finally:
        sqlite_engine.dispose()


if __name__ == "__main__":
    migrate()