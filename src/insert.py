import logging
import os
from datetime import datetime
from typing import List

import pandas as pd  # type: ignore
import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def db_config_connect():
    """Connect to the PostgreSQL database using parameters from a configuration file.

    Returns:
        tuple: A tuple containing the database connection object and the cursor object.

    Author: Rami Alkadi
    """
    # Load database configuration and connect
    params = config_load()
    conn = psycopg2.connect(**params)
    crsr = conn.cursor()
    return conn, crsr


def remove_dubplicates(table_name, df, crsr, conn):
    """Remove duplicate rows from a database table based on all columns in a DataFrame.

    Args:
        table_name (str): Name of the database table.
        df (pd.DataFrame): DataFrame with column names matching the database table schema.
        crsr (psycopg2.cursor): Database cursor object.
        conn (psycopg2.connection): Database connection object.

    Author: Rami Alkadi
    """
    try:
        # Identify and delete duplicates in the database table
        logging.info(
            f"Checking for duplicates in '{table_name}' table in the database."
        )

        # Build a list of columns
        columns = list(df.columns)

        # Construct the SQL to delete duplicates
        delete_duplicates_query = f"""
        DELETE FROM {table_name}
        WHERE ctid NOT IN (
            SELECT min(ctid)
            FROM {table_name}
            GROUP BY {', '.join(columns)}
        );
        """
        crsr.execute(delete_duplicates_query)
        conn.commit()
        logging.info(
            f"Duplicates removed from '{table_name}' table in the database."
        )
    except Exception as e:
        logging.error(f"Failed to remove dubplicates from DB because of {e}")


def populate_session_table(metadata_path: str):
    """
    Populate the session table with sample data.

    Args:
        metadata_path (str): Path the the file with the session_start & session_end. Currently in
            /processed/test_session/metadata/recording_test_session.csv

    Author: Rami Alkadi
    """
    conn = None
    # try:
    conn, crsr = db_config_connect()
    last_session_id = get_last_session_id()

    # Sample data to populate the session table
    # session_data = [
    #     (1, datetime(2024, 11, 7, 9, 0, 0), datetime(2024, 11, 7, 10, 0, 0)),  # Session from 9:00 to 10:00
    #     (2, datetime(2024, 11, 7, 11, 0, 0), datetime(2024, 11, 7, 12, 0, 0)), # Session from 11:00 to 12:00
    #     (3, datetime(2024, 11, 7, 13, 0, 0), datetime(2024, 11, 7, 14, 0, 0))  # Session from 13:00 to 14:00
    #     # Add more session data as needed
    # ]

    logging.debug(
        f"insert.py : populate_session_table : pd.read_csv : {metadata_path}"
    )
    # Read metadata csv
    metadata_csv = pd.read_csv(metadata_path)

    logging.debug(f"insert.py : populate_session_table : slice metadata_csv")

    # Slice session data from the csv
    session_data = metadata_csv[["session_start", "session_end"]]
    print(session_data.head())

    logging.debug(
        f"insert.py : populate_session_table : convert unix time : {metadata_path}"
    )
    # Convert timestamps and store them as tuples with session_id
    session_data = session_data.apply(
        lambda row: (
            last_session_id + 1,
            datetime.fromisoformat(
                row["session_start"]
            ),  # Parse ISO 8601 formatted string
            datetime.fromisoformat(
                row["session_end"]
            ),  # Parse ISO 8601 formatted string
        ),
        axis=1,
    )

    # Insert data into the session table
    insert_query = "INSERT INTO session (id, session_start, session_end) VALUES (%s, %s, %s)"
    for session in session_data:
        logging.debug(f"insert.py : populate_session_table : {session}")
        crsr.execute(insert_query, session)

    # Commit the transaction
    conn.commit()
    logging.info("Session table successfully populated with sample data.")

    # except (Exception, psycopg2.DatabaseError) as error:
    #     logging.error(f"Error populating session table: {error}")
    #     if conn:
    #         conn.rollback()

    # finally:
    #     if conn:
    #         crsr.close()
    #         conn.close()
    #         logging.info("Database connection closed for session table.")


def get_last_session_id(dev=False):
    """Retrieve the most recent session ID from the database.

    Args:
        dev (bool, optional): If True, mock the session ID retrieval for testing purposes. Defaults to False.

    Returns:
        int: The last session ID in the database, or 1 if retrieval fails.

    Author: Rami Alkadi
    """
    conn = None
    if dev:
        logging.info(
            "insert.py : get_last_session_id : mocking get_last_session_id"
        )
        return 1
    try:
        conn, crsr = db_config_connect()

        # Query to get the last session ID
        query = "SELECT id FROM session ORDER BY id DESC LIMIT 1"
        crsr.execute(query)
        last_session_id = crsr.fetchone()[0]  # Fetch the last session ID
        return last_session_id

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(
            f"Error retrieving last session ID: {error}. Returning 1 (int)"
        )
        return 1

    finally:
        if conn:
            crsr.close()
            conn.close()
            logging.info(
                "Database connection closed after fetching last session ID."
            )


