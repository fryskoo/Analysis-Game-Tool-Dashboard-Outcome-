import csv
import logging
import os
from datetime import datetime, timedelta

import pandas as pd

# Set up logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logger.log"),
        logging.StreamHandler(),
    ],
)

logging.info(f"{os.getcwd() = }")

# Define path to data folder
data_folder = "../Data"
preprocessed_folder = "../Data/Preprocessed"

# Ensure preprocessed folder exists
os.makedirs(preprocessed_folder, exist_ok=True)


class Empatica:
    """
    Empatica class for processing data from Empatica device CSV files.

    This class provides methods to read, preprocess, and export
    CSV data by adding timestamps, cleaning rows, and creating dataframes.

    Attributes:
        folder_path (str): Path to the folder containing CSV files.
        initial_timestamp (int): Initial Unix timestamp for timestamping data.
        data (dict): Stores raw data loaded from CSV files.
        processed_data (dict): Stores processed data, including added timestamps.

    Author: Rami Alkadi, Josephine van Gent, Romina Bleke, Nick Belterman, Neil Ross Daniel
    """

    def __init__(self, folder_path, initial_timestamp):
        """
        Initializes the Empatica instance.

        Args:
            folder_path (str): Path to the folder containing CSV files.
            initial_timestamp (int): Initial Unix timestamp for the data.
        """
        self.folder_path = folder_path
        self.initial_timestamp = initial_timestamp
        self.data = {}
        self.processed_data = {}

    def read_csv(self):
        """
        Reads CSV files from the specified folder and stores them in the `data` attribute.

        Only processes files with a `.csv` extension.
        """
        for file_name in os.listdir(self.folder_path):
            file_path = os.path.join(
                self.folder_path, file_name
            )  # Use correct file path
            if os.path.isfile(file_path) and file_name.endswith(
                ".csv"
            ):  # Ensure it's a CSV file

                logging.info(f"data_preprocess.py : read_csv : {file_path = }")

                with open(file_path, "r") as file:
                    reader = csv.reader(file)
                    self.data[file_name] = list(reader)

    def add_timestamps(self):
        """
        Adds a timestamp to each row of each dataset, starting from the initial timestamp.

        The timestamp increments by 1 for each subsequent row.
        """
        for file_name, temp_data in self.data.items():
            new_data = []
            for i, row in enumerate(temp_data):
                if len(row) > 0:  # Ensure the row is not empty
                    # Add the timestamp value to each row
                    timestamp = self.initial_timestamp + i
                    new_data.append(
                        [timestamp] + row
                    )  # Add timestamp to the row
            self.processed_data[file_name] = new_data

    def create_dataframe(self):
        """
        Converts the processed data with timestamps into Pandas DataFrames.

        Ensures proper column naming based on data content.
        """
        for file_name, data in self.processed_data.items():
            if (
                len(data) > 0 and len(data[0]) > 0
            ):  # Check if data is not empty and rows have content
                df = pd.DataFrame(
                    data,
                    columns=["time_stamp"]
                    + [f"col_{i}" for i in range(1, len(data[0]))],
                )
                self.processed_data[file_name] = df
            else:
                logging.info(
                    f"data_preprocess.py : create_dataframe : Skipping empty or malformed data for {file_name}"
                )

    def clean_and_convert_timestamps(self):
        """
        Cleans data and converts timestamps to human-readable formats.

        Specifically:
        - Removes the first two rows of each dataset.
        - Converts Unix timestamps to 'YYYY-MM-DD HH:MM:SS' format.
        """
        for file_name, df in self.processed_data.items():
            # Remove the first two rows
            df = df.iloc[2:].reset_index(drop=True)
            # Convert Unix timestamps to human-readable format
            df["time_stamp"] = df["time_stamp"].apply(
                lambda x: datetime.datetime.fromtimestamp(int(x)).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )
            self.processed_data[file_name] = df

    def write_csv(self):
        """
        Saves the processed dataframes as new CSV files.

        Returns:
            str: Path to the last written CSV file.
        """
        for file_name, df in self.processed_data.items():
            output_file = os.path.join(
                self.folder_path, f"processed_{file_name}"
            )
            df.to_csv(output_file, index=False)
        return output_file

    def get_dataframe(self, file_name):
        """
        Retrieves the processed DataFrame for a specified file.

        Args:
            file_name (str): Name of the file to fetch the dataframe for.

        Returns:
            pd.DataFrame or None: The corresponding dataframe or None if not found.
        """
        return self.processed_data.get(file_name, None)

    def process_and_save_dataframes(
        self,
        output_folder="../Data/Preprocessed",
        merged_output="../Data/Preprocessed/merged_empatica_data.csv",
    ):
        """
        Processes specific dataframes and saves them with renamed columns.

        Merges the processed dataframes into a single file and saves it.

        Args:
            output_folder (str): Directory to save processed individual dataframes.
            merged_output (str): File path for the merged dataframe.

        Returns:
            pd.DataFrame: The merged dataframe.
        """

        column_mappings = [
            {"col_1": "x", "col_2": "y", "col_3": "z"},
            {"col_1": "bvp"},
            {"col_1": "eda"},
            {"col_1": "hr"},
            {"col_1": "t", "col_2": "ibi(t)"},
            {"col_1": "temp"},
        ]

        file_paths = [
            "../Data/Preprocessed/processed_ACC.csv",
            "../Data/Preprocessed/processed_BVP.csv",
            "../Data/Preprocessed/processed_EDA.csv",
            "../Data/Preprocessed/processed_HR.csv",
            "../Data/Preprocessed/processed_IBI.csv",
            "../Data/Preprocessed/processed_TEMP.csv",
        ]

        # Create the output folder if it doesn't exist
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)

        # Initialize the merged DataFrame as None
        merged_df = None

        for file_path, mapping in zip(file_paths, column_mappings):
            # Read the CSV file
            df = pd.read_csv(file_path)

            # Rename columns
            df.rename(columns=mapping, inplace=True)

            # Convert 'time_stamp' to datetime
            df["time_stamp"] = pd.to_datetime(df["time_stamp"])

            # Save the processed DataFrame to the output folder
            output_file = os.path.join(
                output_folder, os.path.basename(file_path)
            )
            df.to_csv(output_file, index=False)
            logging.info(
                f"data_preprocess.py : process_and_save_dataframes : Processed DataFrame saved as: {output_file}"
            )

            # Merge with the existing merged DataFrame
            if merged_df is None:
                merged_df = df
            else:
                merged_df = merged_df.merge(df, on="time_stamp", how="outer")

        # Save the merged DataFrame to a CSV file
        merged_df.to_csv(merged_output, index=False)
        logging.info(
            f"data_preprocess.py : process_and_save_dataframes : Merged DataFrame saved as: {merged_output}"
        )

        logging.debug(
            "data_preprocess.py : process_and_save_dataframes : Merged DataFrame:\n",
            merged_df,
        )

        return merged_df

    def preprocess(self):
        """
        High-level method to preprocess data by combining multiple steps.

        This method reads raw CSV data, processes timestamps, converts dataframes, cleans data,
        and saves processed outputs, including a merged dataframe.
        """
        self.read_csv()  # Step 1: Read all data from the CSV files
        self.add_timestamps()  # Step 2: Add timestamps
        self.create_dataframe()  # Step 3: Convert to DataFrame
        self.clean_and_convert_timestamps()  # Step 4: Clean and convert timestamps
        self.write_csv()  # Step 5: Write the processed data to new CSV files
        self.process_and_save_dataframes()  # Step 6: Process and save dataframes


