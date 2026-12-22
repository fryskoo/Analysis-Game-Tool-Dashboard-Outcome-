import logging

import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.INFO,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def connect(config):
    """Connect to the PostgreSQL database server"""
    logging.info(
        f"Attempting to connect to the PostgreSQL database. with config {config}"
    )
    try:
        # Connecting to the PostgreSQL server
        with psycopg2.connect(**config) as conn:
            logging.info("Connected to the PostgreSQL server successfully.")
            return conn
    except (psycopg2.DatabaseError, Exception) as error:
        logging.error("Failed to connect to the PostgreSQL database.")
        logging.exception(error)


if __name__ == "__main__":
    try:
        # Load configuration and connect
        config = config_load()
        connect(config)
    except Exception as e:
        logging.exception(
            "An error occurred during the database connection setup."
        )
