# Not working yet - 13-11-2024


import logging

import psycopg2

from config_file import config_load


def add_unique_constraints():
    """Add unique constraints to the session_id columns in all referenced tables."""

    conn = None
    try:
        params = config_load()
        conn = psycopg2.connect(**params)
        crsr = conn.cursor()

        # List of ALTER TABLE queries to add unique constraints
        alter_queries = [
            "ALTER TABLE acc ADD CONSTRAINT acc_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE bvp ADD CONSTRAINT bvp_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE eda ADD CONSTRAINT eda_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE gaze_data ADD CONSTRAINT gaze_data_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE heartrate ADD CONSTRAINT heartrate_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE ibi ADD CONSTRAINT ibi_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE input_log ADD CONSTRAINT input_log_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE temp ADD CONSTRAINT temp_session_id_unique UNIQUE (session_id);",
            "ALTER TABLE webcam_data ADD CONSTRAINT webcam_data_session_id_unique UNIQUE (session_id);",
        ]

        # Execute each ALTER TABLE query
        for query in alter_queries:
            crsr.execute(query)
        conn.commit()
        logging.info("Unique constraints added successfully.")

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(f"Error adding unique constraints: {error}")
        if conn:
            conn.rollback()

    finally:
        if conn:
            crsr.close()
            conn.close()
            logging.info("Database connection closed.")


def create_master_table():
    """Create the master_table with foreign keys in the PostgreSQL database."""

    conn = None
    try:
        params = config_load()
        conn = psycopg2.connect(**params)
        crsr = conn.cursor()

        # SQL statement to create the master_table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS master_table (
            id SERIAL PRIMARY KEY,
            acc_session_id INT,
            bvp_session_id INT,
            eda_session_id INT,
            gaze_session_id INT,
            hr_session_id INT,
            ibi_session_id INT,
            inputlog_session_id INT,
            temp_session_id INT,
            webcam_session_id INT,

            -- Define foreign key constraints
            FOREIGN KEY (acc_session_id) REFERENCES acc (session_id),
            FOREIGN KEY (bvp_session_id) REFERENCES bvp (session_id),
            FOREIGN KEY (eda_session_id) REFERENCES eda (session_id),
            FOREIGN KEY (gaze_session_id) REFERENCES gaze_data (session_id),
            FOREIGN KEY (hr_session_id) REFERENCES heartrate (session_id),
            FOREIGN KEY (ibi_session_id) REFERENCES ibi (session_id),
            FOREIGN KEY (inputlog_session_id) REFERENCES input_log (session_id),
            FOREIGN KEY (temp_session_id) REFERENCES temp (session_id),
            FOREIGN KEY (webcam_session_id) REFERENCES webcam_data (session_id)
        );
        """
        # Execute the SQL statement to create the master_table
        crsr.execute(create_table_query)
        conn.commit()
        logging.info("master_table created successfully.")

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(f"Error creating master_table: {error}")
        if conn:
            conn.rollback()

    finally:
        if conn:
            crsr.close()
            conn.close()
            logging.info("Database connection closed.")


if __name__ == "__main__":
    # Add unique constraints first
    add_unique_constraints()
    # Then create the master table
    create_master_table()
