import logging
import os
import sys
import time
from datetime import datetime
from typing import List, Tuple

import keyboard
import pandas as pd

from obs import create_connection, create_metadata_obs, get_cur_scene
from setup import close_obs, create_csv_player_data, start_obs
from webcam_record import start_recording, stop_recording

# Set up logging configuration
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("interaction_logger.log"),
        logging.StreamHandler(),
    ],
)


def main() -> None:
    """
    Main function to initialize and start OBS recording and webcam capture, log key interactions,
    and save metadata. Execution halts and recordings stop when 'Left Ctrl' and 'Right Ctrl' keys are pressed.

    Author: Nick Belterman
    """
    INITIALISED = False
    STARTED = False
    SCREEN_SCENE_NAME = "scene_gdat"

    # Output directories for recordings and metadata
    OUTPUT_DIR = f"../Data/recordings/webcam/"
    METADATA_DIR = f"../Data/processed/metadata/"
    os.makedirs(METADATA_DIR, exist_ok=True)
    log_data: List[Tuple[int, str, float, str]] = []

    try:
        # Start OBS if not started
        if not STARTED:
            start_obs()
            STARTED = True
            logging.info("OBS Studio started.")

        # Initialize OBS WebSocket connection
        if not INITIALISED:
            ws = create_connection()
            INITIALISED = True
            logging.info("Connected to OBS WebSocket.")

        # Initialize recording session
        unix_time = int(round(time.time()))
        start_time = time.time()
        start_datetime = datetime.now()
        logging.info(f"Recording start time: {start_datetime}")

        # Set OBS scene and start recording
        scene = get_cur_scene(ws)
        try:
            ws.set_current_program_scene(scene)
            logging.info("Set OBS scene for recording.")
        except Exception as e:
            logging.error(f"Failed to set OBS scene: {e}")

        try:
            ws.start_record()
            logging.info("OBS recording started successfully.")
        except Exception as e:
            logging.error(f"Failed to start OBS recording: {e}")

        # Log OBS metadata
        create_metadata_obs(
            unix_time=unix_time,
            scene=SCREEN_SCENE_NAME,
            session_start=start_datetime,
            ws=ws,
        )

        # Start webcam recording
        logging.info("Starting webcam recording.")
        response = start_recording(output_dir=OUTPUT_DIR)
        if response:
            test_session, file_path = response
            session_time = time.time() - start_time
            logging.info("Webcam recording started.")

        # Wait for 'f12' to stop recording
        while True:
            if keyboard.is_pressed("F12"):
                logging.info("Stopping all webcam and OBS recording.")

                # Save metadata to CSV
                metadata_file_recording = f"{METADATA_DIR}recording.csv"

                end_datetime = datetime.now()
                log_data.append(
                    (
                        start_datetime,
                        end_datetime,
                        unix_time,
                        test_session,
                        session_time,
                        file_path,
                    )
                )
                logging.debug(
                    f"audio_visual_capture.py : main : inside while : {log_data = }"
                )

                df_metadata = pd.DataFrame(
                    log_data,
                    columns=[
                        "session_start",
                        "session_end",
                        "unix_time",
                        "session_id",
                        "session_time",
                        "file_path",
                    ],
                )
                df_metadata.to_csv(metadata_file_recording, index=False)
                logging.info(f"Metadata saved to {metadata_file_recording}")

                player_metadata_filepath = f"{METADATA_DIR}player_metadata.csv"
                player_data = list(sys.argv[1:])
                player_data.append(start_datetime)
                logging.info(
                    f"audio_visual_capture.py : main : {player_data = }"
                )
                create_csv_player_data(player_metadata_filepath, player_data)

                # Stop OBS and webcam recording
                ws.stop_record()
                logging.info("OBS recording stopped.")
                stop_recording()
                logging.info("Webcam recording stopped.")
                break

    except Exception as e:
        logging.error(
            f"An error occurred in audio_visual_capture.py: {e}", exc_info=True
        )

    finally:
        # Clean up and close OBS connection if initialized
        try:
            if INITIALISED:
                ws.disconnect()
                logging.info("Disconnected from OBS WebSocket.")
            if STARTED:
                close_obs()
                logging.info("Closed OBS Studio.")
        except Exception as e:
            logging.warning(
                f"Error during OBS cleanup, may already be disconnected. {e}",
                exc_info=True,
            )


if __name__ == "__main__":
    main()
