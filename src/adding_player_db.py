import logging
import os
import sys

import psycopg2

sys.path.append(
    r"C:/Users/nickb/OneDrive/Documenten/GitHub/2024-25ab-fai3-specialisation-project-team-game-design-analytical-toolkit-1/deployment/gdat/"
)
import random

import pandas as pd  # type: ignore

from config_file import config_load
from gdat.setup import get_system_arguments


class player_game:
    """
    A class for managing players and games in a PostgreSQL database.

    Attributes:
        config_path (str): Path to the database configuration file.
        conn (psycopg2.connection): Connection object to the PostgreSQL database.
        cursor (psycopg2.cursor): Cursor object for executing database queries.

    Methods:
        __init__(config_path): Initializes the database connection.
        connect(): Establishes a database connection.
        close(): Closes the database connection.
        check_email_exists(email): Checks if a player's email exists in the database.
        generate_unique_id(table_name, id_column="id"): Generates a unique ID for a database table.
        add_player(name, age, email): Adds a player to the database if their email does not already exist.
        check_game_exists(game_name): Checks if a game with a specific name exists in the database.
        add_game(game_name, game_genre): Adds a game to the database if it does not already exist.
    Author: Rami Alkadi
    """

    def __init__(self, config_path):
        """
        Initializes the player_game with a database connection.

        Args:
            config_path (str): Path to the configuration file.
        """
        self.config_path = config_path
        self.conn = None
        self.cursor = None

    def connect(self):
        """Connects to the database using configuration file settings."""
        try:
            params = config_load(filename=self.config_path)
            self.conn = psycopg2.connect(**params)
            self.cursor = self.conn.cursor()
            logging.info("Database connection established.")
        except Exception as e:
            logging.error(f"Failed to connect to the database: {e}")
            raise

    def close(self):
        """Closes the database connection and cursor."""
        if self.cursor:
            self.cursor.close()
            logging.info("Cursor closed.")
        if self.conn:
            self.conn.close()
            logging.info("Connection closed.")

    def check_email_exists(self, email):
        """
        Checks if a player email exists in the database.

        Args:
            email (str): Email to check.

        Returns:
            bool: True if email exists, False otherwise.
        """
        try:
            self.cursor.execute(
                "SELECT COUNT(*) FROM player WHERE player_email = %s", (email,)
            )
            return self.cursor.fetchone()[0] > 0
        except Exception as e:
            logging.error(f"Error checking email: {e}")
            raise

    def generate_unique_id(self, table_name, id_column="id"):
        """
        Generates a unique ID between 1 and 999 that does not exist in the specified table.

        Args:
            table_name (str): Table name to check.
            id_column (str): Column name to check for existing IDs (default is "id").

        Returns:
            int: A unique ID between 1 and 999.
        """
        try:
            self.cursor.execute(f"SELECT {id_column} FROM {table_name}")
            existing_ids = {
                row[0] for row in self.cursor.fetchall()
            }  # Use a set for quick lookups

            while True:
                new_id = random.randint(1, 999)
                if new_id not in existing_ids:
                    return new_id
        except Exception as e:
            logging.error(f"Error generating unique ID: {e}")
            raise

    def add_player(self, name, age, email):
        """
        Adds a player to the database if their email does not already exist.

        Args:
            name (str): Player's name.
            age (in): player age.
            email (str): Player's email.
        """
        try:
            if self.check_email_exists(email):
                logging.info(
                    f"Player email '{email}' already exists. Skipping insertion."
                )
            else:
                # Generate a unique ID for the new player
                new_id = self.generate_unique_id("player")

                self.cursor.execute(
                    "INSERT INTO player (id, player_name, player_age, player_email) VALUES (%s, %s, %s,%s)",
                    (new_id, name, age, email),
                )
                self.conn.commit()
                logging.info(
                    f"Player '{name}' with id '{new_id}' , age : '{age}' and email '{email}' has been added to the database."
                )
        except Exception as e:
            logging.error(f"Error adding player: {e}")
            self.conn.rollback()
            raise

    def check_game_exists(self, game_name):
        """
        Checks if a game with the same name exists in the database.

        Args:
            game_name (str): Name of the game to check.

        Returns:
            bool: True if the game exists, False otherwise.
        """
        try:
            self.cursor.execute(
                "SELECT COUNT(*) FROM game WHERE game_name = %s", (game_name,)
            )
            return self.cursor.fetchone()[0] > 0
        except Exception as e:
            logging.error(f"Error checking game: {e}")
            raise

    def add_game(self, game_name, game_genre):
        """
        Adds a game to the database if it does not already exist.

        Args:
            game_name (str): Name of the game.
            game_genre (str): Genre of the game.
        """
        try:
            if self.check_game_exists(game_name):
                logging.info(
                    f"Game '{game_name}' already exists. Skipping insertion."
                )
            else:
                # Generate a unique ID for the new game
                new_id = self.generate_unique_id("game")

                self.cursor.execute(
                    "INSERT INTO game (id, game_name, game_genre) VALUES (%s, %s, %s)",
                    (new_id, game_name, game_genre),
                )
                self.conn.commit()
                logging.info(
                    f"Game '{game_name}' with id '{new_id}' and genre '{game_genre}' has been added to the database."
                )
        except Exception as e:
            logging.error(f"Error adding game: {e}")
            self.conn.rollback()
            raise


# Main program execution
if __name__ == "__main__":
    """
    Main script to manage players and games in the database.
    Uses system arguments for input and handles connection setup, execution, and closure.

    Example usage:
        python script.py <test_session> <player_name> <player_age> <player_email> <game_name> <game_genre>
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )

    # Retrieve arguments
    test_session, player_args, game_args = get_system_arguments()
    player_name, plyaer_age, player_email = player_args
    game_name, game_genre = game_args

    # Initialize player_game
    db_manager = player_game(config_path="./database/database.ini")

    try:
        db_manager.connect()

        # Generate a unique ID for a new player (example usage)
        unique_id = db_manager.generate_unique_id("player")
        logging.info(f"Generated unique ID: {unique_id}")

        # Add player to the database
        db_manager.add_player(player_name, int(plyaer_age), player_email)

        # Add game to the database
        db_manager.add_game(game_name, game_genre)

    except Exception as e:
        logging.error(f"An error occurred: {e}")

    finally:
        db_manager.close()