# Function to preprocess Empatica data
def preprocess_empatica_data(folder_path, initial_timestamp):
    """
    Preprocess Empatica data from a folder containing various signal files.

    :param folder_path: Path to the folder containing Empatica data.
    :type folder_path: str
    :param initial_timestamp: The initial Unix timestamp for time synchronization.
    :type initial_timestamp: int
    :return: Preprocessed Empatica data object.
    :rtype: Empatica
    :author: Rami Alkadi, Josephine van Gent, Romina Bleke

    **Usage:**

    This function reads raw data from the Empatica device folder, preprocesses signals
    (e.g., accelerometer, EDA, temperature, etc.), and outputs a structured object.

    **Example:**

    .. code-block:: python

        from your_module import preprocess_empatica_data

        folder_path = "./Data/Logs - Empatica/001_PC"
        initial_timestamp = 1633036800
        processed_data = preprocess_empatica_data(folder_path, initial_timestamp)

    **Details:**

    - Reads signals from CSV files like `ACC.csv`, `EDA.csv`, etc.
    - Synchronizes timestamps based on the initial value provided.
    - Calls the `Empatica` class to structure and preprocess the data.

    This function simplifies handling raw Empatica data for further analysis.
    """

    logging.info(
        f"data_preprocess.py : preprocess_empatica_data : Preprocessing Empatica data from {folder_path}"
    )
    folder_path = "../Data"  # Replace with the actual path
    initial_timestamp = 1633036800  # Unix timestamp
    empatica = Empatica(folder_path, initial_timestamp)
    empatica = empatica.preprocess()

    logging.info(
        "data_preprocess.py : preprocess_empatica_data : Empatica data preprocessing complete."
    )


