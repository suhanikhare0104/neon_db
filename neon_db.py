"""
Neon Postgres connection script.

Usage:
    export DATABASE_URL="postgresql://neondb_owner:npg_c3onPiLt4lCA@ep-winter-firefly-apodmbzq.c-7.us-east-1.aws.neon.tech/neondb?sslmode=require"
    python neon_db.py
"""

import os
from dotenv import load_dotenv
import psycopg2

def main():
    # Get the Neon connection string from environment
    load_dotenv()
    connection_string = os.getenv("DATABASE_URL")
    print(repr(connection_string)) 
    print(f"Here I'm printing connection_string to check if it's being loaded correctly from the environment variables {connection_string}.")

    if not connection_string:
        raise RuntimeError(
            "DATABASE_URL is not set. "
            "Set it to your Neon connection string, e.g.:\n"
            "export DATABASE_URL='postgresql://role:pass@host/dbname?sslmode=require'"
        )

    # Connect to Neon
    with psycopg2.connect(connection_string) as conn:
        with conn.cursor() as cur:
            # 1) Check the connection
            cur.execute("SELECT version();")
            version = cur.fetchone()
            print("Connected to database using:", version)

            cur.execute("""
                ALTER TABLE demo_table
                ADD COLUMN IF NOT EXISTS age INTEGER
            """)
            conn.commit()

            # 2) Create a sample table (if it doesn't exist)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS demo_table (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER
                )
            """)
            print("Table 'demo_table' is ready.")

            # 3) Insert a row safely using parameterized query
            rows_to_insert = [
                  ("first row", 18),
                  ("second row", 21),
                  ("third row", 25),
           ]
            cur.executemany(
                "INSERT INTO demo_table (name, age) VALUES (%s, %s)",
                rows_to_insert,
            )
            conn.commit()
            print(f"Inserted {len(rows_to_insert)} rows.")  

            cur.execute(
                "INSERT INTO demo_table (name, age) VALUES (%s, %s)",
                ("test row from script", 30),
            )
            conn.commit()
            print("Inserted a test row.")

            # 4) Query and print results
            cur.execute("SELECT * FROM demo_table ORDER BY id;")
            rows = cur.fetchall()
            print("Rows in demo_table:")
            for row in rows:
                print(row)


if __name__ == "__main__":
    main()