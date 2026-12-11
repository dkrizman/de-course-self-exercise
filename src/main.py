import os

import psycopg

from ingestion.ingest_to_bronze import get_next_window, ingest_window


def main() -> None:
    database_url = os.environ["DATABASE_URL"]

    with psycopg.connect(database_url) as connection:
        window = get_next_window(connection)
        print(f"Processing window: {window}")
        ingest_window(connection, window)


if __name__ == "__main__":
    main()