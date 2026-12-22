import csv
import os
import threading
import time

import cv2
import keyboard
import pandas as pd


def capture_images_every_interval(
    output_dir: str, csv_file: str, test_session: str, interval: float = 5.0
) -> None:
    """
    Captures images from the webcam at a specified interval and logs metadata to a CSV file.
    The capture continues until the user presses ']' and 'Ctrl' keys.

    Args:
        output_dir (str): Directory where the captured images will be saved.
        csv_file (str): Path to the CSV file where metadata will be logged.
        test_session (str): Name of the test session, used for logging and naming images.
        interval (float, optional): Time interval (in seconds) between image captures. Defaults to 5 seconds.

    Returns:
        None
    """
    # Construct output directory path for the test session
    output_dir = os.path.join(output_dir, test_session)

    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Set up the webcam (use 0 for the default webcam)
    cap = cv2.VideoCapture(0)

    # Ensure the webcam is successfully opened
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    count = 0  # Initialize an image counter
    log_data = []  # List to store metadata for each captured image

    # Get the start time of the session (for calculating session time)
    start_time = time.time()

    try:
        while True:  # Continuously capture images until user exit
            # Check if ']' and 'Ctrl' keys are pressed to exit the loop
            if keyboard.is_pressed("]") and keyboard.is_pressed("ctrl"):
                print("Keypress detected. Exiting the image capture.")
                break

            # Capture a frame from the webcam
            ret, frame = cap.read()

            if not ret:
                print("Failed to capture image.")
                break

            # Get the current Unix time for the image filename
            unix_time = int(round(time.time()))
            img_name = f"webcam_image_{unix_time}.png"
            img_path = output_dir + "/" + img_name
            print(
                f"webcam_record.py : capture_images_every_interval : {img_path = }"
            )

            # Save the captured frame as an image
            cv2.imwrite(img_path, frame)
            print(
                f"webcam_record.py : capture_images_every_interval : image saved : {img_path}"
            )

            # Calculate the session time (time elapsed since the session started)
            session_time = time.time() - start_time

            # Append the relevant data (metadata) for this capture to the log
            log_data.append(
                [unix_time, test_session, session_time, img_name, img_path]
            )

            # Wait for the specified interval before capturing the next image
            time.sleep(interval)
            count += 1

        # Once all images are captured, save the metadata to a CSV file
        df = pd.DataFrame(
            log_data,
            columns=[
                "unix_time",
                "test_session",
                "session_time",
                "filename",
                "filepath",
            ],
        )
        df.to_csv(csv_file, header=True, index=False)
        print(
            f"webcam_record.py : capture_images_every_interval : Metadata saved to {csv_file}"
        )

    except KeyboardInterrupt:
        print("Stopped by the user.")

    finally:
        # Release the webcam and close any OpenCV windows
        cap.release()
        cv2.destroyAllWindows()


def capture_single_image(output_dir: str, test_session: str) -> tuple:
    """
    Captures a single image from the webcam and returns metadata about the image.

    Args:
        output_dir (str): Directory where the captured image will be saved.
        test_session (str): Name of the test session, used for logging and naming the image.

    Returns:
        tuple: A tuple containing Unix time, session name, session time, filename, and filepath for the image.
               Returns None if the capture fails or the webcam is not available.
    """
    # Construct output directory path for the test session
    output_dir = output_dir + "/" + test_session + "/images"

    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Set up the webcam (use 0 for the default webcam)
    cap = cv2.VideoCapture(0)

    # Ensure the webcam is successfully opened
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return None

    # Capture a frame from the webcam
    ret, frame = cap.read()

    if not ret:
        print("Failed to capture image.")
        cap.release()
        return None

    # Get the current Unix time for the image filename
    unix_time = int(round(time.time()))
    img_name = f"webcam_image_{unix_time}.png"
    img_path = os.path.join(output_dir, img_name)
    print(f"webcam_record.py : capture_single_image : {img_path = }")

    # Save the captured frame as an image
    cv2.imwrite(img_path, frame)
    print(
        f"webcam_record.py : capture_single_image : image saved : {img_path}"
    )

    # Release the webcam
    cap.release()

    # Return relevant metadata
    return (unix_time, test_session, img_name, img_path)


