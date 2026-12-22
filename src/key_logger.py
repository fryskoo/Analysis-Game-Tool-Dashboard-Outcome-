import csv
import logging
import os
import threading
import time
from datetime import datetime
from time import sleep
from typing import List, Tuple

from pynput import keyboard, mouse

# Set up logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logger.log"),
        logging.StreamHandler(),
    ],
)


class InteractionLogger:
    def __init__(self, output_dir: str, freq: float = 0.1) -> None:
        """
        Initializes the logger by setting up file paths and data structures.

        Args:
            output_dir (str): The directory where log files will be stored.
            freq (float): Frequency of logging events to the CSV file.

        Author: Nick Belterman
        """
        self.freq = freq
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self.datetime_now = str(datetime.now()).split(".")[0].replace(":", "-")
        self.unix_time_start = time.time()
        self.datum_start = datetime.now()
        self.filename = f"input_log.csv"
        self.filepath = os.path.join(self.output_dir, self.filename)

        # Write headers to the CSV file
        with open(self.filepath, "w", newline="") as csvfile:
            fieldnames = [
                "datum",
                # "session_time",
                # "event_type",
                "event_data",
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

        # Shared flag to stop both listeners
        self.stop_listening = False

        # Variables to store key presses and mouse positions
        self.key_presses: List[str] = []
        self.mouse_positions: List[Tuple[int, int]] = []
        self.mouse_scroll: List[str] = []

    def on_key_press(self, key: keyboard.Key) -> None:
        """
        Handles key press events and logs the pressed key.

        Args:
            key (keyboard.Key): The key that was pressed.
        """
        try:
            self.key_presses.append(f"{key}")
            logging.debug(f"Key pressed: {key}")
        except AttributeError:
            self.key_presses.append(f"{key}")

    def on_key_release(self, key: keyboard.Key) -> bool:
        """
        Handles key release events and logs the released key.

        Args:
            key (keyboard.Key): The key that was released.

        Returns:
            bool: Always returns True to continue listening.
        """
        self.key_presses.append(f"{key}")
        logging.debug(f"Key released: {key}")

        # Stop logging if F12 is pressed
        if key == keyboard.Key.f12:
            self.stop_listening = True
            logging.info("Stopping key logging as F12 was pressed.")
            return False  # Stop the listener

        return True

    def on_mouse_move(self, x: int, y: int) -> bool:
        """
        Handles mouse movement events and logs the new position.

        Args:
            x (int): The x-coordinate of the mouse pointer.
            y (int): The y-coordinate of the mouse pointer.

        Returns:
            bool: Returns False if the listener is stopped.
        """
        if self.stop_listening:
            return False  # Stop the mouse listener
        self.mouse_positions.append((x, y))
        logging.debug(f"Mouse moved to: ({x}, {y})")
        return True

    def on_mouse_click(
        self, x: int, y: int, button: mouse.Button, pressed: bool
    ) -> bool:
        """
        Handles mouse click events and logs the button and state (pressed or released).

        Args:
            x (int): The x-coordinate of the mouse click.
            y (int): The y-coordinate of the mouse click.
            button (mouse.Button): The button that was clicked.
            pressed (bool): Whether the button is pressed or released.

        Returns:
            bool: Returns False if the listener is stopped.
        """
        if self.stop_listening:
            return False  # Stop the mouse listener
        event_state = "pressed" if pressed else "released"
        self.key_presses.append(f"{button} {event_state}")
        logging.debug(f"Mouse {event_state} at ({x}, {y}) with {button}")
        return True

    def on_mouse_scroll(self, x: int, y: int, dx: int, dy: int) -> bool:
        """
        Handles mouse scroll events and logs the scroll direction and amount.

        Args:
            x (int): The x-coordinate where the scroll occurred.
            y (int): The y-coordinate where the scroll occurred.
            dx (int): The horizontal scroll amount.
            dy (int): The vertical scroll amount.

        Returns:
            bool: Returns False if the listener is stopped.
        """
        if self.stop_listening:
            return False  # Stop the mouse listener
        self.mouse_scroll.append(f"{dx}, {dy}")
        logging.debug(f"Mouse scrolled at ({x}, {y}) with delta: ({dx}, {dy})")
        return True

    def log_data_periodically(self) -> None:
        """
        Logs key presses, mouse positions, and scroll events to a CSV file periodically.
        """
        while not self.stop_listening:
            # Log key presses
            for key_event in self.key_presses:
                self.write_to_csv("key_press", key_event)

            # Log mouse positions
            for mouse_pos in self.mouse_positions:
                self.write_to_csv("mouse_move", f"Position: {mouse_pos}")

            # Log mouse scroll events
            for scroll_event in self.mouse_scroll:
                self.write_to_csv("mouse_scroll", scroll_event)

            # Clear the lists for the next entry
            self.key_presses = []
            self.mouse_positions = []
            self.mouse_scroll = []

            sleep(self.freq)

    def write_to_csv(self, event_type: str, event_data: str) -> None:
        """
        Writes a row of event data to the CSV file.

        Args:
            event_type (str): The type of event (e.g., 'key_press', 'mouse_move', etc.).
            event_data (str): The specific details of the event.
        """
        unix_time = time.time()
        # session_time = unix_time - self.unix_time_start
        with open(self.filepath, "a", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([self.datum_start, event_data])

    def start_logging(self) -> None:
        """
        Starts the keyboard and mouse listeners and the logging thread.
        """
        logging.info("Starting key logging")
        # Set up keyboard and mouse listeners
        keyboard_listener = keyboard.Listener(
            on_press=self.on_key_press, on_release=self.on_key_release
        )
        mouse_listener = mouse.Listener(
            on_move=self.on_mouse_move,
            on_click=self.on_mouse_click,
            on_scroll=self.on_mouse_scroll,
        )

        # Start both listeners
        keyboard_listener.start()
        mouse_listener.start()

        logging.info("Key logging started")

        # Start a thread to log data periodically
        data_logging_thread = threading.Thread(
            target=self.log_data_periodically
        )
        data_logging_thread.daemon = (
            True  # Daemon thread to ensure it stops with the main program
        )
        data_logging_thread.start()

        # Keep the listeners running
        keyboard_listener.join()
        mouse_listener.join()


def main() -> None:
    """
    Main function to initialize and start the interaction logger.
    Args:
        user_arg (str): String used for session_id

    Author: Nick Belterman
    """
    logger = InteractionLogger(output_dir=f"../Data/processed/csv/")
    logger.start_logging()


if __name__ == "__main__":
    main()
