import logging
from configparser import ConfigParser

# Configure logging
logging.basicConfig(
    level=logging.INFO,  # Set to DEBUG for more detailed logs
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)


def config_load(
    filename="C:/Users/nickb/OneDrive/Documenten/GitHub/2024-25ab-fai3-specialisation-project-team-game-design-analytical-toolkit-1/Data-Engineering/db/test101/test101/database.ini",
    section="postgresql",
):
    logging.debug(
        f"Loading configuration from {filename} for section '{section}'"
    )

    # Create a parser
    parser = ConfigParser()

    # Read config file
    parser.read(filename)
    db = {}

    # Check if section exists
    if parser.has_section(section):
        logging.debug(f"Section '{section}' found in {filename}")

        # Retrieve parameters
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
            logging.debug(f"Loaded parameter: {param[0]} = {param[1]}")
    else:
        error_message = (
            f"Section '{section}' not found in the {filename} file."
        )
        logging.error(error_message)
        raise Exception(error_message)

    logging.info("Configuration loaded successfully.")
    return db


# Example call to the function
if __name__ == "__main__":
    try:
        config = config_load()
        logging.debug(f"Configuration: {config}")
    except Exception as e:
        logging.exception("An error occurred while loading the configuration.")
