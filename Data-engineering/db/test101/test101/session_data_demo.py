import logging
from datetime import datetime

import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def populate_session_table():
    """
    Populate the session table with sample data.
    """
    conn = None
    try:
        # Load database configuration and connect
        params = config_load()
        conn = psycopg2.connect(**params)
        crsr = conn.cursor()

        # Sample data to populate the session table
        session_data = [
            (
                1,
                datetime(2024, 11, 7, 9, 0, 0),
                datetime(2024, 11, 7, 10, 0, 0),
            ),  # Session from 9:00 to 10:00
            (
                2,
                datetime(2024, 11, 7, 11, 0, 0),
                datetime(2024, 11, 7, 12, 0, 0),
            ),  # Session from 11:00 to 12:00
            (
                3,
                datetime(2024, 11, 7, 13, 0, 0),
                datetime(2024, 11, 7, 14, 0, 0),
            ),  # Session from 13:00 to 14:00
            # Add more session data as needed
        ]

        # Insert data into the session table
        insert_query = "INSERT INTO session (id, session_start, session_end) VALUES (%s, %s, %s)"
        for session in session_data:
            crsr.execute(insert_query, session)

        # Commit the transaction
        conn.commit()
        logging.info("Session table successfully populated with sample data.")

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(f"Error populating session table: {error}")
        if conn:
            conn.rollback()

    finally:
        if conn:
            crsr.close()
            conn.close()
            logging.info("Database connection closed for session table.")


# Example usage
if __name__ == "__main__":
    populate_session_table()
