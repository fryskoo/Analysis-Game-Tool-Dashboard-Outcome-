import logging

import psycopg2

from config_file import config_load

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def populate_player_table():
    """
    Populate the player table with sample data to satisfy foreign key constraints.
    """
    conn = None
    try:
        # Load database configuration and connect
        params = config_load()
        conn = psycopg2.connect(**params)
        crsr = conn.cursor()

        # Sample data to populate the player table
        player_data = [
            (
                1,
                "Rami",
                "Game One",
                "Action",
                "2024-11-07 00:00:00+00",
            ),  # Timestamp with time zone
            (
                2,
                "Nick",
                "Game Two",
                "Adventure",
                "2024-11-07 00:00:00+00",
            ),  # Timestamp with time zone
            (3, "Niel", "Game Three", "Strategy", "2024-11-07 00:00:00+00"),
            # Add more player data as needed
        ]

        # Insert data into the player table
        insert_query = "INSERT INTO player (id, name, game_name, game_genre, datum) VALUES (%s, %s, %s,%s,%s)"
        for player in player_data:
            crsr.execute(insert_query, player)

        # Commit the transaction
        conn.commit()
        logging.info("Player table successfully populated with sample data.")

    except (Exception, psycopg2.DatabaseError) as error:
        logging.error(f"Error populating player table: {error}")
        if conn:
            conn.rollback()

    finally:
        if conn:
            crsr.close()
            conn.close()
            logging.info("Database connection closed for player table.")


# Example usage
if __name__ == "__main__":
    populate_player_table()
