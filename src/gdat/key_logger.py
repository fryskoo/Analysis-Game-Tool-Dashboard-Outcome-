import csv
import math
import os
import time
from datetime import datetime

import screeninfo
from pynput import keyboard, mouse

# Create a 'data' folder if it doesn't exist
data_folder = "../data/processed/csv"
if not os.path.exists(data_folder):
    os.makedirs(data_folder)

screen = screeninfo.get_monitors()[0]
screen_resolution = (
    f"{screen.width}x{screen.height}p"  # Example screen resolution
)

# Define the CSV file path with a timestamp
file_path = os.path.join(data_folder, "input_log" + ".csv")

# Threshold values
movement_threshold = 100  # Log only if the mouse moves more than 100 pixels
last_logged_position = None  # To keep track of the last logged mouse position

# Dictionaries to store the start times for key and mouse press events
key_start_times = {}
button_start_times = {}

# Open the CSV file and write the header
with open(file_path, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(
        ["datum", "event_type", "x", "y", "duration", "screen_resolution"]
    )

    def log_and_print(
        event_type, details_x=None, details_y=None, duration=None, *args
    ):
        """
        Logs and prints details of an event with timestamp and additional metadata.

        Args:
            event_type (str): Type of the event (e.g., 'key_press', 'mouse_click', 'mouse_move').
            details_x (int or str, optional): X-coordinate or related detail of the event. Defaults to None.
            details_y (int or str, optional): Y-coordinate or related detail of the event. Defaults to None.
            duration (float, optional): Duration of the event in seconds. Defaults to None.
            *args: Additional details for the event.
        """
        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S.%f")[
            :-3
        ]  # Format time to include milliseconds
        unix_time = int(now.timestamp())  # Get Unix timestamp as an integer

        message = f"{timestamp} - {event_type}: {' '.join(map(str, args))} | XY: {details_x, details_y} | Resolution: {screen_resolution} | Duration: {duration if duration else 'N/A'}"
        # print(message)

        # Write to CSV
        writer.writerow(
            [
                timestamp,
                event_type,
                details_x,
                details_y,
                duration,
                screen_resolution,
            ]
        )

    def on_press(key):
        """Handles key press events."""
        key_str = str(key)
        if key_str not in key_start_times:
            key_start_times[key_str] = time.time()  # Log the start time

    def on_release(key):
        """Handles key release events."""
        key_str = str(key)
        start_time = key_start_times.pop(key_str, None)
        if start_time:
            duration = round(time.time() - start_time, 3)
            log_and_print("key_press", key_str, None, duration)

        # Stop the script when 'F12' key is released
        if key == keyboard.Key.f12:
            print(f"Saving data to {file_path}")
            return False

    def on_click(x, y, button, pressed):
        """Handles mouse click events."""
        button_str = str(button)
        if pressed:
            if button_str not in button_start_times:
                button_start_times[button_str] = time.time()
        else:
            start_time = button_start_times.pop(button_str, None)
            if start_time:
                duration = round(time.time() - start_time, 3)
                log_and_print("mouse_click", x, y, duration, button)

    def on_move(x, y):
        """Handles mouse movement events."""
        global last_logged_position
        if last_logged_position is None:
            last_logged_position = (x, y)
            log_and_print("mouse_move", x, y)
        else:
            last_x, last_y = last_logged_position
            distance_moved = math.sqrt((x - last_x) ** 2 + (y - last_y) ** 2)

            if distance_moved > movement_threshold:
                last_logged_position = (x, y)
                log_and_print("mouse_move", x, y)

    # Set up listeners
    with mouse.Listener(
        on_click=on_click, on_move=on_move
    ) as mouse_listener, keyboard.Listener(
        on_press=on_press, on_release=on_release
    ) as keyboard_listener:
        keyboard_listener.join()  # Block until 'F12' is pressed
