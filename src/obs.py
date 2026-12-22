import logging
import os
from typing import Optional

import obsws_python as obs
import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s"
)

# OBS WebSocket connection settings
HOST: str = "localhost"
PORT: int = 4455
PASSWORD: str = "2lXQ6ct4kxEWlePU"
INITIALISED: bool = False


def create_connection() -> obs.ReqClient:
    """
    Creates a connection to the OBS WebSocket.

    Returns:
        ObsWebSocket: The connection object to the OBS WebSocket server.

    Raises:
        ConnectionError: If the connection to OBS fails.\

    Author: Nick Belterman
    """
    global INITIALISED
    logging.debug("Trying to connect to OBS")

    # Attempt to connect to the OBS WebSocket
    try:
        sock = obs.ReqClient(
            host=HOST, port=PORT, password=PASSWORD, timeout=3
        )
        INITIALISED = True
        logging.info("Connected to OBS")
        return sock
    except Exception as e:
        INITIALISED = False
        logging.error(f"Connection to OBS failed: {e}")
        raise ConnectionError("Unable to connect to OBS WebSocket.")


def get_cur_scene(ws: obs.ReqClient) -> Optional[str]:
    """
    Retrieves the current scene from OBS.

    Args:
        ws (ObsWebSocket): The OBS WebSocket connection object.

    Returns:
        Optional[str]: The name of the current scene in OBS, or None if not found.

    Author: Nick Belterman
    """
    scenes = ws.get_scene_list()
    current_scene = None
    for scene in scenes.scenes:
        if "screen_only" in scene["sceneName"]:
            current_scene = scene["sceneName"]
            break

    logging.debug(f"Current scene retrieved: {current_scene}")
    return current_scene


def get_recording_save_path(ws: obs.ReqClient) -> Optional[str]:
    """
    Get the save path for recordings.

    Args:
        ws (ObsWebSocket): The OBS WebSocket connection object.

    Returns:
        Optional[str]: The save path for recordings, or None if not found.

    Author: Nick Belterman
    """
    try:
        save_path = ws.get_record_directory().record_directory
        if save_path:
            logging.info(f"Recording Save Path: {save_path}")
        else:
            logging.warning("Recording save path not found in the response.")
        return save_path
    except Exception as e:
        logging.error(f"Failed to retrieve recording save path: {e}")
        return None


def create_metadata_obs(
    unix_time: int,
    scene: str,
    ws: obs.ReqClient,
    session_start: str = "1",
) -> None:
    """
    Create metadata for the OBS recording.

    Args:
        unix_time (int): The Unix timestamp of the recording.
        test_session (str): The session identifier.
        scene (str): The name of the scene.
        ws (ObsWebSocket): The OBS WebSocket connection object.
        session_start (str, optional): The session start time. Defaults to "1".

    Author: Nick Belterman
    """
    metadata_dir = f"../Data/processed/metadata/"
    logging.debug(f"Metadata directory: {metadata_dir}")

    recording_path = get_recording_save_path(ws)
    data = [
        [
            unix_time,
            session_start,
            recording_path,
            convert_datetime_to_obs_filename(session_start),
        ]
    ]

    df = pd.DataFrame(
        data,
        columns=[
            "unix_time",
            "session_start",
            "path",
            "filename",
        ],
    )

    os.makedirs(metadata_dir, exist_ok=True)
    df.to_csv(metadata_dir + f"obs.csv", index=False)
    logging.info(f"Metadata created for session in {metadata_dir}")


def convert_datetime_to_obs_filename(datetime: str) -> str:
    """
    Convert a datetime string to a filename format suitable for OBS.

    Args:
        datetime (str): The datetime string to convert.

    Returns:
        str: The converted filename.

    Author: Nick Belterman
    """
    return str(datetime).split(".")[0].replace(":", "-") + ".mkv"


def process_obs(metadata_dir: str) -> None:
    """
    Move the OBS recording to the desired location.

    Args:
        metadata_dir (str): The directory containing the OBS recordings.

    Author: Nick Belterman
    """
    pass


if __name__ == "__main__":
    pass
