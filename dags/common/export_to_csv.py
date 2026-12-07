import os
import csv

from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


def export_postgres_to_csv(config):

    export_dir = config["EXPORT_DIR"]
    conn_id = config["CONN_ID"]
    database = config["DATABASE_NAME"]
    schema = config["SCHEMA_NAME"]
    table = config["TABLE_NAME"]

    os.makedirs(export_dir, exist_ok=True)

    filename = f"{table}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(export_dir, filename)

    postgres_hook = PostgresHook(
        postgres_conn_id=conn_id,
        schema=database
    )

    conn = postgres_hook.get_conn()

    try:
        with conn.cursor() as cursor:

            query = f"""
                SELECT *
                FROM "{schema}"."{table}"
            """

            cursor.execute(query)

            columns = [
                desc[0]
                for desc in cursor.description
            ]

            with open(filepath, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(columns)

                while True:
                    rows = cursor.fetchmany(5000)

                    if not rows:
                        break

                    writer.writerows(rows)

    finally:
        conn.close()

    print(f"Export completed: {filepath}")