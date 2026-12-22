import os
import subprocess

import streamlit as st


def render():
    st.title("Game Design Analytical Toolkit")
    # Add markdown at the top of the page to describe the purpose of the page
    st.markdown(
        """
    **Welcome to the Emotion & Sentiment Prediction Dashboard!**

    This toolkit is accessible to all designers and staff at **Breda University of Applied Sciences (BUas)** who wish to use it to test the progress or completed versions of their games. The toolkit is based on emotion predictions, allowing users to see which emotions are triggered at specific moments during gameplay, displayed in graphs. All data is stored in the database and generates graphs that provide an overview of emotions and moments during live gameplay. In this toolkit, we also provide instructions on the available features and how to use them.

    ### Features

    This page allows you to: Run our **Data Collection** Script. This will collect data from various sources during a gameplay session, including:
    - Empatica data (physiological data)
    - Eye Tracker data (gaze and eye movement)
    - Webcam data (visual recordings of the session)
    - Gameplay data (game events and interactions)
    - Input Log data (mouse and keyboard movements)

    The collected data is then stored in a centralized database for future analysis and display. This allows for comprehensive tracking and understanding of player emotions and sentiments throughout the gaming experience.
    """
    )
    # Center and style the button
    button_html = """
    <div style="display: flex; justify-content: center; align-items: center; margin-top: 20px;">
        <button style="
            font-size: 20px;
            padding: 15px 30px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
        "
        onclick="fetch('/?action=run_bat_file', {method: 'POST'}).then(() => window.location.reload());">
        Collect Data
        </button>
    </div>
    """

    st.markdown(button_html, unsafe_allow_html=True)

    # Backend logic for button click
    action = st.query_params.get("action", [None])[0]
    if action == "run_bat_file":
        bat_file_path = "./scripts/collect_data.bat"  # Path to your .bat file

        # Check if the .bat file exists
        if os.path.exists(bat_file_path):
            try:
                # Run the .bat file
                subprocess.run(bat_file_path, shell=True, check=True)
                st.success("Data collection initiated successfully!")
            except subprocess.CalledProcessError as e:
                st.error(
                    f"An error occurred while running the batch file: {e}"
                )
        else:
            st.error(
                f"Batch file not found at '{bat_file_path}'. Please verify the path."
            )

    st.markdown(
        """

    ### About Us

    We are third-year **Data Science & AI students** at **Breda University of Applied Sciences (BUas)** who have undertaken a project to create a game analytical toolkit for game students and staff. Our team has worked with various roles: two **data analytical translators** were responsible for conducting all research on game design and preparing meetings with the clients. The **data scientist** worked on creating the model and dashboard.The **data engineers** worked on the data collection, ensured that the database ran smoothly and was aligned with the model and predictions.
    """
    )