# Function to preprocess gaze data
def preprocess_gaze_data(filepath):
    """
    Preprocess gaze tracking data from a CSV file.

    :param filepath: Path to the gaze data file.
    :type filepath: str
    :return: None
    :rtype: None
    :author: Neil Ross Daniel, Nick Belterman

    **Usage:**

    This function cleans and preprocesses gaze tracking data from experiments.

    **Example:**

    .. code-block:: python

        from your_module import preprocess_gaze_data

        filepath = "./Data/gaze_data.csv"
        preprocess_gaze_data(filepath)

    **Details:**

    - Removes rows where gaze coordinates are entirely missing.
    - Converts timestamps to datetime objects.
    - Renames columns for consistency (`timestamp` to `datum`).
    - Saves the cleaned data to `preprocessed_gaze_data.csv`.
    """

    logging.info(
        f"data_preprocess.py : preprocess_gaze_data : Preprocessing gaze data from {filepath}"
    )
    gaze_data = pd.read_csv(filepath)
    # Drop rows where all gaze coordinates are missing
    gaze_data = gaze_data.dropna(
        subset=["left_gaze_x", "left_gaze_y", "right_gaze_x", "right_gaze_y"],
        how="all",
    )
    # Rename timestamp column to datum and convert to datetime
    gaze_data = gaze_data.rename(columns={"timestamp": "datum"})
    gaze_data["datum"] = pd.to_datetime(gaze_data["datum"])
    # Save preprocessed data
    preprocessed_path = os.path.join(
        preprocessed_folder, "preprocessed_gaze_data.csv"
    )
    gaze_data.to_csv(preprocessed_path, index=False)
    logging.info(
        f"data_preprocess.py : preprocess_gaze_data : Gaze data saved to {preprocessed_path}"
    )


# Function to preprocess input log data
def preprocess_input_log_data(filepath):
    """
    Preprocess input log data captured during experiments.

    :param filepath: Path to the input log data CSV file.
    :type filepath: str
    :return: None
    :rtype: None
    :author: Neil Ross Daniel, Nick Belterman

    **Usage:**

    This function processes input logs, typically mouse movements or keystroke logs.

    **Example:**

    .. code-block:: python

        from your_module import preprocess_input_log_data

        filepath = "./Data/input_log.csv"
        preprocess_input_log_data(filepath)

    **Details:**

    - Converts Unix timestamps to human-readable datetime.
    - Adds a new column `datum` for datetime information.
    - Saves the cleaned log data to `preprocessed_input_log_data.csv`.
    """

    logging.info(
        f"data_preprocess.py : preprocess_input_log_data : Preprocessing input log data from {filepath}"
    )
    input_data = pd.read_csv(filepath)

    # Save preprocessed data
    preprocessed_path = os.path.join(
        preprocessed_folder, "preprocessed_input_log_data.csv"
    )
    input_data.to_csv(preprocessed_path, index=False)
    logging.info(
        f"data_preprocess.py : preprocess_input_log_data : Input log data saved to {preprocessed_path}"
    )


