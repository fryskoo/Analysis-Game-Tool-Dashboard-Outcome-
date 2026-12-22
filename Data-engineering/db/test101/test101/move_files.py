import logging
import os
import shutil

import pandas as pd  # type: ignore
import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.INFO,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)

table_names = [
    "acc",
    "bvp",
    "eda",
    "heartrate",
    "ibi",
    "temp",
    "input_log",
    "gaze_data",
    "webcam_data",
]

# ... (Include your existing functions: delete_duplicates_in_db_tables, insert_data_from_csv_folder)


def move_files_to_archive(data_folder, archive_folder):
    """Move all files from the data folder to the archive folder."""
    # Check if the archive folder exists; if not, create it
    if not os.path.exists(archive_folder):
        os.makedirs(archive_folder)
        logging.info(f"Created archive folder at '{archive_folder}'.")

    # Get a list of all files in the data folder
    files = os.listdir(data_folder)

    # Move each file to the archive folder
    for file_name in files:
        source_path = os.path.join(data_folder, file_name)
        destination_path = os.path.join(archive_folder, file_name)
        try:
            shutil.move(source_path, destination_path)
            logging.info(f"Moved '{file_name}' to archive folder.")
        except Exception as e:
            logging.error(f"Error moving '{file_name}' to archive folder: {e}")


if __name__ == "__main__":

    # Define the path to the folder containing the CSV files
    data_folder = "data"
    archive_folder = "archive"

    # Move processed files to the archive folder
    move_files_to_archive(data_folder, archive_folder)