def insert_empatica_data_from_csv_folder(
    data_folder: str, table_names: List[str]
):
    """Insert data from all CSV files in the data folder into PostgreSQL tables.

    Args:
        data_folder (str): Path to the data folder.
        table_names (List[str]): List of table names to itterate through.

    Author: Rami Alkadi
    """
    # Retrieve the last session ID

    last_session_id = get_last_session_id(dev=False)
    if last_session_id is None:
        logging.error(
            "Failed to retrieve the last session ID. Aborting data insertion."
        )
        return

    # Loop through the predefined table names
    for table_name in table_names:
        csv_file = (
            f"{table_name}.csv"  # Assuming CSV filenames match table names
        )
        file_path = os.path.join(data_folder, csv_file)
        # Check if the CSV file exists
        if os.path.exists(file_path):
            logging.info(
                f"Processing file '{csv_file}' for table '{table_name}'."
            )
            df = pd.read_csv(file_path)

            # Rename columns to match the database schema
            column_mapping = {"time_stamp": "datum"}
            df = df.rename(columns=column_mapping)

            print(df)
            conn = None
            try:
                # Load database configuration and connect
                params = config_load()
                conn = psycopg2.connect(**params)
                crsr = conn.cursor()

                # Identify and delete duplicates in the database table
                logging.info(
                    f"Checking for duplicates in '{table_name}' table in the database."
                )

                # Build a list of columns
                columns = list(df.columns)

                # Construct the SQL to delete duplicates
                delete_duplicates_query = f"""
                DELETE FROM {table_name}
                WHERE ctid NOT IN (
                    SELECT min(ctid)
                    FROM {table_name}
                    GROUP BY {', '.join(columns)}
                );
                """
                crsr.execute(delete_duplicates_query)
                conn.commit()
                logging.info(
                    f"Duplicates removed from '{table_name}' table in the database."
                )

                # Build the insert query dynamically based on DataFrame columns
                columns_str = ", ".join(df.columns)
                placeholders = ", ".join(["%s"] * len(df.columns))
                insert_query = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"

                # Insert each row from the DataFrame into the database
                for row in df.itertuples(index=False, name=None):
                    crsr.execute(insert_query, row)

                # Commit the transaction
                conn.commit()
                logging.info(
                    f"Data successfully inserted into '{table_name}' table from '{csv_file}'."
                )

            except (Exception, psycopg2.DatabaseError) as error:
                logging.error(
                    f"Error inserting data from '{csv_file}' into '{table_name}': {error}"
                )
                if conn:
                    conn.rollback()

            finally:
                if conn:
                    crsr.close()
                    conn.close()
                    logging.info(
                        f"Database connection closed for '{table_name}'."
                    )

        else:
            logging.warning(
                f"File '{csv_file}' not found in the data folder '{data_folder}'."
            )


def insert_gdat_data_from_csv_folder(data_folder: str, table_names: List[str]):
    """Insert data from all CSV files in the data folder into PostgreSQL tables.

    Args:
        data_folder (str): Path to the data folder.
        table_names (List[str]): List of table names to iterate through.

    Author: Rami Alkadi
    """
    # Connect to db
    conn, crsr = None, None
    try:
        conn, crsr = db_config_connect()
        last_session_id = get_last_session_id(dev=False)
        if last_session_id is None:
            logging.error(
                "Failed to retrieve the last session ID. Aborting data insertion."
            )
            return

        # Loop through the folder structure and table names
        for folder in os.listdir(data_folder):
            logging.debug(
                f"insert.py : insert_gdat_data_from_csv_folder : {folder = }"
            )

            file_path = os.path.join(data_folder, folder)
            if folder in ["processed", "recordings"]:
                for file_extension in os.listdir(file_path):
                    if file_extension == "csv":
                        for table_name in table_names:

                            file_path_csv = os.path.join(
                                file_path, "csv", table_name + ".csv"
                            )
                            try:
                                # Read the CSV file into a DataFrame
                                df = pd.read_csv(file_path_csv)
                                df["session_id"] = last_session_id
                                logging.info(
                                    f"insert.py : insert_gdat_data_from_csv_folder : Dataframe to be saved : {df}"
                                )
                            except FileNotFoundError:
                                logging.error(
                                    f"No {table_name} data in {file_path}. Continuing the loop."
                                )
                                continue
                            except Exception as e:
                                logging.error(
                                    f"Failed to read {file_path_csv} because of {e}"
                                )
                                continue

                            try:
                                # Build and execute the insert query
                                columns_str = ", ".join(df.columns)
                                placeholders = ", ".join(
                                    ["%s"] * len(df.columns)
                                )
                                insert_query = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"

                                for row in df.itertuples(
                                    index=False, name=None
                                ):
                                    crsr.execute(insert_query, row)

                                # Commit the transaction
                                conn.commit()
                                logging.info(
                                    f"Data successfully inserted into '{table_name}' table from '{file_path_csv}'."
                                )

                            except (
                                Exception,
                                psycopg2.DatabaseError,
                            ) as error:
                                logging.error(
                                    f"Error inserting data from '{file_path_csv}' into '{table_name}': {error}"
                                )
                                conn.rollback()

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(f"Database operation failed: {error}")

    finally:
        if crsr:
            crsr.close()
        if conn:
            conn.close()
        logging.info("Database connection closed.")


if __name__ == "__main__":
    print(f"main : {os.getcwd() = }")

    table_names_empatica = ["acc", "bvp", "eda", "heartrate", "ibi", "temp"]
    table_names_gdat = ["input_log", "gaze_data", "webcam_data"]

    print(f"populate_session_table")
    populate_session_table(f"../data/processed/metadata/recording.csv")
    print(f"insert_empatica_data_from_csv_folder")
    # insert_empatica_data_from_csv_folder('data\empathica', table_names_empatica)
    print(f"insert_gdat_data_from_csv_folder")
    insert_gdat_data_from_csv_folder("../data", table_names_gdat)