def preprocess_webcam_data(webcam_path, obs_path):
    """
    Preprocess webcam data and annotate emotions based on Action Units.

    :param webcam_path: Path to the webcam data CSV file.
    :type webcam_path: str
    :param obs_path: Path to the OBS session metadata CSV file.
    :type obs_path: str
    :return: None
    :rtype: None
    :author: Neil Ross Daniel, Nick Belterman

    **Usage:**

    This function analyzes Action Units (AUs) from webcam data and maps them to emotions.

    **Example:**

    .. code-block:: python

        from your_module import preprocess_webcam_data

        webcam_path = "./Data/webcam_data.csv"
        obs_path = "./Data/obs_scene_gdat_test_1.csv"
        preprocess_webcam_data(webcam_path, obs_path)

    **Details:**

    - Reads `webcam_data.csv` and associated OBS metadata.
    - Removes spaces from column names for consistency.
    - Maps AU combinations to primary emotions like happiness or anger.
    - Converts timestamp information into human-readable datetime using session start times.
    - Outputs processed data to `preprocessed_webcam_data.csv`.
    """

    logging.info(
        f"data_preprocess.py : preprocess_webcam_data : Preprocessing webcam data from {webcam_path}"
    )
    webcam_data = pd.read_csv(webcam_path)
    obs = pd.read_csv(obs_path)

    # Remove leading/trailing spaces from column names
    webcam_data.columns = webcam_data.columns.str.strip()

    # Get the session start time from obs data
    session_start_time = pd.to_datetime(obs["session_start"].iloc[0])

    # Define the emotion mapping function based on AU Units
    def map_emotions(row):
        AU01_c = row.get("AU01_c", 0)
        AU02_c = row.get("AU02_c", 0)
        AU04_c = row.get("AU04_c", 0)
        AU05_c = row.get("AU05_c", 0)
        AU06_c = row.get("AU06_c", 0)
        AU07_c = row.get("AU07_c", 0)
        AU09_c = row.get("AU09_c", 0)
        AU10_c = row.get("AU10_c", 0)
        AU12_c = row.get("AU12_c", 0)
        AU14_c = row.get("AU14_c", 0)
        AU15_c = row.get("AU15_c", 0)
        AU17_c = row.get("AU17_c", 0)
        AU23_c = row.get("AU23_c", 0)
        AU25_c = row.get("AU25_c", 0)
        AU26_c = row.get("AU26_c", 0)

        # Map emotions based on AUs
        if AU06_c == 1 and AU12_c == 1 and AU25_c == 1:
            return "Happiness"
        elif AU01_c == 1 and AU04_c == 1 and AU15_c == 1 and AU17_c == 1:
            return "Sadness"
        elif AU05_c == 1 and AU26_c == 1 and AU02_c == 1 and AU07_c == 1:
            return "Surprise"
        elif AU09_c == 1 and AU10_c == 1 and AU14_c == 1:
            return "Disgust"
        elif (
            AU01_c == 1
            and AU02_c == 1
            and AU04_c == 1
            and AU05_c == 1
            and AU07_c == 1
        ):
            return "Fear"
        elif AU04_c == 1 and AU07_c == 1 and AU23_c == 1 and AU25_c == 1:
            return "Anger"
        else:
            return "Neutral"

    # Apply emotion mapping function
    webcam_data["emotion"] = webcam_data.apply(map_emotions, axis=1)

    # Convert timestamps to datetime based on session start time
    webcam_data["datum"] = webcam_data["timestamp"].apply(
        lambda x: session_start_time + timedelta(seconds=x)
    )

    # Select and rename columns
    webcam_data = webcam_data[
        ["frame", "face_id", "timestamp", "confidence", "datum", "emotion"]
    ]

    # Save preprocessed data
    preprocessed_path = os.path.join(
        preprocessed_folder, "preprocessed_webcam_data.csv"
    )
    webcam_data.to_csv(preprocessed_path, index=False)
    logging.info(
        f"data_preprocess.py : preprocess_webcam_data : Webcam data saved to {preprocessed_path}"
    )


# Main function to check and preprocess each dataset
def main():
    """
    Main function to process datasets for webcam, gaze, input logs, and Empatica data.

    Ensures each dataset exists, preprocesses them, and saves the outputs.

    Returns:
    None

    Author: Neil Ross Daniel, Nick Belterman
    """

    # Paths for webcam, gaze, input log, obs, and Empatica data
    webcam_data_path = os.path.join(
        data_folder, "processed", "csv", "webcam_data.csv"
    )
    obs_data_path = os.path.join(
        data_folder, "processed", "metadata", "obs.csv"
    )
    gaze_data_path = os.path.join(
        data_folder, "processed", "csv", "gaze_data.csv"
    )
    input_log_path = os.path.join(
        data_folder, "processed", "csv", "input_log.csv"
    )
    empatica_folder_path = "../Data"
    initial_timestamp = 1633036800  # Replace with actual initial timestamp

    # Webcam data processing
    if os.path.exists(webcam_data_path) and os.path.exists(obs_data_path):
        preprocess_webcam_data(webcam_data_path, obs_data_path)
    else:
        logging.error(
            f"data_preprocess.py : main : Webcam or OBS data not found in {webcam_data_path}. Skipping.."
        )

    # Gaze data processing
    if os.path.exists(gaze_data_path):
        preprocess_gaze_data(gaze_data_path)
    else:
        logging.info(
            f"data_preprocess.py : main : Gaze data not found  in {gaze_data_path}. Skipping.."
        )

    # Input log data processing
    if os.path.exists(input_log_path):
        preprocess_input_log_data(input_log_path)
    else:
        logging.info(
            f"data_preprocess.py : main : Input log data not found in {input_log_path}. Skipping.."
        )

    # Empatica data processing
    required_files = [
        "ACC.csv",
        "BVP.csv",
        "EDA.csv",
        "TEMP.csv",
        "HR.csv",
        "IBI.csv",
    ]
    missing_files = [
        f
        for f in required_files
        if not os.path.exists(os.path.join(empatica_folder_path, f))
    ]

    if not missing_files:
        preprocess_empatica_data(empatica_folder_path, initial_timestamp)
    else:
        logging.info(
            f"data_preprocess.py : main : Empatica data missing files in {empatica_folder_path}: {', '.join(missing_files)}. Skipping.."
        )


if __name__ == "__main__":
    main()
