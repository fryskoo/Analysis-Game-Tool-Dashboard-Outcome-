import os

import graphs
import home
from streamlit_option_menu import option_menu

import data
import ethics
import models
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Emotion and Sentiment Prediction",
    page_icon=":guardsman:",
    layout="wide",
)


def render_page(page_name):
    """
    Function to render the selected page based on name.
    """
    PAGES = {
        "Home": home.render,
        "Data": data.render,
        "Graphs": graphs.render,
        "Models": models.render,
        "Ethics": ethics.render,
    }

    # Render the selected page
    page_func = PAGES.get(page_name)
    if page_func:
        page_func()


def run(index=0):
    # Sidebar with custom navigation menu
    with st.sidebar:
        options_arr = ["Home", "Data", "Graphs", "Models", "Ethics"]
        choose = option_menu(
            "Game Design Analytical Toolkit",
            options_arr,
            icons=["house", "database", "kanban", "robot", "book"],
            menu_icon="app-indicator",
            default_index=index,
            styles={
                "container": {
                    "padding": "5!important",
                    "background-color": "#386C34",
                },
                "icon": {"color": "white", "font-size": "25px"},
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "0px",
                    "--hover-color": "#86D674",
                },
                "nav-link-selected": {"background-color": "#86D674"},
            },
        )

    # Render selected page after choosing from the sidebar
    render_page(choose)


if __name__ == "__main__":
    run()
