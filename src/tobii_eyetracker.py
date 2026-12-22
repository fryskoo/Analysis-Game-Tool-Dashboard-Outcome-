import logging
import os
import sys
import time
from typing import Any, Dict, List

import keyboard
import pandas as pd
import screeninfo as si
import tobii_research as tr

from setup import get_system_arguments

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

GAZE_DATA_LOG: List[Dict[str, Any]] = (
    []
)  # Global variable to store gaze data logs


def find_eyetracker() -> tr.EyeTracker:
    """
    Finds and returns the first available eye tracker.

    Returns:
        EyeTracker: The found eye tracker instance.

    Author: Nick Belterman
    """
    found_eyetrackers = tr.find_all_eyetrackers()
    if not found_eyetrackers:
        logging.error("No eye trackers found.")
        sys.exit(1)

    eye_tracker = found_eyetrackers[0]
    logging.info("Eye Tracker Found:")
    logging.info("Address: %s", eye_tracker.address)
    logging.info("Model: %s", eye_tracker.model)
    logging.info("Name: %s", eye_tracker.device_name)
    logging.info("Serial number: %s", eye_tracker.serial_number)

    return eye_tracker


def find_apply_calibration_data(eye_tracker: tr.EyeTracker) -> None:
    """
    Retrieves and applies the calibration data for the specified eye tracker.

    Args:
        eye_tracker (EyeTracker): The eye tracker instance.

    Author: Nick Belterman
    """
    calibration_data = eye_tracker.retrieve_calibration_data()
    if calibration_data:
        eye_tracker.apply_calibration_data(calibration_data)
        logging.info("Calibration data applied.")
    else:
        logging.warning("No calibration data found.")


def collect_gaze_data(gaze_data: Dict[str, Any]) -> None:
    """
    Collects gaze data and appends it to the global GAZE_DATA_LOG list.

    Args:
        gaze_data (Dict[str, Any]): The gaze data dictionary from the eye tracker.

    Author: Nick Belterman
    """
    global GAZE_DATA_LOG
    start_time = time.time()
    unix_time = int(round(time.time()))

    for monitor in si.get_monitors():
        if monitor.is_primary:
            screen_res = f"{monitor.width}x{monitor.height}"
            break  # Exit the loop after finding the primary monitor

    GAZE_DATA_LOG.append(
        {
            "unix_time": unix_time,
            "session_time": time.time() - start_time,
            "left_gaze_x": gaze_data["left_gaze_point_on_display_area"][0],
            "left_gaze_y": gaze_data["left_gaze_point_on_display_area"][1],
            "right_gaze_x": gaze_data["right_gaze_point_on_display_area"][0],
            "right_gaze_y": gaze_data["right_gaze_point_on_display_area"][1],
            "screen_resolution": screen_res,
        }
    )
    logging.debug(
        "Gaze data collected: %s", GAZE_DATA_LOG[-1]
    )  # Log the latest collected data


if __name__ == "__main__":
    test_session_user_arg = get_system_arguments()
    output_dir = "../Data/processed/csv/"
    os.makedirs(output_dir, exist_ok=True)

    start_time = time.time()
    unix_time = int(round(time.time()))

    eye_tracker = find_eyetracker()
    find_apply_calibration_data(eye_tracker)

    callback = collect_gaze_data
    eye_tracker.subscribe_to(
        tr.EYETRACKER_GAZE_DATA, callback, as_dictionary=True
    )

    logging.info("Waiting for F12 stop logging.")
    keyboard.wait("F12")

    logging.info("Stopping logging.")
    eye_tracker.unsubscribe_from(tr.EYETRACKER_GAZE_DATA, callback)

    df = pd.DataFrame(GAZE_DATA_LOG)
    output_file = output_dir + "gaze_data_" + str(unix_time) + ".csv"
    df.to_csv(output_file, index=False)
    logging.info("Gaze data saved to %s", output_file)
