import os

import streamlit as st


def render():
    """
    Renders the Ethics page with ethical frameworks.
    """
    st.title("Ethical Frameworks in Toolkit")
    st.write(
        "The participants were informed during the test session about the purpose of the study and the data collection process. They were also informed of their right to withdraw from the study at any point without any consequences. Before filling out the pre-questionnaire, all individuals were required to provide informed consent by signing a consent form. Given the sensitive nature of the data such as biosignals like heart rate, which could reveal personal or medical information, all collected data was anonymized to the public."
    )

    # Specify the path for the markdown file
    markdown_file = "./ethics/Ethicis Checklist.md"  # Update this with your actual file path

    # Display the markdown content
    if os.path.exists(markdown_file):
        st.header("Ethical Framework Overview")
        with open(markdown_file, "r") as f:
            st.markdown(f.read())
    else:
        st.error(
            f"No markdown file found at '{markdown_file}'. Please ensure the file exists and the path is correct."
        )