def record_video(output_dir: str, frame_rate: int = 24) -> None:
    """
    Records a video using the webcam and saves it to the specified path.

    Args:
        output_path (str): The path where the video will be saved, including the filename and extension.
        duration (int): The duration of the video to be recorded, in seconds.
        frame_rate (int, optional): The frame rate of the video. Defaults to 24 frames per second.

    Returns:
        None
    """
    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Get the current Unix time for the recording filename
    unix_time = int(round(time.time()))
    file_name = f"webcam_recording.avi"
    output_dir = output_dir + file_name
    print(f"webcam_record.py : record_video : {output_dir =}")

    # Open the webcam (usually device 0)
    cap = cv2.VideoCapture(0)

    # Capture a frame from the webcam
    ret, frame = cap.read()
    # Check if the webcam is accesed
    if not ret:
        print(
            "webcam_record.py : record_video : Error: Failed to read frame from the webcam."
        )
        return None
    # Check if the webcam is opened correctly
    if not cap.isOpened():
        print(
            "webcam_record.py : record_video : Error: Could not open the webcam."
        )
        return None

    # Get the default width and height of the frames
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Define the codec and create a VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(
        output_dir, fourcc, frame_rate, (frame_width, frame_height)
    )

    # Write the frame to the video file
    out.write(frame)

    # Release the resources
    cap.release()
    out.release()
    return unix_time, output_dir


# Global variables to hold the VideoCapture and VideoWriter objects, and a flag to control the recording loop
cap = None
out = None
recording_flag = False


def start_recording(output_dir: str, frame_rate: int = 24):
    """
    Starts recording a video using the webcam in a separate thread.

    Args:
        output_dir (str): The path where the video will be saved.
        frame_rate (int, optional): The frame rate of the video. Defaults to 24 frames per second.
        test_session (str): The test session name for organizing the recordings.

    Returns:
        Tuple: (Unix time, output file path)
    """
    global cap, out, recording_flag

    # Ensure the output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Get the current Unix time for the recording filename
    unix_time = int(round(time.time()))
    file_name = f"webcam_data.avi"
    output_file_path = output_dir + file_name
    print(f"webcam_record.py : start_recording : {output_file_path = }")

    # Open the webcam (usually device 0)
    cap = cv2.VideoCapture(0)

    # Check if the webcam is opened correctly
    if not cap.isOpened():
        print(
            "webcam_record.py : start_recording : Error: Could not open the webcam."
        )
        return None

    # Get the default width and height of the frames
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Define the codec and create a VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(
        output_file_path, fourcc, frame_rate, (frame_width, frame_height)
    )

    # Set the recording flag to True
    recording_flag = True

    # Start the recording in a separate thread
    threading.Thread(target=_record_loop, daemon=True).start()

    return unix_time, output_file_path


def _record_loop():
    """
    Continuously captures frames from the webcam and writes them to the video file until stopped.
    """
    global cap, out, recording_flag

    while recording_flag:
        ret, frame = cap.read()
        if not ret:
            print(
                "webcam_record.py : _record_loop : Error: Failed to read frame from the webcam."
            )
            break
        out.write(frame)  # Write the frame to the video file


def stop_recording():
    """
    Stops recording the video and releases the resources.
    """
    global cap, out, recording_flag

    # Set the recording flag to False to stop the loop
    recording_flag = False

    # Release the resources
    if cap is not None:
        cap.release()
    if out is not None:
        out.release()

    cap = None
    out = None
    print(
        "webcam_record.py : stop_recording : Recording stopped and saved successfully."
    )


def append_to_csv(data_tuple, csv_filename="output.csv"):
    # Define the header
    header = ["unix_time", "test_session", "img_name", "img_path"]

    # Check if the file exists
    file_exists = os.path.isfile(csv_filename)

    # Open the file in append mode
    with open(csv_filename, mode="a", newline="") as file:
        writer = csv.writer(file)

        # If the file does not exist, write the header
        if not file_exists:
            writer.writerow(header)

        # Write the data (the tuple)
        writer.writerow(data_tuple)


if __name__ == "__main__":
    pass
