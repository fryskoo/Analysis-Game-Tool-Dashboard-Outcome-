import logging

import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.INFO,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def create_tables():
    """Create tables in the PostgreSQL database."""
    commands = (
        """
        CREATE TABLE player (
            id SERIAL PRIMARY KEY,
            game_name VARCHAR(255) NOT NULL,
            game_genre VARCHAR(255) NOT NULL,
            name VARCHAR(255) NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE heartrate (
            id SERIAL PRIMARY KEY,
            hr DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE acc (
            id SERIAL PRIMARY KEY,
            x DOUBLE PRECISION NOT NULL,
            y DOUBLE PRECISION NOT NULL,
            z DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE bvp (
            id SERIAL PRIMARY KEY,
            bvp DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE eda (
            id SERIAL PRIMARY KEY,
            eda DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE ibi (
            id SERIAL PRIMARY KEY,
            t DOUBLE PRECISION NOT NULL,
            ibi_t DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE temp (
            id SERIAL PRIMARY KEY,
            temp DOUBLE PRECISION NOT NULL,
            datum TIMESTAMPTZ NOT NULL,
            session_id INT
        )
        """,
        """
        CREATE TABLE input_log (
            id SERIAL PRIMARY KEY,
            datum TIMESTAMPTZ NOT NULL,
            event_data TEXT,
            session_id INT
        )
        """,
        """
        CREATE TABLE webcam_data (
            id SERIAL PRIMARY KEY,
            frame BIGINT NOT NULL,
            face_id BIGINT,
            timestamp BIGINT NOT NULL,
            confidence DOUBLE PRECISION NOT NULL,
            emotion TEXT,
            session_id INT
        )
        """,
        """
        CREATE TABLE gaze_data (
            id SERIAL PRIMARY KEY,
            unix_time BIGINT,
            datum TIMESTAMPTZ NOT NULL,
            device_time_stamp BIGINT,
            left_gaze_x DOUBLE PRECISION,
            left_gaze_y DOUBLE PRECISION,
            right_gaze_x DOUBLE PRECISION,
            right_gaze_y DOUBLE PRECISION,
            screen_resolution TEXT,
            session_id INT
        )
        """,
        """
        CREATE TABLE session (
            id SERIAL PRIMARY KEY,
            session_start TIMESTAMPTZ NOT NULL,
            session_end TIMESTAMPTZ NOT NULL
        )
        """,
    )

    conn = None
    try:
        # Read the connection parameters
        params = config_load()
        logging.info("Connecting to the PostgreSQL database.")

        # Connect to the PostgreSQL server
        conn = psycopg2.connect(**params)
        cur = conn.cursor()

        # Create each table one by one
        for i, command in enumerate(commands, start=1):
            table_name = command.split()[
                2
            ]  # Extract table name from SQL command
            logging.info(
                f"Creating table '{table_name}' ({i}/{len(commands)})."
            )
            cur.execute(command)
            logging.info(f"Table '{table_name}' created successfully.")

        # Commit the changes
        conn.commit()
        logging.info("All tables created successfully.")

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error("An error occurred while creating tables.")
        logging.exception(error)

    finally:
        if conn is not None:
            conn.close()
            logging.info("Database connection closed.")


if __name__ == "__main__":
    create_tables()
