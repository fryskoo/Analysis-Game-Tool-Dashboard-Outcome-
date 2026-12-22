import csv
import os
import re
import subprocess
import sys
import time
from typing import List

import psutil
import pygetwindow as gw

# Global variable to track the OBS status
STARTED = False

# Path to the OBS executable
OBS_EXECUTABLE_PATH = r"C:/Program Files/obs-studio/bin/64bit/obs64.exe"


def start_obs() -> None:
    """
    Starts OBS Studio if it is not already running, minimizes its window,
    and ensures that the original working directory is restored.

    This function checks if OBS is already running. If not, it attempts to:
    1. Change to the directory where the OBS executable is located.
    2. Launch OBS Studio using subprocess.Popen.
    3. Minimize the OBS window after a brief delay to allow it to fully load.
    4. Restore the original working directory.

    If any error occurs during the process, it prints the exception message.

    Author: Nick Belterman
    """
    global STARTED
    obs_window = None

    if not STARTED:  # Check if OBS is not already started
        try:
            # Save the current working directory
            original_cwd = os.getcwd()

            # Change to the directory where the OBS executable is located
            obs_dir = os.path.dirname(OBS_EXECUTABLE_PATH)
            os.chdir(obs_dir)

            # Launch OBS Studio
            subprocess.Popen(OBS_EXECUTABLE_PATH)

            # Restore the original working directory
            os.chdir(original_cwd)

            # Update the flag to indicate OBS has started
            STARTED = True
            print("OBS started successfully.")

            time.sleep(5)

            # Minimize the OBS window (after a brief delay)
            windows = gw.getAllTitles()
            print(f"setup.py : close_obs : {windows = }")

            # Find the window with "obs nn.n.n" in its title
            obs_windows = [
                w
                for w in windows
                if re.search(r"obs\s\d{2}\.\d.\d", w, re.IGNORECASE)
            ]
            print(f"obs.py : start_obs : {obs_windows = }")
            # window_title = "OBS 30.2.3"
            # time.sleep(5)  # Wait for OBS to initialize

            for idx, item in enumerate(obs_windows):
                if "obs" in item.lower():
                    window = obs_windows[idx]
                    obs_window = gw.getWindowsWithTitle(window)[0]
            #

            # # Search for the OBS window and minimize it
            # for window in gw.getWindowsWithTitle(window_title):
            #     print(f"obs.py : start_obs : {window = }")
            #     obs_window = window
            #     break

            # Minimize the window if found
            if obs_window:
                obs_window.minimize()
                print("OBS window minimized.")
            else:
                print("OBS window not found.")

        except Exception as e:
            # Catch and print any exceptions that occur during OBS launch
            print(f"Failed to start OBS: {e}")
    else:
        print("OBS is already running.")


def close_obs():
    time.sleep(5)
    windows = gw.getAllTitles()
    print(f"setup.py : close_obs : {windows = }")
    # Find the window with "obs nn.n.n" in its title
    obs_windows = [
        w for w in windows if re.search(r"obs\s\d{2}\.\d.\d", w, re.IGNORECASE)
    ]
    print(f"setup.py : close_obs : {obs_windows = }")

    if obs_windows:
        for window_title in obs_windows:
            obs_window = gw.getWindowsWithTitle(window_title)[0]
            obs_window.close()  # Attempt to close the window

        # Verify if the process is still running and kill it if necessary
        for proc in psutil.process_iter(["name"]):
            # print(f"setup.py : close_obs : {proc}")
            if "obs" in proc.info["name"].lower():
                proc.terminate()  # Gracefully terminate
                try:
                    proc.wait(timeout=3)  # Wait for up to 3 seconds
                except psutil.TimeoutExpired:
                    proc.kill()  # Forcefully kill if not terminated
        return "OBS closed successfully."
    else:
        return "OBS is not running or no OBS window found."


def get_system_arguments() -> tuple:
    """
    Retrieves the test session name, player arguments, and game arguments from command-line inputs.
    Strips quotes and handles spaces correctly.

    Returns:
        tuple: A tuple containing test_session (str), player_user_args (list), and game_user_args (list).

    Author: Nick Belterman
    """

    def clean_arg(arg: str) -> str:
        # Remove leading/trailing quotes if they exist
        return arg.strip('"').strip("'")

    try:
        # Get the test session name
        test_session_user_arg = clean_arg(sys.argv[1])
        print(
            f"setup.py : get_system_arguments : test session argument : {test_session_user_arg}"
        )
    except IndexError:
        test_session_user_arg = "test"
        print(
            "setup.py : get_system_arguments : No test session provided, using default 'test'."
        )

    try:
        # Get player arguments
        player_user_args = [
            clean_arg(arg) for arg in sys.argv[2:5]
        ]  # player_name, age and player_email
        if len(player_user_args) < 3:
            raise IndexError
        print(
            f"setup.py : get_system_arguments : player arguments : {player_user_args}"
        )
    except IndexError:
        player_user_args = ["default_player", "default_age", "default_email"]
        print(
            "setup.py : get_system_arguments : No player input provided, using defaults."
        )

    try:
        # Get game arguments
        game_user_args = [
            clean_arg(arg) for arg in sys.argv[5:7]
        ]  # game_name and game_genre
        if len(game_user_args) < 2:
            raise IndexError
        print(
            f"setup.py : get_system_arguments : game arguments : {game_user_args}"
        )
    except IndexError:
        game_user_args = ["default_game", "default_genre"]
        print(
            "setup.py : get_system_arguments : No game input provided, using defaults."
        )

    return test_session_user_arg, player_user_args, game_user_args


def create_csv_player_data(csv_filename: str, values: List[str]) -> None:
    """
    Creates a CSV file from the inputed player data.

    Args:
        csv_filename (str): The name of the CSV file to be created.
        values (List[str]): A list of values to write to the CSV file.

    Returns:
        None

    Author: Nick Belterman
    """
    # Hardcoded column names
    columns = ["game_name", "game_genre", "player_name", "datum"]

    print(
        f"setup.py : create_csv_player_data : Trying to create csv {csv_filename}"
    )
    try:
        with open(csv_filename, mode="w", newline="") as csv_file:
            writer = csv.writer(csv_file)

            # Write  headers
            writer.writerow(columns)

            # Write values
            writer.writerow(values)
            print(
                f"setup.py : create_csv_player_data : Written row to CSV: {values}"
            )

        print(
            f"setup.py : create_csv_player_data : CSV file '{csv_filename}' created successfully."
        )
    except Exception as e:
        print(
            f"setup.py : create_csv_player_data : An error occurred while creating the CSV file: {e}"
        )
        raise


if __name__ == "__main__":
    pass
